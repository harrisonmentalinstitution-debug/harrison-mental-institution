"""Authentication & account-lifecycle business logic."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import httpx
import qrcode
import qrcode.image.svg
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)
from app.core.rbac import Role, permissions_for
from app.core.security import (
    create_access_token,
    create_email_verification_token,
    create_password_reset_token,
    create_refresh_token,
    decode_token,
    generate_backup_codes,
    generate_totp_secret,
    hash_backup_code,
    hash_password,
    hash_token,
    password_strength_errors,
    totp_provisioning_uri,
    verify_password,
    verify_totp,
)
from app.models.user import (
    BackupCode,
    LoginHistory,
    Permission,
    RefreshToken,
    RoleModel,
    User,
)
from app.services import email as email_service


def _get_or_create_role(db: Session, role: Role) -> RoleModel:
    existing = db.execute(select(RoleModel).where(RoleModel.name == role.value)).scalar_one_or_none()
    if existing:
        return existing
    obj = RoleModel(name=role.value, description="")
    db.add(obj)
    db.flush()
    # attach permissions
    for code in permissions_for(role):
        perm = db.execute(select(Permission).where(Permission.code == code)).scalar_one_or_none()
        if not perm:
            perm = Permission(code=code)
            db.add(perm)
            db.flush()
        obj.permissions.append(perm)
    db.flush()
    return obj


def register_user(
    db: Session,
    *,
    email: str,
    password: str,
    first_name: str,
    last_name: str,
    phone: str | None = None,
    accept_terms: bool = True,
    marketing_opt_in: bool = False,
    role: Role = Role.PATIENT,
    auto_verify: bool = False,
) -> User:
    email = email.lower().strip()
    existing = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if existing:
        raise ConflictError("An account with this email already exists.")

    errors = password_strength_errors(password)
    if errors:
        raise ValidationError(" ".join(errors))

    user = User(
        email=email,
        hashed_password=hash_password(password),
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        phone=phone,
        marketing_opt_in=marketing_opt_in,
        is_email_verified=auto_verify,
        accepted_terms_at=datetime.now(UTC) if accept_terms else None,
    )
    user.roles.append(_get_or_create_role(db, role))
    db.add(user)
    db.commit()
    db.refresh(user)

    if not auto_verify:
        token = create_email_verification_token(user.id)
        email_service.send_verification_email(user.email, user.first_name, token)
    return user


def issue_tokens(db: Session, user: User, device_id: int | None = None) -> tuple[str, str]:
    access = create_access_token(
        user.id,
        extra={"roles": list(user.role_names), "email": user.email},
    )
    refresh = create_refresh_token(user.id)
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh),
            expires_at=datetime.now(UTC)
            + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            device_id=device_id,
        )
    )
    db.commit()
    return access, refresh


def authenticate(
    db: Session,
    *,
    email: str,
    password: str,
    totp_code: str | None,
    ip_address: str = "",
    user_agent: str = "",
) -> User:
    email = email.lower().strip()
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def _fail(reason: str) -> None:
        if user:
            db.add(
                LoginHistory(
                    user_id=user.id,
                    ip_address=ip_address,
                    user_agent=user_agent[:500],
                    success=False,
                    reason=reason,
                )
            )
            db.commit()
        raise AuthenticationError("Invalid email or password.")

    if not user or not user.hashed_password or not verify_password(password, user.hashed_password):
        _fail("bad_credentials")
    if not user.is_active:
        raise AuthenticationError("This account has been deactivated.")

    if user.is_2fa_enabled:
        if not totp_code:
            raise AuthenticationError("Two-factor authentication code required.", code="2fa_required")
        if not verify_totp(user.totp_secret or "", totp_code) and not _consume_backup_code(
            db, user, totp_code
        ):
            _fail("bad_2fa")

    user.last_login_at = datetime.now(UTC)
    db.add(
        LoginHistory(
            user_id=user.id, ip_address=ip_address, user_agent=user_agent[:500], success=True
        )
    )
    db.commit()
    return user


def _consume_backup_code(db: Session, user: User, code: str) -> bool:
    target = hash_backup_code(code.strip())
    bc = db.execute(
        select(BackupCode).where(
            BackupCode.user_id == user.id,
            BackupCode.code_hash == target,
            BackupCode.used.is_(False),
        )
    ).scalar_one_or_none()
    if not bc:
        return False
    bc.used = True
    db.commit()
    return True


def refresh_access_token(db: Session, refresh_token: str) -> tuple[str, str]:
    try:
        payload = decode_token(refresh_token, expected_type="refresh")
    except ValueError as exc:
        raise AuthenticationError("Invalid refresh token.") from exc

    token_hash = hash_token(refresh_token)
    stored = db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    ).scalar_one_or_none()
    if not stored or stored.revoked:
        raise AuthenticationError("Refresh token has been revoked.")
    expires_at = stored.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at < datetime.now(UTC):
        raise AuthenticationError("Refresh token has expired.")

    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise AuthenticationError("User no longer active.")

    # rotate: revoke old, issue new
    stored.revoked = True
    db.commit()
    return issue_tokens(db, user, device_id=stored.device_id)


def revoke_refresh_token(db: Session, refresh_token: str) -> None:
    stored = db.execute(
        select(RefreshToken).where(RefreshToken.token_hash == hash_token(refresh_token))
    ).scalar_one_or_none()
    if stored:
        stored.revoked = True
        db.commit()


def revoke_all_sessions(db: Session, user_id: int) -> int:
    tokens = db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id, RefreshToken.revoked.is_(False)
        )
    ).scalars().all()
    for t in tokens:
        t.revoked = True
    db.commit()
    return len(tokens)


def verify_email(db: Session, token: str) -> User:
    try:
        payload = decode_token(token, expected_type="email_verify")
    except ValueError as exc:
        raise ValidationError("Invalid or expired verification link.") from exc
    user = db.get(User, int(payload["sub"]))
    if not user:
        raise NotFoundError("User not found.")
    user.is_email_verified = True
    db.commit()
    db.refresh(user)
    return user


def resend_verification(db: Session, email: str) -> None:
    user = db.execute(select(User).where(User.email == email.lower())).scalar_one_or_none()
    if user and not user.is_email_verified:
        token = create_email_verification_token(user.id)
        email_service.send_verification_email(user.email, user.first_name, token)


def request_password_reset(db: Session, email: str) -> None:
    user = db.execute(select(User).where(User.email == email.lower())).scalar_one_or_none()
    if user:
        token = create_password_reset_token(user.id)
        email_service.send_password_reset_email(user.email, user.first_name, token)


def reset_password(db: Session, token: str, new_password: str) -> None:
    try:
        payload = decode_token(token, expected_type="password_reset")
    except ValueError as exc:
        raise ValidationError("Invalid or expired reset link.") from exc
    errors = password_strength_errors(new_password)
    if errors:
        raise ValidationError(" ".join(errors))
    user = db.get(User, int(payload["sub"]))
    if not user:
        raise NotFoundError("User not found.")
    user.hashed_password = hash_password(new_password)
    db.commit()
    revoke_all_sessions(db, user.id)


def change_password(db: Session, user: User, current: str, new: str) -> None:
    if not verify_password(current, user.hashed_password or ""):
        raise AuthenticationError("Current password is incorrect.")
    errors = password_strength_errors(new)
    if errors:
        raise ValidationError(" ".join(errors))
    user.hashed_password = hash_password(new)
    db.commit()


# --- 2FA ------------------------------------------------------------------ #
def begin_2fa_setup(user: User) -> tuple[str, str, str]:
    secret = generate_totp_secret()
    uri = totp_provisioning_uri(secret, user.email)
    factory = qrcode.image.svg.SvgImage
    img = qrcode.make(uri, image_factory=factory)
    import io

    buf = io.BytesIO()
    img.save(buf)
    qr_svg = buf.getvalue().decode()
    return secret, uri, qr_svg


def confirm_2fa(db: Session, user: User, secret: str, code: str) -> list[str]:
    if not verify_totp(secret, code):
        raise ValidationError("Invalid authentication code.")
    user.totp_secret = secret
    user.is_2fa_enabled = True
    # regenerate backup codes
    db.query(BackupCode).filter(BackupCode.user_id == user.id).delete()
    codes = generate_backup_codes()
    for c in codes:
        db.add(BackupCode(user_id=user.id, code_hash=hash_backup_code(c)))
    db.commit()
    return codes


def disable_2fa(db: Session, user: User, password: str, code: str) -> None:
    if not verify_password(password, user.hashed_password or ""):
        raise AuthenticationError("Password is incorrect.")
    if not verify_totp(user.totp_secret or "", code) and not _consume_backup_code(db, user, code):
        raise ValidationError("Invalid authentication code.")
    user.is_2fa_enabled = False
    user.totp_secret = None
    db.query(BackupCode).filter(BackupCode.user_id == user.id).delete()
    db.commit()


# --- OAuth ---------------------------------------------------------------- #
def oauth_google(db: Session, code: str, redirect_uri: str) -> User:
    token_resp = httpx.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": code,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        },
        timeout=15,
    )
    token_resp.raise_for_status()
    access = token_resp.json()["access_token"]
    info = httpx.get(
        "https://www.googleapis.com/oauth2/v2/userinfo",
        headers={"Authorization": f"Bearer {access}"},
        timeout=15,
    ).json()
    return _upsert_oauth_user(
        db,
        provider="google",
        provider_id=info["id"],
        email=info["email"],
        first_name=info.get("given_name", "Google"),
        last_name=info.get("family_name", "User"),
        avatar=info.get("picture"),
    )


def oauth_microsoft(db: Session, code: str, redirect_uri: str) -> User:
    token_resp = httpx.post(
        "https://login.microsoftonline.com/common/oauth2/v2.0/token",
        data={
            "code": code,
            "client_id": settings.MICROSOFT_CLIENT_ID,
            "client_secret": settings.MICROSOFT_CLIENT_SECRET,
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
            "scope": "openid email profile User.Read",
        },
        timeout=15,
    )
    token_resp.raise_for_status()
    access = token_resp.json()["access_token"]
    info = httpx.get(
        "https://graph.microsoft.com/v1.0/me",
        headers={"Authorization": f"Bearer {access}"},
        timeout=15,
    ).json()
    email = info.get("mail") or info.get("userPrincipalName")
    return _upsert_oauth_user(
        db,
        provider="microsoft",
        provider_id=info["id"],
        email=email,
        first_name=info.get("givenName", "Microsoft"),
        last_name=info.get("surname", "User"),
    )


def _upsert_oauth_user(
    db: Session,
    *,
    provider: str,
    provider_id: str,
    email: str,
    first_name: str,
    last_name: str,
    avatar: str | None = None,
) -> User:
    email = email.lower()
    field = "google_id" if provider == "google" else "microsoft_id"
    user = db.execute(
        select(User).where((getattr(User, field) == provider_id) | (User.email == email))
    ).scalar_one_or_none()
    if user:
        setattr(user, field, provider_id)
        user.is_email_verified = True
        db.commit()
        return user
    user = User(
        email=email,
        first_name=first_name,
        last_name=last_name,
        avatar_url=avatar,
        is_email_verified=True,
        **{field: provider_id},
    )
    user.roles.append(_get_or_create_role(db, Role.PATIENT))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
