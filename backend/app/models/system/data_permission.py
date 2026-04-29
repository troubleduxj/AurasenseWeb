"""Platform data-permission rule model."""

from __future__ import annotations

from sqlalchemy import JSON, Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformDataPermissionRule(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A persisted data-permission rule.

    Rules are loaded into :class:`app.platform.data_permission.DataPermissionEngine`
    at application startup (or refreshed via an admin endpoint).
    """

    __tablename__ = "platform_data_permissions"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    row_filter: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    visible_fields: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    hidden_fields: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)
    role_codes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
