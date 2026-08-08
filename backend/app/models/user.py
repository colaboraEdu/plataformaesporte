"""User, Role, and Permission models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Table, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin, utcnow

# Association table: Role <-> Permission
role_permission = Table(
    "role_permission",
    Base.metadata,
    Column("role_id", UUID(as_uuid=True), ForeignKey("role.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", UUID(as_uuid=True), ForeignKey("permission.id", ondelete="CASCADE"), primary_key=True),
)


class Permission(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Fine-grained permission (e.g., 'read:matches', 'write:strategies')."""

    __tablename__ = "permission"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    resource: Mapped[str] = mapped_column(String(50), nullable=False)  # 'matches', 'strategies', etc.
    action: Mapped[str] = mapped_column(String(50), nullable=False)  # 'read', 'write', 'delete', 'admin'

    roles: Mapped[list["Role"]] = relationship(
        "Role", secondary=role_permission, back_populates="permissions"
    )


class Role(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """User role: visitor, free, premium, analyst, admin."""

    __tablename__ = "role"

    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    level: Mapped[int] = mapped_column(default=0, nullable=False)  # Hierarchy level

    users: Mapped[list["User"]] = relationship("User", back_populates="role")
    permissions: Mapped[list[Permission]] = relationship(
        "Permission", secondary=role_permission, back_populates="roles"
    )


class User(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Main user entity."""

    __tablename__ = "user"

    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    mfa_secret: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Session
    last_login_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_login_ip: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    refresh_token_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Relationships
    role_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("role.id"), nullable=False
    )
    role: Mapped[Role] = relationship("Role", back_populates="users")

    # Preferences
    timezone: Mapped[str] = mapped_column(String(50), default="America/Sao_Paulo")
    language: Mapped[str] = mapped_column(String(10), default="pt-BR")
    theme: Mapped[str] = mapped_column(String(20), default="system")  # light, dark, system

    # Responsible gaming
    is_self_excluded: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    self_excluded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    daily_deposit_limit: Mapped[Optional[float]] = mapped_column(nullable=True)
    loss_limit: Mapped[Optional[float]] = mapped_column(nullable=True)
    session_time_minutes: Mapped[Optional[int]] = mapped_column(nullable=True)

    def __repr__(self) -> str:
        return f"<User {self.email}>"
