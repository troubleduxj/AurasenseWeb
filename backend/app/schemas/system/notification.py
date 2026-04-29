from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class NotificationRead(SchemaBase):
    id: UUID
    recipient_user_id: UUID | None = None
    recipient_identifier: str
    template_code: str | None = None
    title: str | None = None
    content: str
    priority: str
    channel: str
    read_at: datetime | None = None
    clicked_at: datetime | None = None
    action_url: str | None = None
    meta: dict[str, object] | None = None
    is_read: bool
    created_at: datetime
    updated_at: datetime


class NotificationUnreadCount(SchemaBase):
    count: int
