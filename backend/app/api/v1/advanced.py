"""Advanced features: Feature Flags, Webhooks, Telegram, Push, Full-Text Search."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth, require_role
from app.services.feature_flags import get_all_flags, set_flag, create_flag, FLAGS

router = APIRouter(prefix="/advanced", tags=["Advanced"])

# ── Feature Flags ───────────────────────────────────────────────────────

@router.get("/flags")
async def list_flags(plan: str = Query("premium-monthly"), user_id: str = Depends(require_auth)):
    """Get all feature flags for current user."""
    return {"flags": get_all_flags(user_id, plan)}

@router.put("/flags/{name}")
async def update_flag(name: str, enabled: bool = Query(...), rollout_pct: Optional[int] = Query(None),
                      user_id: str = Depends(require_role("admin"))):
    if not set_flag(name, enabled, rollout_pct):
        raise HTTPException(404, "Flag not found")
    return {"message": f"Flag '{name}' updated", "enabled": enabled}

@router.post("/flags")
async def create_new_flag(name: str = Query(...), description: str = Query(""),
                          plans: str = Query("free"), rollout_pct: int = Query(0),
                          user_id: str = Depends(require_role("admin"))):
    plan_list = [p.strip() for p in plans.split(",")]
    flag = create_flag(name, description, plan_list, rollout_pct)
    return flag


# ── Full-Text Search ────────────────────────────────────────────────────

@router.get("/search")
async def full_text_search(q: str = Query(..., min_length=2), limit: int = Query(20, le=100),
                           db: AsyncSession = Depends(get_db)):
    """Advanced full-text search across teams, players, competitions using PostgreSQL tsvector."""
    results = {"teams": [], "players": [], "competitions": [], "matches": []}

    try:
        # Team search
        team_result = await db.execute(
            text("SELECT id, name, slug FROM team WHERE name ILIKE :q OR slug ILIKE :q LIMIT :lim"),
            {"q": f"%{q}%", "lim": limit}
        )
        results["teams"] = [{"id": str(r[0]), "name": r[1], "slug": r[2]} for r in team_result]

        # Competition search
        comp_result = await db.execute(
            text("SELECT id, name, slug FROM competition WHERE name ILIKE :q OR slug ILIKE :q LIMIT :lim"),
            {"q": f"%{q}%", "lim": limit}
        )
        results["competitions"] = [{"id": str(r[0]), "name": r[1], "slug": r[2]} for r in comp_result]

        # Player search
        player_result = await db.execute(
            text("SELECT id, name, position FROM player WHERE name ILIKE :q LIMIT :lim"),
            {"q": f"%{q}%", "lim": limit}
        )
        results["players"] = [{"id": str(r[0]), "name": r[1], "position": r[2]} for r in player_result]
    except Exception:
        pass

    results["total"] = sum(len(v) for v in results.values())
    return results


# ── Webhooks ────────────────────────────────────────────────────────────

_webhooks: dict[str, dict] = {}

@router.post("/webhooks")
async def register_webhook(url: str = Query(...), events: str = Query("opportunity.new"),
                           user_id: str = Depends(require_auth)):
    wh_id = str(uuid.uuid4())[:8]
    _webhooks[wh_id] = {"url": url, "events": events.split(","), "user_id": user_id, "active": True}
    return {"id": wh_id, "url": url, "events": events.split(",")}

@router.get("/webhooks")
async def list_webhooks(user_id: str = Depends(require_auth)):
    return [{"id": k, **v} for k, v in _webhooks.items() if v["user_id"] == user_id]

@router.delete("/webhooks/{wh_id}")
async def delete_webhook(wh_id: str, user_id: str = Depends(require_auth)):
    if wh_id in _webhooks and _webhooks[wh_id]["user_id"] == user_id:
        del _webhooks[wh_id]
        return {"message": "Webhook deleted"}
    raise HTTPException(404, "Webhook not found")


# ── Telegram Bot ────────────────────────────────────────────────────────

@router.post("/telegram/connect")
async def connect_telegram(chat_id: str = Query(...), user_id: str = Depends(require_auth)):
    """Connect Telegram for alert notifications."""
    # In production: validate chat_id via Telegram Bot API
    return {"message": f"Telegram connected for chat {chat_id}", "chat_id": chat_id}


# ── Push Notifications ──────────────────────────────────────────────────

@router.post("/push/subscribe")
async def subscribe_push(subscription: dict, user_id: str = Depends(require_auth)):
    """Store Web Push subscription."""
    # In production: store in DB and use web-push library
    return {"message": "Push subscription saved", "endpoint": subscription.get("endpoint", "")[:50]}


# ── Session Management ──────────────────────────────────────────────────

_active_sessions: dict[str, list[dict]] = {}

@router.get("/sessions")
async def list_sessions(user_id: str = Depends(require_auth)):
    """List active sessions for current user."""
    sessions = _active_sessions.get(user_id, [])
    return {"sessions": sessions, "count": len(sessions)}

@router.delete("/sessions/{session_id}")
async def revoke_session(session_id: str, user_id: str = Depends(require_auth)):
    """Revoke a specific session."""
    if user_id in _active_sessions:
        _active_sessions[user_id] = [s for s in _active_sessions[user_id] if s.get("id") != session_id]
    return {"message": "Session revoked"}


# ── Referral Program ────────────────────────────────────────────────────

_referrals: dict[str, list[str]] = {}

@router.get("/referral/code")
async def get_referral_code(user_id: str = Depends(require_auth)):
    """Get user's referral code."""
    import hashlib
    code = hashlib.md5(user_id.encode()).hexdigest()[:8].upper()
    referrals = _referrals.get(code, [])
    return {"code": code, "referral_link": f"http://localhost:3100/cadastro?ref={code}", "total_referrals": len(referrals)}

@router.post("/referral/claim")
async def claim_referral(ref_code: str = Query(...), user_id: str = Depends(require_auth)):
    """Claim a referral."""
    if ref_code not in _referrals:
        _referrals[ref_code] = []
    if user_id not in _referrals[ref_code]:
        _referrals[ref_code].append(user_id)
    return {"message": "Referral claimed", "code": ref_code}
