"""Appointment scheduling: availability generation, booking, lifecycle."""
from __future__ import annotations

import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.models.appointment import Appointment, TherapistProfile
from app.models.content import Service
from app.models.enums import (
    AppointmentStatus,
    AppointmentType,
    NotificationType,
)
from app.models.user import User
from app.services import email as email_service
from app.services import notifications as notif_service
from app.services.audit import record_audit


def _therapist_profile(db: Session, therapist_user_id: int) -> TherapistProfile:
    prof = db.execute(
        select(TherapistProfile).where(TherapistProfile.user_id == therapist_user_id)
    ).scalar_one_or_none()
    if not prof:
        raise NotFoundError("Therapist not found.")
    return prof


def generate_available_slots(
    db: Session, therapist_user_id: int, day: datetime
) -> list[dict]:
    """Return bookable start/end times for a therapist on a given day."""
    prof = _therapist_profile(db, therapist_user_id)
    weekday = day.weekday()
    windows = [s for s in prof.availability if s.weekday == weekday and s.is_active]

    day_start = day.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=UTC)
    booked = db.execute(
        select(Appointment).where(
            Appointment.therapist_id == therapist_user_id,
            Appointment.scheduled_start >= day_start,
            Appointment.scheduled_start < day_start + timedelta(days=1),
            Appointment.status.in_(
                [
                    AppointmentStatus.CONFIRMED,
                    AppointmentStatus.REQUESTED,
                    AppointmentStatus.RESCHEDULED,
                ]
            ),
        )
    ).scalars().all()
    booked_ranges = [(a.scheduled_start, a.scheduled_end) for a in booked]

    slots: list[dict] = []
    for w in windows:
        cursor = day_start.replace(hour=w.start_time.hour, minute=w.start_time.minute)
        end_of_window = day_start.replace(hour=w.end_time.hour, minute=w.end_time.minute)
        while cursor + timedelta(minutes=w.slot_minutes) <= end_of_window:
            slot_end = cursor + timedelta(minutes=w.slot_minutes)
            overlap = any(bs < slot_end and cursor < be for bs, be in booked_ranges)
            in_past = cursor <= datetime.now(UTC)
            slots.append(
                {"start": cursor, "end": slot_end, "available": not overlap and not in_past}
            )
            cursor = slot_end
    return slots


def _has_conflict(db: Session, therapist_id: int, start: datetime, end: datetime) -> bool:
    conflicting = db.execute(
        select(Appointment).where(
            Appointment.therapist_id == therapist_id,
            Appointment.status.in_(
                [
                    AppointmentStatus.CONFIRMED,
                    AppointmentStatus.REQUESTED,
                    AppointmentStatus.RESCHEDULED,
                ]
            ),
            Appointment.scheduled_start < end,
            Appointment.scheduled_end > start,
        )
    ).scalars().first()
    return conflicting is not None


def book_appointment(
    db: Session,
    *,
    patient: User,
    therapist_id: int,
    service_id: int | None,
    appointment_type: AppointmentType,
    scheduled_start: datetime,
    duration_minutes: int,
    reason: str,
    location: str | None,
    timezone_str: str,
    recurrence_rule: str | None = None,
) -> Appointment:
    prof = _therapist_profile(db, therapist_id)
    if not prof.accepting_new_patients:
        raise ConflictError("This therapist is not currently accepting new appointments.")

    if scheduled_start.tzinfo is None:
        scheduled_start = scheduled_start.replace(tzinfo=UTC)
    if scheduled_start <= datetime.now(UTC):
        raise ValidationError("Appointment time must be in the future.")

    scheduled_end = scheduled_start + timedelta(minutes=duration_minutes)

    waitlisted = _has_conflict(db, therapist_id, scheduled_start, scheduled_end)

    price = prof.session_fee
    if service_id:
        service = db.get(Service, service_id)
        if service:
            price = service.base_price

    video_url = None
    if appointment_type == AppointmentType.ONLINE:
        video_url = f"https://meet.harrison.health/room/{secrets.token_urlsafe(9)}"

    appointment = Appointment(
        patient_id=patient.id,
        therapist_id=therapist_id,
        service_id=service_id,
        appointment_type=appointment_type,
        status=AppointmentStatus.WAITLISTED if waitlisted else AppointmentStatus.REQUESTED,
        scheduled_start=scheduled_start,
        scheduled_end=scheduled_end,
        timezone=timezone_str,
        reason=reason,
        location=location,
        video_room_url=video_url,
        recurrence_rule=recurrence_rule,
        price=price,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)

    # Notify therapist and patient
    notif_service.notify(
        db,
        user_id=therapist_id,
        type=NotificationType.APPOINTMENT_BOOKED,
        title="New appointment request",
        body=f"{patient.full_name} requested an appointment on "
        f"{scheduled_start:%b %d, %Y %H:%M} UTC.",
        link="/therapist/appointments",
        data={"appointment_id": appointment.id},
    )
    notif_service.notify(
        db,
        user_id=patient.id,
        type=NotificationType.APPOINTMENT_BOOKED,
        title="Appointment requested",
        body="Your appointment request has been received and is awaiting confirmation."
        if not waitlisted
        else "That time was taken — you've been added to the waitlist.",
        link="/dashboard/appointments",
        data={"appointment_id": appointment.id},
    )
    record_audit(
        db,
        actor_id=patient.id,
        action="appointment.booked",
        resource_type="appointment",
        resource_id=appointment.id,
    )

    # Generate recurring occurrences (next 3) when a rule is supplied.
    if recurrence_rule == "WEEKLY" and not waitlisted:
        for i in range(1, 4):
            occ_start = scheduled_start + timedelta(weeks=i)
            if not _has_conflict(db, therapist_id, occ_start, occ_start + timedelta(minutes=duration_minutes)):
                db.add(
                    Appointment(
                        patient_id=patient.id,
                        therapist_id=therapist_id,
                        service_id=service_id,
                        appointment_type=appointment_type,
                        status=AppointmentStatus.REQUESTED,
                        scheduled_start=occ_start,
                        scheduled_end=occ_start + timedelta(minutes=duration_minutes),
                        timezone=timezone_str,
                        reason=reason,
                        location=location,
                        parent_appointment_id=appointment.id,
                        price=price,
                    )
                )
        db.commit()

    return appointment


