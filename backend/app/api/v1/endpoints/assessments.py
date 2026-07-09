"""Assessment engine endpoints: patient flow + reviewer workflow."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_permissions
from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.core.rbac import Permission
from app.models.assessment import AssessmentSubmission, AssessmentTemplate
from app.models.enums import AssessmentStatus
from app.models.user import User
from app.schemas.assessment import (
    PatientSubmissionOut,
    ReviewActionRequest,
    ReviewerSubmissionOut,
    SaveProgressRequest,
    StartSubmissionRequest,
    SubmitRequest,
    TemplateDetail,
    TemplateSummary,
)
from app.schemas.common import Page
from app.services import assessment_service
from app.services.report_service import assessment_report_pdf

router = APIRouter(prefix="/assessments", tags=["Assessments"])


# --- Public catalogue ----------------------------------------------------- #
@router.get("/templates", response_model=list[TemplateSummary])
def list_templates(db: Session = Depends(get_db)):
    templates = db.execute(
        select(AssessmentTemplate).where(AssessmentTemplate.is_active.is_(True))
    ).scalars().all()
    out = []
    for t in templates:
        summary = TemplateSummary.model_validate(t)
        summary.question_count = len(t.questions)
        out.append(summary)
    return out


@router.get("/templates/{slug}", response_model=TemplateDetail)
def get_template(slug: str, db: Session = Depends(get_db)):
    tpl = assessment_service.get_template_by_slug(db, slug)
    detail = TemplateDetail.model_validate(tpl)
    detail.question_count = len(tpl.questions)
    return detail


# --- Patient flow --------------------------------------------------------- #
@router.post("/submissions/start", response_model=PatientSubmissionOut, status_code=201)
def start(
    payload: StartSubmissionRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sub = assessment_service.start_submission(db, user, payload.template_slug)
    return sub


@router.get("/submissions/mine", response_model=list[PatientSubmissionOut])
def my_submissions(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    subs = assessment_service.patient_submissions(db, user.id)
    result = []
    for s in subs:
        item = PatientSubmissionOut.model_validate(s)
        # only expose released report when approved
        if s.status != AssessmentStatus.APPROVED:
            item.released_report = None
        result.append(item)
    return result


@router.get("/submissions/{submission_id}", response_model=PatientSubmissionOut)
def get_my_submission(
    submission_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub or sub.patient_id != user.id:
        raise NotFoundError("Submission not found.")
    out = PatientSubmissionOut.model_validate(sub)
    if sub.status != AssessmentStatus.APPROVED:
        out.released_report = None
    return out


@router.patch("/submissions/{submission_id}/save", response_model=PatientSubmissionOut)
def save_progress(
    submission_id: int,
    payload: SaveProgressRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return assessment_service.save_progress(db, submission_id, user, payload.answers)


@router.post("/submissions/{submission_id}/submit", response_model=PatientSubmissionOut)
def submit(
    submission_id: int,
    payload: SubmitRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sub = assessment_service.submit(db, submission_id, user, payload.answers)
    out = PatientSubmissionOut.model_validate(sub)
    out.released_report = None  # never released on submit
    return out


# --- Reviewer / admin workflow ------------------------------------------- #
@router.get("/review/queue", response_model=Page[ReviewerSubmissionOut])
def review_queue(
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.ASSESSMENT_REVIEW)),
    status: AssessmentStatus | None = None,
    priority_only: bool = False,
    template_slug: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    items, total = assessment_service.review_queue(
        db,
        status=status,
        priority_only=priority_only,
        template_slug=template_slug,
        page=page,
        page_size=page_size,
    )
    return Page.create(
        [ReviewerSubmissionOut.model_validate(i) for i in items], total, page, page_size
    )


@router.get("/review/{submission_id}", response_model=ReviewerSubmissionOut)
def review_detail(
    submission_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.ASSESSMENT_REVIEW)),
):
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub:
        raise NotFoundError("Submission not found.")
    return ReviewerSubmissionOut.model_validate(sub)


@router.post("/review/{submission_id}/claim", response_model=ReviewerSubmissionOut)
def claim(
    submission_id: int,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_permissions(Permission.ASSESSMENT_REVIEW)),
):
    return ReviewerSubmissionOut.model_validate(
        assessment_service.claim(db, submission_id, reviewer)
    )


@router.post("/review/{submission_id}/action", response_model=ReviewerSubmissionOut)
def review_action(
    submission_id: int,
    payload: ReviewActionRequest,
    db: Session = Depends(get_db),
    reviewer: User = Depends(require_permissions(Permission.ASSESSMENT_REVIEW)),
):
    sub = assessment_service.review_action(
        db,
        submission_id,
        reviewer,
        decision=payload.decision,
        patient_note=payload.patient_note,
        internal_note=payload.internal_note,
        released_report=payload.released_report,
        recommend_appointment=payload.recommend_appointment,
    )
    return ReviewerSubmissionOut.model_validate(sub)


@router.get("/submissions/{submission_id}/report.pdf")
def download_report(
    submission_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    sub = db.get(AssessmentSubmission, submission_id)
    if not sub:
        raise NotFoundError("Submission not found.")

    is_reviewer = user.has_permission(Permission.ASSESSMENT_REVIEW.value)
    is_owner = sub.patient_id == user.id
    if not (is_reviewer or is_owner):
        raise PermissionDeniedError("You cannot access this report.")
    if is_owner and sub.status != AssessmentStatus.APPROVED:
        raise PermissionDeniedError("This report has not been released yet.")

    patient = db.get(User, sub.patient_id)
    pdf = assessment_report_pdf(sub, patient)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="report-{sub.id}.pdf"'},
    )
