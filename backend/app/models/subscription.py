"""Subscription and Plan models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow


class Plan(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Subscription plan: free, premium_monthly, premium_yearly, enterprise."""

    __tablename__ = "plan"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Pricing
    price_monthly: Mapped[float] = mapped_column(Float, nullable=False)
    price_yearly: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(3), default="BRL")

    # Features
    max_favorites: Mapped[int] = mapped_column(Integer, default=5)
    max_strategies: Mapped[int] = mapped_column(Integer, default=3)
    max_alerts: Mapped[int] = mapped_column(Integer, default=5)
    max_backtests_per_day: Mapped[int] = mapped_column(Integer, default=1)
    has_advanced_filters: Mapped[bool] = mapped_column(Boolean, default=False)
    has_ev_calculation: Mapped[bool] = mapped_column(Boolean, default=False)
    has_odds_comparison: Mapped[bool] = mapped_column(Boolean, default=False)
    has_api_access: Mapped[bool] = mapped_column(Boolean, default=False)
    has_backtesting: Mapped[bool] = mapped_column(Boolean, default=False)
    has_bankroll: Mapped[bool] = mapped_column(Boolean, default=False)
    has_hermes_agent: Mapped[bool] = mapped_column(Boolean, default=False)
    has_export: Mapped[bool] = mapped_column(Boolean, default=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    subscriptions: Mapped[list["Subscription"]] = relationship("Subscription", back_populates="plan")


class Subscription(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """User subscription to a plan."""

    __tablename__ = "subscription"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("plan.id"), nullable=False
    )

    # Dates
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    canceled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    status: Mapped[str] = mapped_column(
        String(30),
        default="active",
        nullable=False,
        # active, canceled, expired, past_due, trial
    )
    is_trial: Mapped[bool] = mapped_column(Boolean, default=False)
    trial_ends_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Payment
    payment_provider: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    payment_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=True)

    plan: Mapped[Plan] = relationship("Plan", back_populates="subscriptions")
