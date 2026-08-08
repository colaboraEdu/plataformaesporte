"""Bankroll management and bet recording models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow


class Bankroll(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """User bankroll management."""

    __tablename__ = "bankroll"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, unique=True, index=True
    )
    name: Mapped[str] = mapped_column(String(100), default="Minha Banca")

    # Balances
    initial_balance: Mapped[float] = mapped_column(Float, default=0.0)
    current_balance: Mapped[float] = mapped_column(Float, default=0.0)
    total_deposits: Mapped[float] = mapped_column(Float, default=0.0)
    total_withdrawals: Mapped[float] = mapped_column(Float, default=0.0)
    total_profit: Mapped[float] = mapped_column(Float, default=0.0)
    total_loss: Mapped[float] = mapped_column(Float, default=0.0)

    # Limits
    stake_limit_pct: Mapped[Optional[float]] = mapped_column(Float, default=5.0)  # Max % per bet
    daily_loss_limit: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    weekly_loss_limit: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    monthly_loss_limit: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    stop_loss_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Pause if drawdown exceeds
    stop_win_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Kelly
    use_kelly: Mapped[bool] = mapped_column(Boolean, default=False)
    kelly_fraction: Mapped[Optional[float]] = mapped_column(Float, default=0.25)  # Fractional Kelly

    # Performance
    total_bets: Mapped[int] = mapped_column(Integer, default=0)
    wins: Mapped[int] = mapped_column(Integer, default=0)
    roi_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    currency: Mapped[str] = mapped_column(String(3), default="BRL")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class BankrollTransaction(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Individual transaction (deposit, withdrawal, profit, loss)."""

    __tablename__ = "bankroll_transaction"

    bankroll_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bankroll.id"), nullable=False, index=True
    )
    type: Mapped[str] = mapped_column(
        String(30), nullable=False
        # deposit, withdrawal, profit, loss, adjustment
    )
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    balance_before: Mapped[float] = mapped_column(Float, nullable=False)
    balance_after: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Reference to bet if applicable
    bet_record_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bet_record.id"), nullable=True
    )


class BetRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Manual or automated bet record."""

    __tablename__ = "bet_record"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, index=True
    )
    bankroll_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("bankroll.id"), nullable=True
    )

    # Match info
    match_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("match.id"), nullable=True
    )
    market_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("market.id"), nullable=True
    )
    selection_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("selection.id"), nullable=True
    )

    # Bet details
    stake: Mapped[float] = mapped_column(Float, nullable=False)
    odd: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default="pending"
        # pending, won, lost, void, half_won, half_lost
    )
    result: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    # Financial
    profit_loss: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    actual_return: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Reference
    opportunity_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("opportunity.id"), nullable=True
    )
    strategy_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("strategy.id"), nullable=True
    )

    # Notes
    bookmaker_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # Comma-separated

    placed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    settled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
