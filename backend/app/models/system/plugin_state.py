"""Plugin runtime state model.

Tracks the version, enabled/disabled status and migration level of every
plugin known to the platform.  The registry consults this table during
startup to decide which plugins to activate.
"""

from __future__ import annotations

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformPluginState(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persisted runtime state for a platform plugin."""

    __tablename__ = "platform_plugin_states"

    name: Mapped[str] = mapped_column(
        String(64), nullable=False, unique=True, index=True
    )
    version: Mapped[str] = mapped_column(String(32), nullable=False, default="0.1.0")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    migration_version: Mapped[str | None] = mapped_column(
        String(32), nullable=True, default=None
    )
    migration_branch: Mapped[str | None] = mapped_column(String(64), nullable=True)
