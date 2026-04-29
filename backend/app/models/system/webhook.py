"""Platform webhook subscription model."""

from __future__ import annotations

from sqlalchemy import Boolean, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformWebhookSubscription(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A webhook subscription for outbound event delivery."""

    __tablename__ = "platform_webhook_subscriptions"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    url: Mapped[str] = mapped_column(Text, nullable=False)
    events: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    secret: Mapped[str | None] = mapped_column(Text, nullable=True)
    active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )
    retry_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=3, server_default="3"
    )
    last_status: Mapped[str | None] = mapped_column(String(16), nullable=True)
    last_response: Mapped[str | None] = mapped_column(Text, nullable=True)
