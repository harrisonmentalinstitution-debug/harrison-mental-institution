"""Appointment & availability schemas."""
from __future__ import annotations

from datetime import datetime, time

from pydantic import BaseModel, Field

from app.models.enums import AppointmentStatus, AppointmentType
from app.schemas.common import ORMModel
from app.schemas.user import UserPublic


class AvailabilitySlotIn(BaseModel):
    weekday: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    slot_minutes: int = Field(60, ge=15, le=240)


class AvailabilitySlotOut(ORMModel):
    id: int
    weekday: int
    start_time: time
    end_time: time
    slot_minutes: int
    is_active: bool


class TimeSlot(BaseModel):
    start: datetime
    end: datetime
    available: bool = True


class AppointmentCreate(BaseModel):
    therapist_id: int
    service_id: int | None = None
    appointment_type: AppointmentType = AppointmentType.ONLINE
    scheduled_start: datetime
    duration_minutes: int = Field(60, ge=15, le=240)
    reason: str = ""
    location: str | None = None
    timezone: str = "UTC"
    recurrence_rule: str | None = None


class AppointmentReschedule(BaseModel):
    scheduled_start: datetime
    duration_minutes: int = Field(60, ge=15, le=240)


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus
    cancelled_reason: str | None = None


class AppointmentOut(ORMModel):
    id: int
    patient_id: int
    therapist_id: int
    service_id: int | None
    appointment_type: AppointmentType
    status: AppointmentStatus
    scheduled_start: datetime
    scheduled_end: datetime
    timezone: str
    reason: str
    location: str | None
    video_room_url: str | None
    price: float
    is_paid: bool
    created_at: datetime
    patient: UserPublic | None = None
    therapist: UserPublic | None = None
