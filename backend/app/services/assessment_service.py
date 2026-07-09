"""Assessment scoring engine and the mandatory administrator review workflow."""
from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictError,
    NotFoundError,
    PermissionDeniedError,
    ValidationError,
)
from app.models.assessment import (
    AssessmentReview,
    AssessmentSubmission,
    AssessmentTemplate,
)
from app.models.enums import (
    AssessmentStatus,
    NotificationType,
    ReviewDecision,
    SeverityBand,
)
from app.models.user import User
from app.services import email as email_service
from app.services import notifications as notif_service
from app.services.audit import record_audit

DISCLAIMER = (
    "This assessment is an educational screening tool and is not a medical "
    "diagnosis. Please consult a licensed mental health professional for "
    "diagnosis and treatment."
)

_SEVERITY_ORDER = [
    SeverityBand.MINIMAL,
    SeverityBand.MILD,
    SeverityBand.MODERATE,
    SeverityBand.MODERATELY_SEVERE,
    SeverityBand.SEVERE,
]


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #
def score_submission(template: AssessmentTemplate, answers: dict[int, int]) -> dict:
    """Compute raw score, 0-100 normalized score, severity band and dimensions.

    Every statement is answered on a 1..5 Likert scale. Reverse-scored items are
    inverted (6 - value). Weights allow certain items to count more.
    """
    questions = {q.id: q for q in template.questions}
    raw = 0.0
    max_possible = 0.0
    dimension_totals: dict[str, list[float]] = {}

    for qid, value in answers.items():
        q = questions.get(int(qid))
        if not q:
            continue
        value = max(1, min(5, int(value)))
        effective = (6 - value) if q.reverse_scored else value
        points = effective * q.weight
        raw += points
        max_possible += 5 * q.weight
        if q.dimension:
            dimension_totals.setdefault(q.dimension, []).append(effective)

    normalized = round((raw / max_possible) * 100, 1) if max_possible else 0.0
    severity = _band_for(template, normalized)
    dimension_scores = {
        dim: round(sum(vals) / len(vals), 2) for dim, vals in dimension_totals.items()
    }
    return {
        "raw_score": round(raw, 2),
        "normalized_score": normalized,
        "severity": severity,
        "dimension_scores": dimension_scores,
        "priority_flag": severity in (SeverityBand.MODERATELY_SEVERE, SeverityBand.SEVERE),
    }


def _band_for(template: AssessmentTemplate, normalized: float) -> SeverityBand:
    """Map a normalized score to a severity band using template config or defaults."""
    for band in template.scoring_bands or []:
        if band.get("min", 0) <= normalized <= band.get("max", 100):
            try:
                return SeverityBand(band["band"])
            except (KeyError, ValueError):
                break
    # sensible default banding
    if normalized < 20:
        return SeverityBand.MINIMAL
    if normalized < 40:
        return SeverityBand.MILD
    if normalized < 60:
        return SeverityBand.MODERATE
    if normalized < 80:
        return SeverityBand.MODERATELY_SEVERE
    return SeverityBand.SEVERE


# --------------------------------------------------------------------------- #
# Lifecycle
# --------------------------------------------------------------------------- #
def get_template_by_slug(db: Session, slug: str) -> AssessmentTemplate:
    tpl = db.execute(
        select(AssessmentTemplate).where(AssessmentTemplate.slug == slug)
    ).scalar_one_or_none()
    if not tpl or not tpl.is_active:
        raise NotFoundError("Assessment not found.")
    return tpl


