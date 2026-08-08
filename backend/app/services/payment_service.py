"""Payment service — Stripe integration stub for plan upgrades."""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.subscription import Plan, Subscription
from app.models.user import User


class PaymentService:
    """Handle payments and subscription management."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_user_subscription(self, user_id: uuid.UUID) -> Optional[dict]:
        """Get active subscription for user."""
        result = await self.db.execute(
            select(Subscription)
            .where(Subscription.user_id == user_id, Subscription.status == "active")
            .order_by(Subscription.created_at.desc())
            .limit(1)
        )
        sub = result.scalar_one_or_none()

        if not sub:
            # Check for free plan
            plan_result = await self.db.execute(select(Plan).where(Plan.slug == "free"))
            free_plan = plan_result.scalar_one_or_none()
            return {
                "plan": "free",
                "plan_name": "Free",
                "status": "active",
                "expires_at": None,
                "is_trial": False,
                "features": {
                    "has_advanced_filters": free_plan.has_advanced_filters if free_plan else False,
                    "has_api_access": False,
                    "has_backtesting": False,
                    "has_hermes_agent": False,
                },
            }

        plan_result = await self.db.execute(select(Plan).where(Plan.id == sub.plan_id))
        plan = plan_result.scalar_one_or_none()

        return {
            "plan": plan.slug if plan else "free",
            "plan_name": plan.name if plan else "Free",
            "status": sub.status,
            "expires_at": sub.expires_at.isoformat() if sub.expires_at else None,
            "is_trial": sub.is_trial,
            "trial_ends_at": sub.trial_ends_at.isoformat() if sub.trial_ends_at else None,
            "features": {
                "has_advanced_filters": plan.has_advanced_filters if plan else False,
                "has_api_access": plan.has_api_access if plan else False,
                "has_backtesting": plan.has_backtesting if plan else False,
                "has_hermes_agent": plan.has_hermes_agent if plan else False,
            },
        }

    async def create_checkout_session(
        self, user_id: uuid.UUID, plan_slug: str
    ) -> dict:
        """Create a checkout session (Stripe stub for MVP)."""
        plan_result = await self.db.execute(select(Plan).where(Plan.slug == plan_slug))
        plan = plan_result.scalar_one_or_none()
        if not plan:
            raise ValueError(f"Plan '{plan_slug}' not found")

        # In production: create Stripe Checkout Session
        # For MVP: simulate a checkout URL
        checkout_id = str(uuid.uuid4())[:8]
        checkout_url = f"http://localhost:3100/banca?checkout={checkout_id}&plan={plan_slug}"

        return {
            "checkout_id": checkout_id,
            "checkout_url": checkout_url,
            "plan": plan_slug,
            "plan_name": plan.name,
            "amount": plan.price_monthly,
            "currency": plan.currency,
            "status": "pending",
        }

    async def confirm_payment(self, user_id: uuid.UUID, plan_slug: str) -> dict:
        """Confirm payment and activate subscription."""
        plan_result = await self.db.execute(select(Plan).where(Plan.slug == plan_slug))
        plan = plan_result.scalar_one_or_none()
        if not plan:
            raise ValueError("Plan not found")

        # Cancel existing subscriptions
        existing = await self.db.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.status == "active",
            )
        )
        for sub in existing.scalars().all():
            sub.status = "canceled"
            sub.canceled_at = datetime.now(timezone.utc)

        # Create new subscription
        now = datetime.now(timezone.utc)
        is_premium = plan_slug != "free"

        subscription = Subscription(
            user_id=user_id,
            plan_id=plan.id,
            started_at=now,
            expires_at=now + timedelta(days=30) if is_premium else None,
            status="active",
            is_trial=False,
            payment_provider="stripe",
            payment_id=f"pay_{uuid.uuid4().hex[:12]}",
            auto_renew=is_premium,
        )
        self.db.add(subscription)
        await self.db.flush()

        # Upgrade user role if premium
        if is_premium:
            from app.models.user import Role
            role_result = await self.db.execute(select(Role).where(Role.name == "premium"))
            premium_role = role_result.scalar_one_or_none()
            if premium_role:
                user_result = await self.db.execute(select(User).where(User.id == user_id))
                user = user_result.scalar_one_or_none()
                if user:
                    user.role_id = premium_role.id

        await self.db.flush()
        return {
            "status": "active",
            "plan": plan_slug,
            "plan_name": plan.name,
            "expires_at": subscription.expires_at.isoformat() if subscription.expires_at else None,
        }
