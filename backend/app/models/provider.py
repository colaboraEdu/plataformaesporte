"""Data provider and health monitoring models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow


class DataProvider(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """External data provider configuration."""

    __tablename__ = "data_provider"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    provider_type: Mapped[str] = mapped_column(
        String(30), nullable=False
        # sports_data, odds, statistics, lineups, weather
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Connection
    base_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    api_key_encrypted: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rate_limit_per_minute: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    rate_limit_per_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Cost
    cost_per_call: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_budget: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Coverage
    supported_countries: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    supported_competitions: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    supported_markets: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(Integer, default=0)  # Higher = preferred
    is_fallback: Mapped[bool] = mapped_column(Boolean, default=False)

    # Health
    last_health_check: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    consecutive_failures: Mapped[int] = mapped_column(Integer, default=0)
    is_healthy: Mapped[bool] = mapped_column(Boolean, default=True)


class ProviderHealth(Base, UUIDPrimaryKeyMixin):
    """Health check log for data providers."""

    __tablename__ = "provider_health"

    provider_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("data_provider.id"), nullable=False, index=True
    )

    status: Mapped[str] = mapped_column(
        String(30), nullable=False
        # healthy, degraded, unhealthy, timeout, rate_limited
    )
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    error_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Data quality
    records_fetched: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    records_valid: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    data_freshness_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    missing_fields_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    checked_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    # No updated_at — health logs are immutable
