"""Authentication service: registration, login, MFA, password management."""

import hashlib
import secrets
import uuid
from datetime import timedelta
from typing import Optional

import pyotp
import qrcode
from io import BytesIO
from base64 import b64encode

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    verify_password,
)
from app.models.user import Permission, Role, User

settings = get_settings()


class AuthService:
    """Handles all authentication-related business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(self, email: str, username: str, password: str, full_name: str) -> User:
        """Register a new user with the default 'free' role."""
        # Check if email or username already exists
        existing = await self.db.execute(
            select(User).where((User.email == email) | (User.username == username))
        )
        if existing.scalar_one_or_none():
            raise ValueError("Email or username already registered")

        # Get the 'free' role (default for new users)
        role_result = await self.db.execute(select(Role).where(Role.name == "free"))
        free_role = role_result.scalar_one_or_none()
        if not free_role:
            raise ValueError("Default role 'free' not found — run seeds first")

        user = User(
            email=email,
            username=username,
            hashed_password=get_password_hash(password),
            full_name=full_name,
            role_id=free_role.id,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user by email and password. Returns None if invalid."""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            return None

        if not verify_password(password, user.hashed_password):
            return None

        return user

    async def create_tokens(self, user: User) -> dict:
        """Create access and refresh tokens for a user."""
        # Load role info
        role_result = await self.db.execute(select(Role).where(Role.id == user.role_id))
        role = role_result.scalar_one_or_none()

        claims = {
            "role": role.name if role else "free",
            "email": user.email,
            "username": user.username,
        }

        access_token = create_access_token(
            subject=str(user.id),
            extra_claims=claims,
        )
        refresh_token = create_refresh_token(
            subject=str(user.id),
            extra_claims={"role": role.name if role else "free"},
        )

        # Store refresh token hash
        user.refresh_token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        await self.db.flush()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    async def refresh_access_token(self, refresh_token: str) -> dict:
        """Validate refresh token and issue new access token."""
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")
        except Exception:
            raise ValueError("Invalid or expired refresh token")

        user_id = payload.get("sub")
        if not user_id:
            raise ValueError("Invalid token payload")

        # Verify user exists and token hash matches
        result = await self.db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()

        if not user or not user.is_active:
            raise ValueError("User not found or inactive")

        token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
        if user.refresh_token_hash != token_hash:
            raise ValueError("Refresh token has been revoked")

        return await self.create_tokens(user)

    async def generate_mfa_secret(self, user: User) -> dict:
        """Generate TOTP secret and QR code for MFA setup."""
        secret = pyotp.random_base32()
        totp = pyotp.TOTP(secret)

        # Generate QR code
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name=settings.MFA_ISSUER,
        )
        qr = qrcode.make(provisioning_uri)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        qr_data_uri = f"data:image/png;base64,{b64encode(buffer.getvalue()).decode()}"

        # Generate backup codes
        backup_codes = [secrets.token_hex(4).upper() for _ in range(8)]

        # Store secret temporarily (not yet enabled)
        user.mfa_secret = secret
        await self.db.flush()

        return {
            "secret": secret,
            "qr_code_data_uri": qr_data_uri,
            "backup_codes": backup_codes,
        }

    async def enable_mfa(self, user: User, code: str) -> bool:
        """Verify TOTP code and enable MFA."""
        if not user.mfa_secret:
            raise ValueError("MFA not set up — generate secret first")

        totp = pyotp.TOTP(user.mfa_secret)
        if not totp.verify(code):
            return False

        user.is_mfa_enabled = True
        await self.db.flush()
        return True

    async def verify_mfa(self, user: User, code: str) -> bool:
        """Verify TOTP code during login."""
        if not user.is_mfa_enabled or not user.mfa_secret:
            return True  # MFA not required

        totp = pyotp.TOTP(user.mfa_secret)
        return totp.verify(code)

    async def disable_mfa(self, user: User) -> None:
        """Disable MFA for a user."""
        user.is_mfa_enabled = False
        user.mfa_secret = None
        await self.db.flush()

    async def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> None:
        """Change user password after verifying current one."""
        if not verify_password(current_password, user.hashed_password):
            raise ValueError("Current password is incorrect")

        user.hashed_password = get_password_hash(new_password)
        # Invalidate all refresh tokens
        user.refresh_token_hash = None
        await self.db.flush()
