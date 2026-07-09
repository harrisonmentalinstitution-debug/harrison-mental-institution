"""Appointment scheduling endpoints."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_roles
from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.core.rbac import Role
from app.models.appointment import AvailabilitySlot
from app.models.user import User
from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentOut,
    AppointmentReschedule,
    AppointmentStatusUpdate,
    AvailabilitySlotIn,
    AvailabilitySlotOut,
    TimeSlot,
)
from app.schemas.common import Message
from app.services import appointment_service

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.get("/availability/{therapist_id}", response_model=list[TimeSlot])
def availability(therapist_id: int, day: datetime, db: Session = Depends(get_db)):
    slots = appointment_service.generate_available_slots(db, therapist_id, day)
    return [TimeSlot(**s) for s in slots]


@router.post("", response_model=AppointmentOut, status_code=201)
def book(
    payload: AppointmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    appt = appointment_service.book_appointment(
        db,
        patient=user,
        therapist_id=payload.therapist_id,
        service_id=payload.service_id,
        appointment_type=payload.appointment_type,
        scheduled_start=payload.scheduled_start,
        duration_minutes=payload.duration_minutes,
        reason=payload.reason,
        location=payload.location,
        timezone_str=payload.timezone,
        recurrence_rule=payload.recurrence_rule,
    )
    return appt


@router.get("", response_model=list[AppointmentOut])
def my_appointments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return appointment_service.list_for_user(db, user)


@router.get("/{appointment_id}", response_model=AppointmentOut)
def get_appointment(
    appointment_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    from app.models.appointment import Appointment

    appt = db.get(Appointment, appointment_id)
    if not appt:
        raise NotFoundError("Appointment not found.")
    if user.id not in (appt.patient_id, appt.therapist_id) and not user.has_role(
        "administrator", "super_administrator", "receptionist"
    ):
        raise PermissionDeniedError("You cannot view this appointment.")
    return appt


@router.patch("/{appointment_id}/status", response_model=AppointmentOut)
def update_status(
    appointment_id: int,
    payload: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return appointment_service.update_status(
        db, appointment_id, user, payload.status, payload.cancelled_reason
    )


@router.patch("/{appointment_id}/reschedule", response_model=AppointmentOut)
def reschedule(
    appointment_id: int,
    payload: AppointmentReschedule,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return appointment_service.reschedule(
        db, appointment_id, user, payload.scheduled_start, payload.duration_minutes
    )


# --- Therapist availability management ------------------------------------ #
@router.get("/me/availability", response_model=list[AvailabilitySlotOut])
def my_availability(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.THERAPIST, Role.PSYCHIATRIST, Role.PSYCHOLOGIST)),
):
    if not user.therapist_profile:
        return []
    return db.execute(
        select(AvailabilitySlot).where(
            AvailabilitySlot.therapist_id == user.therapist_profile.id
        )
    ).scalars().all()


@router.post("/me/availability", response_model=AvailabilitySlotOut, status_code=201)
def add_availability(
    payload: AvailabilitySlotIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.THERAPIST, Role.PSYCHIATRIST, Role.PSYCHOLOGIST)),
):
    if not user.therapist_profile:
        raise NotFoundError("Therapist profile missing.")
    slot = AvailabilitySlot(therapist_id=user.therapist_profile.id, **payload.model_dump())
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


@router.delete("/me/availability/{slot_id}", response_model=Message)
def delete_availability(
    slot_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(Role.THERAPIST, Role.PSYCHIATRIST, Role.PSYCHOLOGIST)),
):
    slot = db.get(AvailabilitySlot, slot_id)
    if not slot or not user.therapist_profile or slot.therapist_id != user.therapist_profile.id:
        raise NotFoundError("Availability slot not found.")
    db.delete(slot)
    db.commit()
    return Message(message="Availability removed.")
