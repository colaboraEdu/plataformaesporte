"""Payments & Subscription API."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("/subscription")
async def get_subscription(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Get current user subscription."""
    service = PaymentService(db)
    return await service.get_user_subscription(uuid.UUID(user_id))


@router.post("/checkout")
async def create_checkout(
    plan: str = Query(..., description="Plan slug: free, premium-monthly, premium-yearly, enterprise"),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Create checkout session for plan upgrade."""
    service = PaymentService(db)
    try:
        return await service.create_checkout_session(uuid.UUID(user_id), plan)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/confirm")
async def confirm_payment(
    plan: str = Query(...),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Confirm payment and activate subscription (MVP: auto-confirms)."""
    service = PaymentService(db)
    try:
        return await service.confirm_payment(uuid.UUID(user_id), plan)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/plans")
async def list_plans(db: AsyncSession = Depends(get_db)):
    """List available subscription plans."""
    from sqlalchemy import select
    from app.models.subscription import Plan

    result = await db.execute(select(Plan).where(Plan.is_active == True).order_by(Plan.sort_order))
    plans = result.scalars().all()

    return [
        {
            "id": str(p.id),
            "name": p.name,
            "slug": p.slug,
            "description": p.description,
            "price_monthly": p.price_monthly,
            "price_yearly": p.price_yearly,
            "currency": p.currency,
            "features": {
                "max_favorites": p.max_favorites,
                "max_strategies": p.max_strategies,
                "max_alerts": p.max_alerts,
                "advanced_filters": p.has_advanced_filters,
                "ev_calculation": p.has_ev_calculation,
                "odds_comparison": p.has_odds_comparison,
                "api_access": p.has_api_access,
                "backtesting": p.has_backtesting,
                "bankroll": p.has_bankroll,
                "hermes_agent": p.has_hermes_agent,
                "exports": p.has_export,
            },
        }
        for p in plans
    ]
