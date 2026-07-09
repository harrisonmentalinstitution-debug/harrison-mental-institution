"""User & role schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.schemas.common import ORMModel


class RoleOut(ORMModel):
    id: int
    name: str
    description: str


class TherapistProfileOut(ORMModel):
    id: int
    title: str
    specialties: list[str]
    languages: list[str]
    years_experience: int
    accepting_new_patients: bool
    session_fee: float
    rating: float
    review_count: int
    headline: str
    about: str


class UserOut(ORMModel):
    id: int
    email: EmailStr
    first_name: str
    last_name: str
    phone: str | None = None
    avatar_url: str | None = None
    bio: str | None = None
    timezone: str
    is_active: bool
    is_email_verified: bool
    is_2fa_enabled: bool
    marketing_opt_in: bool
    last_login_at: datetime | None = None
    created_at: datetime
    roles: list[RoleOut] = []
    therapist_profile: TherapistProfileOut | None = None


class UserPublic(ORMModel):
    """Reduced representation for public/patient-facing listings."""

    id: int
    first_name: str
    last_name: str
    avatar_url: str | None = None
    bio: str | None = None
    therapist_profile: TherapistProfileOut | None = None


class UserUpdate(BaseModel):
    first_name: str | None = Field(None, max_length=100)
    last_name: str | None = Field(None, max_length=100)
    phone: str | None = Field(None, max_length=30)
    bio: str | None = None
    timezone: str | None = None
    avatar_url: str | None = None
    marketing_opt_in: bool | None = None


class AdminUserCreate(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    password: str
    roles: list[str]
    is_email_verified: bool = True


class AdminUserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    is_active: bool | None = None
    roles: list[str] | None = None


class TherapistProfileUpdate(BaseModel):
    title: str | None = None
    specialties: list[str] | None = None
    languages: list[str] | None = None
    years_experience: int | None = None
    accepting_new_patients: bool | None = None
    session_fee: float | None = None
    headline: str | None = None
    about: str | None = None
    license_number: str | None = None
