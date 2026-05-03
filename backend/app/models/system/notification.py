"""Platform notification models."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformNotificationTemplate(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A reusable notification template.

    Templates define the content and default channels for a notification type.
    Variables are referenced as ``{variable_name}`` in the content string.
    """

    __tablename__ = "platform_notification_templates"

    code: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    channels: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


class PlatformNotification(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """An in-app notification record.

    Represents a notification sent to a specific user via the ``in_app`` channel.
    Other channels (email, sms, webhook) may be logged here for reference or
    stored in separate provider-specific tables.
    """

    __tablename__ = "platform_notifications"

    recipient_user_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("system_users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    recipient_identifier: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )
    template_code: Mapped[str | None] = mapped_column(
        String(64), nullable=True, index=True
    )
    title: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(16), nullable=False, default="normal")
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="in_app")
    category: Mapped[str] = mapped_column(
        String(32), nullable=False, default="notification", server_default="notification"
    )
    source_type: Mapped[str] = mapped_column(
        String(32), nullable=False, default="system_notification", server_default="system_notification"
    )
    target_route: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_id: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    target_label: Mapped[str | None] = mapped_column(String(255), nullable=True)
    handled_state: Mapped[str] = mapped_column(
        String(16), nullable=False, default="pending", server_default="pending"
    )
    handled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    read_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    clicked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    action_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, default=dict, nullable=True)
    is_read: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )

    __table_args__ = (
        Index("ix_platform_notifications_unread", "recipient_identifier", "is_read"),
        Index("ix_platform_notifications_category", "category"),
        Index("ix_platform_notifications_source_type", "source_type"),
        Index("ix_platform_notifications_handled_state", "handled_state"),
    )
