"""Analytics aggregation for dashboards and reports."""
from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.assessment import AssessmentSubmission, AssessmentTemplate
from app.models.content import Service
from app.models.enums import AppointmentStatus, PaymentStatus
from app.models.payment import Payment
from app.models.user import RoleModel, User, user_roles


def _month_key(dt: datetime) -> str:
    return dt.strftime("%Y-%m")


def _last_n_months(n: int = 6) -> list[str]:
    """Return the last ``n`` month keys (YYYY-MM), oldest first."""
    now = datetime.now(UTC)
    y, mo = now.year, now.month
    seq: list[str] = []
    for _ in range(n):
        seq.append(f"{y:04d}-{mo:02d}")
        mo -= 1
        if mo == 0:
            mo = 12
            y -= 1
    return list(reversed(seq))


def dashboard_overview(db: Session) -> dict:
    now = datetime.now(UTC)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    prev_month_start = (month_start - timedelta(days=1)).replace(day=1)

    total_patients = db.execute(
        select(func.count(func.distinct(User.id)))
        .select_from(User)
        .join(user_roles, user_roles.c.user_id == User.id)
        .join(RoleModel, RoleModel.id == user_roles.c.role_id)
        .where(RoleModel.name == "patient")
    ).scalar_one()

    appts_this_month = db.execute(
        select(func.count(Appointment.id)).where(Appointment.created_at >= month_start)
    ).scalar_one()
    appts_prev_month = db.execute(
        select(func.count(Appointment.id)).where(
            Appointment.created_at >= prev_month_start, Appointment.created_at < month_start
        )
    ).scalar_one()

    revenue_total = db.execute(
        select(func.coalesce(func.sum(Payment.amount), 0.0)).where(
            Payment.status == PaymentStatus.SUCCEEDED
        )
    ).scalar_one()
    revenue_month = db.execute(
        select(func.coalesce(func.sum(Payment.amount), 0.0)).where(
            Payment.status == PaymentStatus.SUCCEEDED, Payment.paid_at >= month_start
        )
    ).scalar_one()

    pending_reviews = db.execute(
        select(func.count(AssessmentSubmission.id)).where(
            AssessmentSubmission.status.in_(["submitted", "under_review", "info_requested"])
        )
    ).scalar_one()

    def _delta(cur, prev):
        if not prev:
            return 100.0 if cur else 0.0
        return round((cur - prev) / prev * 100, 1)

    cards = [
        {"label": "Total Patients", "value": float(total_patients), "unit": ""},
        {
            "label": "Appointments (Month)",
            "value": float(appts_this_month),
            "delta_pct": _delta(appts_this_month, appts_prev_month),
        },
        {"label": "Revenue (Month)", "value": float(revenue_month), "unit": "$"},
        {"label": "Revenue (Total)", "value": float(revenue_total), "unit": "$"},
        {"label": "Pending Reviews", "value": float(pending_reviews)},
    ]

    return {
        "cards": cards,
        "appointments_trend": _appointments_trend(db),
        "assessments_by_type": _assessments_by_type(db),
        "revenue_trend": _revenue_trend(db),
        "service_popularity": _service_popularity(db),
        "therapist_utilization": _therapist_utilization(db),
    }


def _appointments_trend(db: Session) -> list[dict]:
    months = _last_n_months(6)
    counts = defaultdict(int)
    rows = db.execute(select(Appointment.created_at)).scalars().all()
    for dt in rows:
        counts[_month_key(dt)] += 1
    return [{"label": m, "value": float(counts.get(m, 0))} for m in months]


def _revenue_trend(db: Session) -> list[dict]:
    months = _last_n_months(6)
    totals = defaultdict(float)
    rows = db.execute(
        select(Payment.paid_at, Payment.amount).where(Payment.status == PaymentStatus.SUCCEEDED)
    ).all()
    for paid_at, amount in rows:
        if paid_at:
            totals[_month_key(paid_at)] += float(amount)
    return [{"label": m, "value": round(totals.get(m, 0.0), 2)} for m in months]


def _assessments_by_type(db: Session) -> list[dict]:
    rows = db.execute(
        select(AssessmentTemplate.title, func.count(AssessmentSubmission.id))
        .join(AssessmentSubmission, AssessmentSubmission.template_id == AssessmentTemplate.id)
        .group_by(AssessmentTemplate.title)
        .order_by(func.count(AssessmentSubmission.id).desc())
        .limit(8)
    ).all()
    return [{"label": title, "value": float(count)} for title, count in rows]


def _service_popularity(db: Session) -> list[dict]:
    rows = db.execute(
        select(Service.name, func.count(Appointment.id))
        .join(Appointment, Appointment.service_id == Service.id)
        .group_by(Service.name)
        .order_by(func.count(Appointment.id).desc())
        .limit(8)
    ).all()
    return [{"label": name, "value": float(count)} for name, count in rows]


def _therapist_utilization(db: Session) -> list[dict]:
    rows = db.execute(
        select(
            User.first_name,
            User.last_name,
            func.count(Appointment.id),
        )
        .join(Appointment, Appointment.therapist_id == User.id)
        .where(Appointment.status == AppointmentStatus.COMPLETED)
        .group_by(User.id)
        .order_by(func.count(Appointment.id).desc())
        .limit(8)
    ).all()
    return [
        {"label": f"{first} {last}", "value": float(count)} for first, last, count in rows
    ]


def compute_report(db: Session, report_type: str) -> dict:
    """Return a structured data payload used by report generation & AI analytics."""
    overview = dashboard_overview(db)
    if report_type == "assessment_analytics":
        return {"title": "Assessment Analytics", "series": overview["assessments_by_type"]}
    if report_type == "revenue":
        return {"title": "Revenue Report", "series": overview["revenue_trend"]}
    if report_type == "staff_productivity":
        return {"title": "Staff Productivity", "series": overview["therapist_utilization"]}
    return {"title": "Monthly Summary", "cards": overview["cards"], "series": overview["appointments_trend"]}