def start_submission(db: Session, patient: User, template_slug: str) -> AssessmentSubmission:
    tpl = get_template_by_slug(db, template_slug)
    # resume any in-progress submission for this template
    existing = db.execute(
        select(AssessmentSubmission).where(
            AssessmentSubmission.patient_id == patient.id,
            AssessmentSubmission.template_id == tpl.id,
            AssessmentSubmission.status == AssessmentStatus.IN_PROGRESS,
        )
    ).scalar_one_or_none()
    if existing:
        return existing

    submission = AssessmentSubmission(
        template_id=tpl.id,
        patient_id=patient.id,
        status=AssessmentStatus.IN_PROGRESS,
        answers={},
        progress=0,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission


def _owned_submission(db: Session, submission_id: int, patient: User) -> AssessmentSubmission:
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub:
        raise NotFoundError("Submission not found.")
    if sub.patient_id != patient.id:
        raise PermissionDeniedError("You do not have access to this submission.")
    return sub


def save_progress(
    db: Session, submission_id: int, patient: User, answers: dict[int, int]
) -> AssessmentSubmission:
    sub = _owned_submission(db, submission_id, patient)
    if sub.status not in (AssessmentStatus.IN_PROGRESS, AssessmentStatus.INFO_REQUESTED):
        raise ConflictError("This submission can no longer be edited.")
    merged = {**sub.answers, **{str(k): int(v) for k, v in answers.items()}}
    sub.answers = merged
    total_questions = len(sub.template.questions)
    sub.progress = min(100, int(len(merged) / total_questions * 100)) if total_questions else 0
    db.commit()
    db.refresh(sub)
    return sub


def submit(
    db: Session, submission_id: int, patient: User, answers: dict[int, int], *, request_meta=None
) -> AssessmentSubmission:
    sub = _owned_submission(db, submission_id, patient)
    if sub.status in (AssessmentStatus.APPROVED, AssessmentStatus.UNDER_REVIEW):
        raise ConflictError("This submission has already been submitted.")

    merged = {**sub.answers, **{str(k): int(v) for k, v in answers.items()}}
    total_questions = len(sub.template.questions)
    if len(merged) < total_questions:
        raise ValidationError(
            f"Please answer all {total_questions} statements before submitting."
        )
    sub.answers = merged

    # Internal scoring — NOT shown to patient.
    result = score_submission(sub.template, {int(k): v for k, v in merged.items()})
    sub.raw_score = result["raw_score"]
    sub.normalized_score = result["normalized_score"]
    sub.severity = result["severity"]
    sub.dimension_scores = result["dimension_scores"]
    sub.priority_flag = result["priority_flag"]
    sub.progress = 100
    sub.status = AssessmentStatus.SUBMITTED
    sub.submitted_at = datetime.now(UTC)
    db.commit()

    # Notify reviewers (clinicians/admins) that a new submission awaits review.
    _notify_reviewers(db, sub)
    record_audit(
        db,
        actor_id=patient.id,
        action="assessment.submitted",
        resource_type="assessment_submission",
        resource_id=sub.id,
        metadata={"template": sub.template.slug, "priority": sub.priority_flag},
    )
    db.refresh(sub)
    return sub


def _notify_reviewers(db: Session, sub: AssessmentSubmission) -> None:
    from app.core.rbac import REVIEWER_ROLES

    reviewer_ids = db.execute(
        select(User.id).where(
            User.roles.any(RoleName_in(REVIEWER_ROLES)), User.is_active.is_(True)
        )
    ).scalars().all()
    for rid in reviewer_ids:
        notif_service.notify(
            db,
            user_id=rid,
            type=NotificationType.ASSESSMENT_SUBMITTED,
            title="New assessment awaiting review",
            body=(
                f"A {sub.template.title} screening was submitted"
                + (" (priority)" if sub.priority_flag else "")
                + "."
            ),
            link="/admin/assessments",
            data={"submission_id": sub.id, "priority": sub.priority_flag},
            commit=False,
        )
    db.commit()


def RoleName_in(roles):  # noqa: N802 - helper used in SQLAlchemy .any()
    from app.models.user import RoleModel

    return RoleModel.name.in_([r.value for r in roles])


# --------------------------------------------------------------------------- #
# Reviewer actions
# --------------------------------------------------------------------------- #
def claim(db: Session, submission_id: int, reviewer: User) -> AssessmentSubmission:
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub:
        raise NotFoundError("Submission not found.")
    if sub.status not in (AssessmentStatus.SUBMITTED, AssessmentStatus.INFO_REQUESTED):
        raise ConflictError("Submission is not available to claim.")
    sub.status = AssessmentStatus.UNDER_REVIEW
    sub.reviewer_id = reviewer.id
    db.commit()
    db.refresh(sub)
    return sub


def review_action(
    db: Session,
    submission_id: int,
    reviewer: User,
    *,
    decision: ReviewDecision,
    patient_note: str | None = None,
    internal_note: str | None = None,
    released_report: str | None = None,
    recommend_appointment: bool = False,
) -> AssessmentSubmission:
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub:
        raise NotFoundError("Submission not found.")
    if sub.status in (AssessmentStatus.IN_PROGRESS,):
        raise ConflictError("Submission has not been submitted yet.")

    review = AssessmentReview(
        submission_id=sub.id,
        reviewer_id=reviewer.id,
        decision=decision,
        patient_note=patient_note,
        internal_note=internal_note,
    )
    db.add(review)
    sub.reviewer_id = reviewer.id
    sub.reviewed_at = datetime.now(UTC)

    now = datetime.now(UTC)
    if decision == ReviewDecision.APPROVE:
        sub.status = AssessmentStatus.APPROVED
        sub.released_at = now
        sub.released_report = released_report or _default_report(sub, patient_note)
        sub.recommend_appointment = recommend_appointment
        _notify_patient_approved(db, sub)
    elif decision == ReviewDecision.REJECT:
        sub.status = AssessmentStatus.REJECTED
        _notify_patient(
            db, sub, NotificationType.ASSESSMENT_REJECTED,
            "Assessment review complete",
            patient_note or "Your assessment was reviewed. Please contact us for guidance.",
        )
    elif decision == ReviewDecision.REQUEST_INFO:
        sub.status = AssessmentStatus.INFO_REQUESTED
        _notify_patient(
            db, sub, NotificationType.ASSESSMENT_INFO_REQUESTED,
            "More information requested",
            patient_note or "A reviewer has requested additional information.",
        )
    elif decision == ReviewDecision.RECOMMEND_APPOINTMENT:
        sub.recommend_appointment = True
    # COMMENT: internal only, no status change

    db.commit()
    record_audit(
        db,
        actor_id=reviewer.id,
        action=f"assessment.review.{decision.value}",
        resource_type="assessment_submission",
        resource_id=sub.id,
    )
    db.refresh(sub)
    return sub


def _default_report(sub: AssessmentSubmission, note: str | None) -> str:
    band = sub.severity.value.replace("_", " ").title() if sub.severity else "N/A"
    lines = [
        f"Screening: {sub.template.title}",
        f"Indicative range: {band}",
        "",
        note or (
            "Your responses have been reviewed by a member of our clinical team. "
            "This screening highlights areas that may benefit from professional support."
        ),
        "",
        DISCLAIMER,
    ]
    return "\n".join(lines)


def _notify_patient_approved(db: Session, sub: AssessmentSubmission) -> None:
    _notify_patient(
        db, sub, NotificationType.ASSESSMENT_APPROVED,
        "Your assessment report is ready",
        "A reviewer has approved your screening. Your report is now available.",
    )
    patient = db.get(User, sub.patient_id)
    if patient:
        email_service.send_assessment_ready_email(
            patient.email, patient.first_name, sub.template.title
        )


def _notify_patient(
    db: Session,
    sub: AssessmentSubmission,
    ntype: NotificationType,
    title: str,
    body: str,
) -> None:
    notif_service.notify(
        db,
        user_id=sub.patient_id,
        type=ntype,
        title=title,
        body=body,
        link="/dashboard/assessments",
        data={"submission_id": sub.id},
    )


# --------------------------------------------------------------------------- #
# Queries
# --------------------------------------------------------------------------- #
def review_queue(
    db: Session,
    *,
    status: AssessmentStatus | None = None,
    priority_only: bool = False,
    template_slug: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AssessmentSubmission], int]:
    stmt = select(AssessmentSubmission).order_by(
        AssessmentSubmission.priority_flag.desc(),
        AssessmentSubmission.submitted_at.asc(),
    )
    if status:
        stmt = stmt.where(AssessmentSubmission.status == status)
    else:
        stmt = stmt.where(
            AssessmentSubmission.status.in_(
                [
                    AssessmentStatus.SUBMITTED,
                    AssessmentStatus.UNDER_REVIEW,
                    AssessmentStatus.INFO_REQUESTED,
                ]
            )
        )
    if priority_only:
        stmt = stmt.where(AssessmentSubmission.priority_flag.is_(True))
    if template_slug:
        tpl = get_template_by_slug(db, template_slug)
        stmt = stmt.where(AssessmentSubmission.template_id == tpl.id)

    all_rows = db.execute(stmt).scalars().all()
    total = len(all_rows)
    start = (page - 1) * page_size
    return all_rows[start : start + page_size], total


def patient_submissions(db: Session, patient_id: int) -> list[AssessmentSubmission]:
    return db.execute(
        select(AssessmentSubmission)
        .where(AssessmentSubmission.patient_id == patient_id)
        .order_by(AssessmentSubmission.created_at.desc())
    ).scalars().all()
