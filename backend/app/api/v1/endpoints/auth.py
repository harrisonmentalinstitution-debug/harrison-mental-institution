"""Authentication endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_user
from app.schemas.auth import (
    ChangePasswordRequest,
    Confirm2FARequest,
    Confirm2FAResponse,
    Disable2FARequest,
    EmailVerifyRequest,
    Enable2FAResponse,
    ForgotPasswordRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    ResendVerificationRequest,
    ResetPasswordRequest,
    TokenPair,
    TokenResponse,
)
from app.schemas.common import Message
from app.schemas.user import UserOut
from app.services import auth_service
from app.services.audit import record_audit

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _client_meta(request: Request) -> tuple[str, str]:
    ip = request.client.host if request.client else ""
    ua = request.headers.get("user-agent", "")
    return ip, ua


@router.post("/register", response_model=UserOut, status_code=201)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    user = auth_service.register_user(
        db,
        email=payload.email,
        password=payload.password,
        first_name=payload.first_name,
        last_name=payload.last_name,
        phone=payload.phone,
        accept_terms=payload.accept_terms,
        marketing_opt_in=payload.marketing_opt_in,
    )
    ip, ua = _client_meta(request)
    record_audit(db, actor_id=user.id, action="user.registered", resource_type="user",
                 resource_id=user.id, ip_address=ip, user_agent=ua)
    return user


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    ip, ua = _client_meta(request)
    user = auth_service.authenticate(
        db,
        email=payload.email,
        password=payload.password,
        totp_code=payload.totp_code,
        ip_address=ip,
        user_agent=ua,
    )
    access, refresh = auth_service.issue_tokens(db, user)
    return TokenPair(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=user,
    )


@router.post("/login/oauth2", response_model=TokenPair, include_in_schema=False)
def login_oauth2(form: OAuth2PasswordRequestForm = Depends(), request: Request = None, db: Session = Depends(get_db)):
    """OAuth2 password flow so Swagger 'Authorize' works out of the box."""
    ip, ua = _client_meta(request) if request else ("", "")
    user = auth_service.authenticate(
        db, email=form.username, password=form.password, totp_code=None, ip_address=ip, user_agent=ua
    )
    access, refresh = auth_service.issue_tokens(db, user)
    return TokenPair(
        access_token=access, refresh_token=refresh,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60, user=user,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)):
    access, _ = auth_service.refresh_access_token(db, payload.refresh_token)
    return TokenResponse(access_token=access, expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60)


@router.post("/logout", response_model=Message)
def logout(payload: RefreshRequest, db: Session = Depends(get_db)):
    auth_service.revoke_refresh_token(db, payload.refresh_token)
    return Message(message="Logged out.")


@router.post("/verify-email", response_model=UserOut)
def verify_email(payload: EmailVerifyRequest, db: Session = Depends(get_db)):
    return auth_service.verify_email(db, payload.token)


@router.post("/resend-verification", response_model=Message)
def resend_verification(payload: ResendVerificationRequest, db: Session = Depends(get_db)):
    auth_service.resend_verification(db, payload.email)
    return Message(message="If the email exists and is unverified, a link has been sent.")


@router.post("/forgot-password", response_model=Message)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    auth_service.request_password_reset(db, payload.email)
    return Message(message="If an account exists, a reset link has been sent.")


@router.post("/reset-password", response_model=Message)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    auth_service.reset_password(db, payload.token, payload.new_password)
    return Message(message="Password has been reset. Please log in.")


@router.post("/change-password", response_model=Message)
def change_password(
    payload: ChangePasswordRequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    auth_service.change_password(db, user, payload.current_password, payload.new_password)
    return Message(message="Password updated.")


# --- 2FA ------------------------------------------------------------------ #
@router.post("/2fa/setup", response_model=Enable2FAResponse)
def setup_2fa(db: Session = Depends(get_db), user=Depends(get_current_user)):
    secret, uri, qr_svg = auth_service.begin_2fa_setup(user)
    return Enable2FAResponse(secret=secret, otpauth_uri=uri, qr_svg=qr_svg)


@router.post("/2fa/confirm", response_model=Confirm2FAResponse)
def confirm_2fa(
    payload: Confirm2FARequest,
    secret: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    codes = auth_service.confirm_2fa(db, user, secret, payload.code)
    return Confirm2FAResponse(enabled=True, backup_codes=codes)


@router.post("/2fa/disable", response_model=Message)
def disable_2fa(
    payload: Disable2FARequest,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    auth_service.disable_2fa(db, user, payload.password, payload.code)
    return Message(message="Two-factor authentication disabled.")


@router.post("/sessions/revoke-all", response_model=Message)
def revoke_all(db: Session = Depends(get_db), user=Depends(get_current_user)):
    count = auth_service.revoke_all_sessions(db, user.id)
    return Message(message=f"Revoked {count} active session(s).")


# --- OAuth redirects ------------------------------------------------------ #
@router.get("/google/authorize", include_in_schema=False)
def google_authorize():
    redirect = f"{settings.OAUTH_REDIRECT_BASE}/google/callback"
    url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GOOGLE_CLIENT_ID}&redirect_uri={redirect}"
        "&response_type=code&scope=openid%20email%20profile&access_type=offline"
    )
    return RedirectResponse(url)


@router.get("/google/callback", include_in_schema=False)
def google_callback(code: str, db: Session = Depends(get_db)):
    redirect = f"{settings.OAUTH_REDIRECT_BASE}/google/callback"
    user = auth_service.oauth_google(db, code, redirect)
    access, refresh = auth_service.issue_tokens(db, user)
    return RedirectResponse(
        f"{settings.FRONTEND_URL}/auth/callback#access={access}&refresh={refresh}"
    )


@router.get("/microsoft/authorize", include_in_schema=False)
def microsoft_authorize():
    redirect = f"{settings.OAUTH_REDIRECT_BASE}/microsoft/callback"
    url = (
        "https://login.microsoftonline.com/common/oauth2/v2.0/authorize"
        f"?client_id={settings.MICROSOFT_CLIENT_ID}&redirect_uri={redirect}"
        "&response_type=code&scope=openid%20email%20profile%20User.Read"
    )
    return RedirectResponse(url)


@router.get("/microsoft/callback", include_in_schema=False)
def microsoft_callback(code: str, db: Session = Depends(get_db)):
    redirect = f"{settings.OAUTH_REDIRECT_BASE}/microsoft/callback"
    user = auth_service.oauth_microsoft(db, code, redirect)
    access, refresh = auth_service.issue_tokens(db, user)
    return RedirectResponse(
        f"{settings.FRONTEND_URL}/auth/callback#access={access}&refresh={refresh}"
    )
