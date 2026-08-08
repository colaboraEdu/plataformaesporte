"""Admin API — user management, plans, models, audit."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth, require_role
from app.models.user import User, Role, Permission
from app.models.subscription import Plan, Subscription
from app.models.sports import Competition, Match, Team, Country
from app.models.prediction import PredictionModel, ModelVersion
from app.models.notification import AuditLog

router = APIRouter(prefix="/admin", tags=["Admin"])

admin_required = require_role("admin")

# ── Dashboard ───────────────────────────────────────────────────────────

@router.get("/dashboard")
async def admin_dashboard(
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Admin dashboard with system metrics."""
    users_count = (await db.execute(select(func.count(User.id)))).scalar() or 0
    matches_count = (await db.execute(select(func.count(Match.id)))).scalar() or 0
    competitions_count = (await db.execute(select(func.count(Competition.id)))).scalar() or 0
    active_subs = (await db.execute(
        select(func.count(Subscription.id)).where(Subscription.status == "active")
    )).scalar() or 0
    models_count = (await db.execute(select(func.count(PredictionModel.id)))).scalar() or 0

    return {
        "stats": {
            "users": users_count,
            "matches": matches_count,
            "competitions": competitions_count,
            "active_subscriptions": active_subs,
            "models": models_count,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


# ── Users ───────────────────────────────────────────────────────────────

@router.get("/users")
async def list_users(
    search: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, le=100),
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """List all users with filters."""
    query = select(User)
    count_q = select(func.count(User.id))

    if search:
        filter_clause = User.email.ilike(f"%{search}%") | User.username.ilike(f"%{search}%")
        query = query.where(filter_clause)
        count_q = count_q.where(filter_clause)
    if is_active is not None:
        query = query.where(User.is_active == is_active)
        count_q = count_q.where(User.is_active == is_active)

    total = (await db.execute(count_q)).scalar() or 0
    query = query.order_by(User.created_at.desc()).offset((page-1)*page_size).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    return {
        "total": total,
        "page": page,
        "users": [
            {
                "id": str(u.id), "email": u.email, "username": u.username,
                "full_name": u.full_name, "is_active": u.is_active,
                "is_verified": u.is_verified, "is_mfa_enabled": u.is_mfa_enabled,
                "role_id": str(u.role_id), "created_at": u.created_at.isoformat(),
                "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
            }
            for u in users
        ],
    }


@router.put("/users/{target_user_id}/status")
async def toggle_user_status(
    target_user_id: uuid.UUID,
    is_active: bool = Query(...),
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Activate or deactivate a user."""
    result = await db.execute(select(User).where(User.id == target_user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = is_active
    await db.flush()

    # Audit log
    log = AuditLog(user_id=uuid.UUID(user_id), action="user_status_change",
                   resource="user", resource_id=str(target_user_id),
                   data_after={"is_active": is_active})
    db.add(log)
    await db.flush()
    return {"message": f"User {'activated' if is_active else 'deactivated'}"}


@router.put("/users/{target_user_id}/role")
async def change_user_role(
    target_user_id: uuid.UUID,
    role_name: str = Query(...),
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """Change a user's role."""
    role_result = await db.execute(select(Role).where(Role.name == role_name))
    role = role_result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=400, detail=f"Role '{role_name}' not found")

    user_result = await db.execute(select(User).where(User.id == target_user_id))
    user = user_result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    old_role_id = user.role_id
    user.role_id = role.id
    await db.flush()

    log = AuditLog(user_id=uuid.UUID(user_id), action="role_change", resource="user",
                   resource_id=str(target_user_id),
                   data_before={"role_id": str(old_role_id)},
                   data_after={"role_id": str(role.id), "role_name": role_name})
    db.add(log)
    await db.flush()
    return {"message": f"User role changed to {role_name}"}


# ── Plans ───────────────────────────────────────────────────────────────

@router.get("/plans")
async def list_plans(
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """List all subscription plans."""
    result = await db.execute(select(Plan).order_by(Plan.sort_order))
    plans = result.scalars().all()
    return [
        {"id": str(p.id), "name": p.name, "slug": p.slug, "price_monthly": p.price_monthly,
         "price_yearly": p.price_yearly, "is_active": p.is_active, "sort_order": p.sort_order,
         "has_advanced_filters": p.has_advanced_filters, "has_api_access": p.has_api_access,
         "has_backtesting": p.has_backtesting, "has_hermes_agent": p.has_hermes_agent}
        for p in plans
    ]


# ── Models ──────────────────────────────────────────────────────────────

@router.get("/models")
async def list_models(
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """List ML models and versions."""
    result = await db.execute(select(PredictionModel).order_by(PredictionModel.name))
    models = result.scalars().all()
    return [
        {"id": str(m.id), "name": m.name, "slug": m.slug, "type": m.type,
         "is_active": m.is_active, "is_ensemble": m.is_ensemble,
         "target_market": m.target_market,
         "versions": [{"version": v.version, "status": v.status, "accuracy": v.accuracy,
                       "brier_score": v.brier_score, "trained_at": v.trained_at.isoformat() if v.trained_at else None}
                      for v in (m.versions or [])]}
        for m in models
    ]


# ── Audit Log ───────────────────────────────────────────────────────────

@router.get("/audit")
async def list_audit_logs(
    action: Optional[str] = Query(None),
    resource: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    user_id: str = Depends(admin_required),
    db: AsyncSession = Depends(get_db),
):
    """List audit logs."""
    query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit)
    if action:
        query = query.where(AuditLog.action == action)
    if resource:
        query = query.where(AuditLog.resource == resource)

    result = await db.execute(query)
    logs = result.scalars().all()
    return [
        {"id": str(l.id), "user_id": str(l.user_id) if l.user_id else None,
         "action": l.action, "resource": l.resource, "resource_id": l.resource_id,
         "changes": l.changes, "ip_address": l.ip_address,
         "created_at": l.created_at.isoformat()}
        for l in logs
    ]
