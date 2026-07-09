"""Clinical & self-care schemas."""
from __future__ import annotations

from datetime import date, datetime, time

from pydantic import BaseModel

from app.models.enums import MoodLevel
from app.schemas.common import ORMModel


class SessionNoteIn(BaseModel):
    patient_id: int
    appointment_id: int | None = None
    title: str = "Session note"
    content: str
    is_private: bool = True


class SessionNoteOut(ORMModel):
    id: int
    patient_id: int
    appointment_id: int | None
    author_id: int | None
    title: str
    content: str
    is_private: bool
    created_at: datetime


class TreatmentPlanIn(BaseModel):
    patient_id: int
    title: str
    goals: str = ""
    interventions: str = ""
    review_date: datetime | None = None


class TreatmentPlanOut(ORMModel):
    id: int
    patient_id: int
    author_id: int | None
    title: str
    goals: str
    interventions: str
    review_date: datetime | None
    is_active: bool
    created_at: datetime


class MoodEntryIn(BaseModel):
    mood: MoodLevel
    note: str | None = None
    entry_date: datetime | None = None


class MoodEntryOut(ORMModel):
    id: int
    mood: MoodLevel
    note: str | None
    entry_date: datetime


class JournalEntryIn(BaseModel):
    title: str = ""
    content: str
    is_private: bool = True


class JournalEntryOut(ORMModel):
    id: int
    title: str
    content: str
    is_private: bool
    created_at: datetime


class MedicationReminderIn(BaseModel):
    medication_name: str
    dosage: str = ""
    frequency: str = "daily"
    remind_at: time
    start_date: date | None = None
    end_date: date | None = None


class MedicationReminderOut(ORMModel):
    id: int
    medication_name: str
    dosage: str
    frequency: str
    remind_at: time
    start_date: date | None
    end_date: date | None
    is_active: bool


class DocumentOut(ORMModel):
    id: int
    file_url: str
    file_name: str
    content_type: str
    size_bytes: int
    category: str
    patient_id: int | None
    created_at: datetime
