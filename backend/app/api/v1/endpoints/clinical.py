"""Clinical records & patient self-care endpoints."""
from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_permissions
from app.core.exceptions import NotFoundError
from app.core.rbac import Permission
from app.models.clinical import (
    DocumentUpload,
    JournalEntry,
    MedicationReminder,
    MoodEntry,
    SessionNote,
    TreatmentPlan,
)
from app.models.user import User
from app.schemas.clinical import (
    DocumentOut,
    JournalEntryIn,
    JournalEntryOut,
    MedicationReminderIn,
    MedicationReminderOut,
    MoodEntryIn,
    MoodEntryOut,
    SessionNoteIn,
    SessionNoteOut,
    TreatmentPlanIn,
    TreatmentPlanOut,
)
from app.schemas.common import Message
from app.services.storage import storage

router = APIRouter(prefix="/clinical", tags=["Clinical"])


# --- Mood tracker --------------------------------------------------------- #
@router.post("/mood", response_model=MoodEntryOut, status_code=201)
def add_mood(payload: MoodEntryIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    entry = MoodEntry(
        patient_id=user.id,
        mood=payload.mood,
        note=payload.note,
        entry_date=payload.entry_date or datetime.now(UTC),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/mood", response_model=list[MoodEntryOut])
def list_mood(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(MoodEntry).where(MoodEntry.patient_id == user.id).order_by(MoodEntry.entry_date.desc())
    ).scalars().all()


# --- Journal -------------------------------------------------------------- #
@router.post("/journal", response_model=JournalEntryOut, status_code=201)
def add_journal(payload: JournalEntryIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    entry = JournalEntry(patient_id=user.id, **payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.get("/journal", response_model=list[JournalEntryOut])
def list_journal(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(JournalEntry).where(JournalEntry.patient_id == user.id).order_by(JournalEntry.created_at.desc())
    ).scalars().all()


@router.delete("/journal/{entry_id}", response_model=Message)
def delete_journal(entry_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    entry = db.get(JournalEntry, entry_id)
    if not entry or entry.patient_id != user.id:
        raise NotFoundError("Journal entry not found.")
    db.delete(entry)
    db.commit()
    return Message(message="Journal entry deleted.")


# --- Medication reminders ------------------------------------------------- #
@router.post("/medications", response_model=MedicationReminderOut, status_code=201)
def add_medication(payload: MedicationReminderIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    reminder = MedicationReminder(patient_id=user.id, **payload.model_dump())
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder


@router.get("/medications", response_model=list[MedicationReminderOut])
def list_medications(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(MedicationReminder).where(MedicationReminder.patient_id == user.id)
    ).scalars().all()


@router.delete("/medications/{reminder_id}", response_model=Message)
def delete_medication(reminder_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    reminder = db.get(MedicationReminder, reminder_id)
    if not reminder or reminder.patient_id != user.id:
        raise NotFoundError("Reminder not found.")
    db.delete(reminder)
    db.commit()
    return Message(message="Reminder deleted.")


# --- Documents ------------------------------------------------------------ #
@router.post("/documents", response_model=DocumentOut, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    category: str = "general",
    patient_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    data = await file.read()
    url = storage.save(data, file.filename or "document", file.content_type or "application/octet-stream", "documents")
    doc = DocumentUpload(
        owner_id=user.id,
        patient_id=patient_id or user.id,
        file_url=url,
        file_name=file.filename or "document",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(data),
        category=category,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(DocumentUpload).where(
            (DocumentUpload.owner_id == user.id) | (DocumentUpload.patient_id == user.id)
        ).order_by(DocumentUpload.created_at.desc())
    ).scalars().all()


# --- Session notes (clinicians) ------------------------------------------- #
@router.post("/session-notes", response_model=SessionNoteOut, status_code=201)
def create_session_note(
    payload: SessionNoteIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions(Permission.CLINICAL_WRITE)),
):
    note = SessionNote(author_id=user.id, **payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/session-notes/{patient_id}", response_model=list[SessionNoteOut])
def list_session_notes(
    patient_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions(Permission.CLINICAL_READ)),
):
    return db.execute(
        select(SessionNote).where(SessionNote.patient_id == patient_id).order_by(SessionNote.created_at.desc())
    ).scalars().all()


# --- Treatment plans ------------------------------------------------------ #
@router.post("/treatment-plans", response_model=TreatmentPlanOut, status_code=201)
def create_treatment_plan(
    payload: TreatmentPlanIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions(Permission.CLINICAL_WRITE)),
):
    plan = TreatmentPlan(author_id=user.id, **payload.model_dump())
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/treatment-plans", response_model=list[TreatmentPlanOut])
def list_treatment_plans(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    # patients see their own; clinicians must query by patient below
    if user.has_permission(Permission.CLINICAL_READ.value):
        return db.execute(select(TreatmentPlan).order_by(TreatmentPlan.created_at.desc())).scalars().all()
    return db.execute(
        select(TreatmentPlan).where(TreatmentPlan.patient_id == user.id)
    ).scalars().all()
