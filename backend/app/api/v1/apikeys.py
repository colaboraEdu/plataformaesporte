"""API Keys management for external API access."""

import hashlib
import secrets
import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth

router = APIRouter(prefix="/api-keys", tags=["API Keys"])

# In-memory store (use DB in production)
_api_keys: dict[str, dict] = {}


def generate_key() -> str:
    raw = secrets.token_hex(24)
    return f"bv_{raw}"


@router.post("")
async def create_api_key(
    name: str = Query(..., min_length=1),
    user_id: str = Depends(require_auth),
):
    """Create a new API key."""
    key = generate_key()
    key_hash = hashlib.sha256(key.encode()).hexdigest()

    _api_keys[key_hash] = {
        "user_id": user_id,
        "name": name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_used": None,
        "is_active": True,
    }

    return {
        "id": key_hash[:16],
        "name": name,
        "key": key,  # Show once!
        "created_at": _api_keys[key_hash]["created_at"],
        "message": "⚠️ Guarde esta chave. Ela não será mostrada novamente.",
    }


@router.get("")
async def list_api_keys(
    user_id: str = Depends(require_auth),
):
    """List user's API keys (masked)."""
    keys = []
    for hash_val, data in _api_keys.items():
        if data["user_id"] == user_id:
            keys.append({
                "id": hash_val[:16],
                "name": data["name"],
                "created_at": data["created_at"],
                "last_used": data["last_used"],
                "is_active": data["is_active"],
                "key_preview": "bv_****" + hash_val[-6:],
            })
    return keys


@router.delete("/{key_id}")
async def revoke_api_key(
    key_id: str,
    user_id: str = Depends(require_auth),
):
    """Revoke an API key."""
    for hash_val, data in list(_api_keys.items()):
        if hash_val.startswith(key_id) and data["user_id"] == user_id:
            data["is_active"] = False
            return {"message": "API key revoked"}
    raise HTTPException(status_code=404, detail="API key not found")


@router.get("/validate")
async def validate_api_key(key: str = Query(...)):
    """Validate an API key (internal use)."""
    key_hash = hashlib.sha256(key.encode()).hexdigest()
    if key_hash in _api_keys and _api_keys[key_hash]["is_active"]:
        _api_keys[key_hash]["last_used"] = datetime.now(timezone.utc).isoformat()
        return {"valid": True, "user_id": _api_keys[key_hash]["user_id"]}
    return {"valid": False}
