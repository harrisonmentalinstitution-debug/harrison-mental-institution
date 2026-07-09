"""Current-user profile and public specialist directory endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.models.appointment import TherapistProfile
from app.models.user import User
from app.schemas.user import (
    TherapistProfileUpdate,
    UserOut,
    UserPublic,
    UserUpdate,
)
from app.services.audit import record_audit

router = APIRouter(tags=["Users"])


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_me(
    payload: UserUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    record_audit(db, actor_id=user.id, action="user.profile_updated", resource_type="user", resource_id=user.id)
    return user


@router.put("/me/therapist-profile", response_model=UserOut)
def update_therapist_profile(
    payload: TherapistProfileUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not user.has_role("therapist", "psychiatrist", "psychologist"):
        raise NotFoundError("No therapist profile for this account.")
    profile = user.therapist_profile
    if not profile:
        profile = TherapistProfile(user_id=user.id)
        db.add(profile)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.get("/specialists", response_model=list[UserPublic])
def list_specialists(
    db: Session = Depends(get_db),
    specialty: str | None = Query(None),
    accepting_only: bool = Query(False),
):
    stmt = select(TherapistProfile)
    if accepting_only:
        stmt = stmt.where(TherapistProfile.accepting_new_patients.is_(True))
    profiles = db.execute(stmt).scalars().all()
    result = []
    for p in profiles:
        if specialty and specialty not in (p.specialties or []):
            continue
        if p.user:
            result.append(p.user)
    return result


@router.get("/specialists/{user_id}", response_model=UserPublic)
def get_specialist(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user or not user.therapist_profile:
        raise NotFoundError("Specialist not found.")
    return user
