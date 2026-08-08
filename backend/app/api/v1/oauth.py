"""Google OAuth social login."""

import hashlib
import secrets
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token
from app.models.user import Role, User

router = APIRouter(prefix="/oauth", tags=["OAuth"])
settings = get_settings()

# In production, use real Google OAuth client IDs
GOOGLE_CLIENT_ID = "google-client-id-placeholder"
GOOGLE_REDIRECT_URI = "http://localhost:3100/oauth/callback"


@router.get("/google/login")
async def google_login():
    """Redirect to Google OAuth consent screen."""
    state = secrets.token_urlsafe(32)
    # In production: redirect to Google OAuth URL
    # For MVP: redirect to a simulated callback
    callback_url = f"http://localhost:8000/api/v1/oauth/google/callback?code=mock_code&state={state}"
    return RedirectResponse(url=callback_url)


@router.get("/google/callback")
async def google_callback(
    code: str = Query(...),
    state: str = Query(""),
    db: AsyncSession = Depends(get_db),
):
    """Handle Google OAuth callback.

    In production: exchange code for tokens, fetch user info.
    For MVP: simulate with mock user data.
    """
    # Simulated Google user data
    google_email = f"google_user_{secrets.token_hex(4)}@gmail.com"
    google_name = "Google User"
    google_id = hashlib.sha256(google_email.encode()).hexdigest()[:16]

    # Check if user exists by email
    result = await db.execute(select(User).where(User.email == google_email))
    user = result.scalar_one_or_none()

    if not user:
        # Create new user
        role_result = await db.execute(select(Role).where(Role.name == "free"))
        free_role = role_result.scalar_one_or_none()

        user = User(
            email=google_email,
            username=f"google_{google_id}",
            hashed_password="",  # OAuth users have no password
            full_name=google_name,
            role_id=free_role.id if free_role else None,
            is_verified=True,  # Google verified
        )
        db.add(user)
        await db.flush()

    # Create tokens
    role_result = await db.execute(select(Role).where(Role.id == user.role_id))
    role = role_result.scalar_one_or_none()

    access_token = create_access_token(
        subject=str(user.id),
        extra_claims={"role": role.name if role else "free", "email": user.email},
    )
    refresh_token = create_refresh_token(subject=str(user.id))

    # Redirect to frontend with tokens
    frontend_url = f"http://localhost:3100/oauth/callback?access_token={access_token}&refresh_token={refresh_token}"

    return RedirectResponse(url=frontend_url)
