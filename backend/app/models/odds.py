"""Odds, markets, and bookmaker models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow


class Bookmaker(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Betting house/bookmaker."""

    __tablename__ = "bookmaker"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    country_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=True
    )
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Quality metrics
    avg_margin_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    reliability_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0-100

    odds_snapshots: Mapped[list["OddsSnapshot"]] = relationship("OddsSnapshot", back_populates="bookmaker")


class Market(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Betting market type (e.g., 1X2, Over 2.5, Both to Score)."""

    __tablename__ = "market"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
        # result, goals, corners, cards, players, other
    )
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    selections: Mapped[list["Selection"]] = relationship("Selection", back_populates="market")


class Selection(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A specific selection within a market (e.g., 'Home Win' in 1X2)."""

    __tablename__ = "selection"

    market_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("market.id"), nullable=False
    )
    market: Mapped[Market] = relationship("Market", back_populates="selections")

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(50), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    odds_snapshots: Mapped[list["OddsSnapshot"]] = relationship("OddsSnapshot", back_populates="selection")


class OddsSnapshot(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Odds for a specific match + market + selection + bookmaker at a point in time."""

    __tablename__ = "odds_snapshot"

    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("match.id"), nullable=False, index=True
    )
    market_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("market.id"), nullable=False
    )
    selection_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("selection.id"), nullable=False
    )
    bookmaker_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bookmaker.id"), nullable=False
    )

    bookmaker: Mapped[Bookmaker] = relationship("Bookmaker", back_populates="odds_snapshots")
    selection: Mapped[Selection] = relationship("Selection", back_populates="odds_snapshots")

    # Odds values
    odd_decimal: Mapped[float] = mapped_column(Float, nullable=False)
    odd_fractional: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    odd_american: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Timing
    captured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )
    is_opening: Mapped[bool] = mapped_column(Boolean, default=False)
    is_closing: Mapped[bool] = mapped_column(Boolean, default=False)
    is_live: Mapped[bool] = mapped_column(Boolean, default=False)

    # Liquidity (when available)
    liquidity: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    max_stake: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Source info
    provider_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    raw_data: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON for audit