def update_status(
    db: Session,
    appointment_id: int,
    actor: User,
    status: AppointmentStatus,
    cancelled_reason: str | None = None,
) -> Appointment:
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise NotFoundError("Appointment not found.")

    appt.status = status
    if status == AppointmentStatus.CANCELLED:
        appt.cancelled_reason = cancelled_reason
        recipient = appt.patient_id if actor.id == appt.therapist_id else appt.therapist_id
        notif_service.notify(
            db,
            user_id=recipient,
            type=NotificationType.APPOINTMENT_CANCELLED,
            title="Appointment cancelled",
            body=cancelled_reason or "An appointment has been cancelled.",
            link="/dashboard/appointments",
            data={"appointment_id": appt.id},
        )
    elif status == AppointmentStatus.CONFIRMED:
        patient = db.get(User, appt.patient_id)
        if patient:
            email_service.send_appointment_confirmation(
                patient.email, patient.first_name, f"{appt.scheduled_start:%b %d, %Y %H:%M} UTC"
            )
    db.commit()
    db.refresh(appt)
    return appt


def reschedule(
    db: Session, appointment_id: int, actor: User, new_start: datetime, duration: int
) -> Appointment:
    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise NotFoundError("Appointment not found.")
    if new_start.tzinfo is None:
        new_start = new_start.replace(tzinfo=UTC)
    new_end = new_start + timedelta(minutes=duration)
    if _has_conflict(db, appt.therapist_id, new_start, new_end):
        raise ConflictError("The therapist is not available at that time.")
    appt.scheduled_start = new_start
    appt.scheduled_end = new_end
    appt.status = AppointmentStatus.RESCHEDULED
    db.commit()
    db.refresh(appt)
    return appt


def list_for_user(db: Session, user: User) -> list[Appointment]:
    stmt = select(Appointment).order_by(Appointment.scheduled_start.desc())
    if user.has_role("patient") and not user.has_role(
        "therapist", "psychiatrist", "psychologist", "administrator", "super_administrator"
    ):
        stmt = stmt.where(Appointment.patient_id == user.id)
    elif user.has_role("therapist", "psychiatrist", "psychologist"):
        stmt = stmt.where(
            (Appointment.therapist_id == user.id) | (Appointment.patient_id == user.id)
        )
    return db.execute(stmt).scalars().all()


def send_due_reminders(db: Session) -> int:
    """Send reminders for appointments starting within the next 24 hours."""
    now = datetime.now(UTC)
    window_end = now + timedelta(hours=24)
    due = db.execute(
        select(Appointment).where(
            Appointment.status == AppointmentStatus.CONFIRMED,
            Appointment.reminder_sent.is_(False),
            Appointment.scheduled_start > now,
            Appointment.scheduled_start <= window_end,
        )
    ).scalars().all()
    for appt in due:
        notif_service.notify(
            db,
            user_id=appt.patient_id,
            type=NotificationType.APPOINTMENT_REMINDER,
            title="Upcoming appointment reminder",
            body=f"You have an appointment on {appt.scheduled_start:%b %d, %Y %H:%M} UTC.",
            link="/dashboard/appointments",
            data={"appointment_id": appt.id},
        )
        appt.reminder_sent = True
    db.commit()
    return len(due)
