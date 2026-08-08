"""Notification, Alert, Favorite, and AuditLog models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow


class Alert(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """User-configured alert/notification rule."""

    __tablename__ = "alert"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    # Trigger type
    trigger_type: Mapped[str] = mapped_column(
        String(50), nullable=False
        # new_opportunity, odd_above, odd_below, odd_change,
        # prob_change, confidence_change, lineup_confirmed,
        # injury, match_start, strategy_triggered, bankroll_limit, exposure_limit
    )

    # Trigger conditions (JSON for flexibility)
    trigger_config: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    # Channels
    notify_in_app: Mapped[bool] = mapped_column(Boolean, default=True)
    notify_email: Mapped[bool] = mapped_column(Boolean, default=False)
    notify_push: Mapped[bool] = mapped_column(Boolean, default=False)
    notify_telegram: Mapped[bool] = mapped_column(Boolean, default=False)
    notify_webhook: Mapped[bool] = mapped_column(Boolean, default=False)
    webhook_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_triggered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Notification(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A notification sent to a user."""

    __tablename__ = "notification"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, index=True
    )
    alert_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("alert.id"), nullable=True
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)

    # Type and category
    type: Mapped[str] = mapped_column(
        String(50), nullable=False
        # opportunity, alert, system, educational, responsible_gaming
    )
    channel: Mapped[str] = mapped_column(
        String(30), default="in_app"
        # in_app, email, push, telegram, webhook
    )

    # Status
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_delivered: Mapped[bool] = mapped_column(Boolean, default=False)

    # Action (optional deep link)
    action_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    action_payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Priority
    priority: Mapped[str] = mapped_column(
        String(20), default="normal"
        # low, normal, high, urgent
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )


class Favorite(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """User favorites (matches, teams, competitions)."""

    __tablename__ = "favorite"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, index=True
    )
    entity_type: Mapped[str] = mapped_column(
        String(30), nullable=False
        # match, team, competition, strategy, market
    )
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class AuditLog(Base, UUIDPrimaryKeyMixin):
    """Immutable audit trail for all significant actions."""

    __tablename__ = "audit_log"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=True, index=True
    )
    action: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    resource: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Details
    data_before: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    data_after: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    changes: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Context
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    model_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    # No updated_at — audit logs are immutable
