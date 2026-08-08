"""Pydantic schemas for authentication."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegisterRequest(BaseModel):
    """Schema for user registration."""

    email: EmailStr = Field(..., max_length=255)
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=200)
    accepted_terms: bool = Field(default=False)

    @field_validator("accepted_terms")
    @classmethod
    def must_accept_terms(cls, v: bool) -> bool:
        if not v:
            raise ValueError("You must accept the terms of service")
        return v


class UserLoginRequest(BaseModel):
    """Schema for user login."""

    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class RefreshTokenRequest(BaseModel):
    """Schema for refreshing access token."""

    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    """Schema for password reset request."""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Schema for password reset with token."""

    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class MfaSetupResponse(BaseModel):
    """Schema for MFA setup — returns QR code and secret."""

    secret: str
    qr_code_data_uri: str
    backup_codes: list[str]


class MfaVerifyRequest(BaseModel):
    """Schema for verifying MFA code."""

    code: str = Field(..., min_length=6, max_length=6)


class MfaEnableRequest(BaseModel):
    """Schema for enabling MFA after verification."""

    code: str = Field(..., min_length=6, max_length=6)
    backup_codes: list[str]


class UserResponse(BaseModel):
    """Schema for user data returned to the client."""

    id: uuid.UUID
    email: str
    username: str
    full_name: Optional[str] = None
    is_active: bool
    is_verified: bool
    is_mfa_enabled: bool
    role: str = "free"
    plan: str = "free"
    timezone: str = "America/Sao_Paulo"
    language: str = "pt-BR"
    theme: str = "system"
    created_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserUpdateRequest(BaseModel):
    """Schema for updating user profile."""

    full_name: Optional[str] = Field(None, max_length=200)
    timezone: Optional[str] = None
    language: Optional[str] = None
    theme: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    """Schema for changing password."""

    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)
