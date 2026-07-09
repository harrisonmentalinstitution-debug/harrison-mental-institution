"""Administrator management endpoints: users, roles, audit, settings, contact."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_admin
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.rbac import Role, permissions_for
from app.core.security import hash_password, password_strength_errors
from app.models.appointment import TherapistProfile
from app.models.content import ContactRequest
from app.models.enums import ContactStatus
from app.models.system import AuditLog, EmailTemplate, SiteSetting
from app.models.user import Permission, RoleModel, User
from app.schemas.common import Message, Page
from app.schemas.content import ContactOut
from app.schemas.system import (
    AuditLogOut,
    EmailTemplateIn,
    EmailTemplateOut,
    SiteSettingOut,
    SiteSettingUpdate,
)
from app.schemas.user import AdminUserCreate, AdminUserUpdate, RoleOut, UserOut
from app.services.audit import record_audit

router = APIRouter(prefix="/admin", tags=["Administration"])

CLINICIAN = {"therapist", "psychiatrist", "psychologist"}


def _ensure_role(db: Session, name: str) -> RoleModel:
    try:
        role_enum = Role(name)
    except ValueError as exc:
        raise ValidationError(f"Unknown role: {name}") from exc
    role = db.execute(select(RoleModel).where(RoleModel.name == name)).scalar_one_or_none()
    if not role:
        role = RoleModel(name=name)
        db.add(role)
        db.flush()
        for code in permissions_for(role_enum):
            perm = db.execute(select(Permission).where(Permission.code == code)).scalar_one_or_none()
            if not perm:
                perm = Permission(code=code)
                db.add(perm)
                db.flush()
            role.permissions.append(perm)
        db.flush()
    return role


# --- Users ---------------------------------------------------------------- #
@router.get("/users", response_model=Page[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
    search: str | None = None,
    role: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    users = db.execute(select(User).order_by(User.created_at.desc())).scalars().all()
    if search:
        s = search.lower()
        users = [u for u in users if s in u.email.lower() or s in u.full_name.lower()]
    if role:
        users = [u for u in users if role in u.role_names]
    total = len(users)
    start = (page - 1) * page_size
    return Page.create(users[start : start + page_size], total, page, page_size)


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(
    payload: AdminUserCreate, db: Session = Depends(get_db), admin: User = Depends(require_admin)
):
    if db.execute(select(User).where(User.email == payload.email.lower())).scalar_one_or_none():
        raise ConflictError("Email already registered.")
    errors = password_strength_errors(payload.password)
    if errors:
        raise ValidationError(" ".join(errors))
    user = User(
        email=payload.email.lower(),
        hashed_password=hash_password(payload.password),
        first_name=payload.first_name,
        last_name=payload.last_name,
        is_email_verified=payload.is_email_verified,
    )
    for role_name in payload.roles:
        user.roles.append(_ensure_role(db, role_name))
    db.add(user)
    db.flush()
    if CLINICIAN.intersection(payload.roles):
        db.add(TherapistProfile(user_id=user.id))
    db.commit()
    db.refresh(user)
    record_audit(db, actor_id=admin.id, action="admin.user_created", resource_type="user", resource_id=user.id)
    return user


@router.patch("/users/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: AdminUserUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    user = db.get(User, user_id)
    if not user:
        raise NotFoundError("User not found.")
    data = payload.model_dump(exclude_unset=True)
    if "roles" in data and data["roles"] is not None:
        user.roles = [_ensure_role(db, r) for r in data.pop("roles")]
        if CLINICIAN.intersection(user.role_names) and not user.therapist_profile:
            db.add(TherapistProfile(user_id=user.id))
    for field, value in data.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    record_audit(db, actor_id=admin.id, action="admin.user_updated", resource_type="user", resource_id=user.id)
    return user


@router.post("/users/{user_id}/deactivate", response_model=Message)
def deactivate_user(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.get(User, user_id)
    if not user:
        raise NotFoundError("User not found.")
    user.is_active = False
    db.commit()
    record_audit(db, actor_id=admin.id, action="admin.user_deactivated", resource_type="user", resource_id=user_id)
    return Message(message="User deactivated.")


# --- Roles & permissions -------------------------------------------------- #
@router.get("/roles", response_model=list[RoleOut])
def list_roles(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.execute(select(RoleModel)).scalars().all()


@router.get("/permissions")
def list_permissions(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    perms = db.execute(select(Permission)).scalars().all()
    return [{"code": p.code, "description": p.description} for p in perms]


# --- Audit logs ----------------------------------------------------------- #
@router.get("/audit-logs", response_model=Page[AuditLogOut])
def audit_logs(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
    action: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
):
    stmt = select(AuditLog).order_by(AuditLog.created_at.desc())
    if action:
        stmt = stmt.where(AuditLog.action == action)
    rows = db.execute(stmt).scalars().all()
    total = len(rows)
    start = (page - 1) * page_size
    return Page.create(rows[start : start + page_size], total, page, page_size)


# --- Contact requests ----------------------------------------------------- #
@router.get("/contact-requests", response_model=list[ContactOut])
def contact_requests(db: Session = Depends(get_db), _: User = Depends(require_admin), status: ContactStatus | None = None):
    stmt = select(ContactRequest).order_by(ContactRequest.created_at.desc())
    if status:
        stmt = stmt.where(ContactRequest.status == status)
    return db.execute(stmt).scalars().all()


@router.patch("/contact-requests/{request_id}", response_model=ContactOut)
def update_contact(
    request_id: int,
    status: ContactStatus,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    req = db.get(ContactRequest, request_id)
    if not req:
        raise NotFoundError("Request not found.")
    req.status = status
    req.handled_by = admin.id
    db.commit()
    db.refresh(req)
    return req


# --- Site settings -------------------------------------------------------- #
@router.get("/settings", response_model=list[SiteSettingOut])
def list_settings(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.execute(select(SiteSetting)).scalars().all()


@router.put("/settings/{key}", response_model=SiteSettingOut)
def update_setting(
    key: str, payload: SiteSettingUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)
):
    setting = db.execute(select(SiteSetting).where(SiteSetting.key == key)).scalar_one_or_none()
    if not setting:
        setting = SiteSetting(key=key)
        db.add(setting)
    setting.value = payload.value
    if payload.description is not None:
        setting.description = payload.description
    if payload.is_public is not None:
        setting.is_public = payload.is_public
    db.commit()
    db.refresh(setting)
    record_audit(db, actor_id=admin.id, action="admin.setting_updated", resource_type="site_setting", resource_id=key)
    return setting


# --- Email templates ------------------------------------------------------ #
@router.get("/email-templates", response_model=list[EmailTemplateOut])
def list_email_templates(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    return db.execute(select(EmailTemplate)).scalars().all()


@router.put("/email-templates/{key}", response_model=EmailTemplateOut)
def upsert_email_template(
    key: str, payload: EmailTemplateIn, db: Session = Depends(get_db), _: User = Depends(require_admin)
):
    tpl = db.execute(select(EmailTemplate).where(EmailTemplate.key == key)).scalar_one_or_none()
    if not tpl:
        tpl = EmailTemplate(key=key)
        db.add(tpl)
    tpl.name = payload.name
    tpl.subject = payload.subject
    tpl.html_body = payload.html_body
    tpl.is_active = payload.is_active
    db.commit()
    db.refresh(tpl)
    return tpl
