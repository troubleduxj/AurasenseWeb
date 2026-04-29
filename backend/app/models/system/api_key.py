"""Platform API key model."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformApiKey(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An API key for machine-to-machine authentication.

    The raw key value is shown only once at creation time; only its
    hash and a short prefix are persisted.
    """

    __tablename__ = "platform_api_keys"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    key_hash: Mapped[str] = mapped_column(Text, nullable=False)
    key_prefix: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    owner_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("system_users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    scopes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    rate_limit: Mapped[str | None] = mapped_column(String(32), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )

    __table_args__ = (Index("ix_platform_api_keys_owner_active", "owner_id", "active"),)
