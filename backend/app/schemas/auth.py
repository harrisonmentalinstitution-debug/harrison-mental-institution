"""Authentication schemas."""
from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field

from app.schemas.user import UserOut


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=30)
    accept_terms: bool = True
    marketing_opt_in: bool = False


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    totp_code: str | None = None
    device_name: str | None = None


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserOut


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class TwoFARequired(BaseModel):
    two_factor_required: bool = True
    message: str = "A valid TOTP code is required to complete login."


class EmailVerifyRequest(BaseModel):
    token: str


class ResendVerificationRequest(BaseModel):
    email: EmailStr


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=10, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=10, max_length=128)


class Enable2FAResponse(BaseModel):
    secret: str
    otpauth_uri: str
    qr_svg: str


class Confirm2FARequest(BaseModel):
    code: str


class Confirm2FAResponse(BaseModel):
    enabled: bool = True
    backup_codes: list[str]


class Disable2FARequest(BaseModel):
    password: str
    code: str


class OAuthCallbackRequest(BaseModel):
    code: str
    redirect_uri: str | None = None
