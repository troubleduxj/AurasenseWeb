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
    category: str
    source_type: str
    target_route: str | None = None
    target_id: str | None = None
    target_label: str | None = None
    handled_state: str
    handled_at: datetime | None = None
    read_at: datetime | None = None
    clicked_at: datetime | None = None
    action_url: str | None = None
    meta: dict[str, object] | None = None
    is_read: bool
    created_at: datetime
    updated_at: datetime


class NotificationUnreadCount(SchemaBase):
    count: int


class NotificationChannelConfigRead(SchemaBase):
    id: UUID
    code: str
    name: str
    channel_type: str
    enabled: bool
    is_system: bool
    config_json: dict[str, object]
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class NotificationChannelConfigCreate(SchemaBase):
    code: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=1, max_length=128)
    channel_type: str = Field(min_length=2, max_length=32)
    enabled: bool = True
    is_system: bool = False
    config_json: dict[str, object] = Field(default_factory=dict)
    description: str | None = None


class NotificationChannelConfigUpdate(SchemaBase):
    name: str | None = Field(default=None, min_length=1, max_length=128)
    enabled: bool | None = None
    config_json: dict[str, object] | None = None
    description: str | None = None


class NotificationChannelTestRequest(SchemaBase):
    recipient: str = Field(min_length=1, max_length=255)
    title: str | None = Field(default="渠道测试通知", max_length=255)
    content: str = Field(min_length=1, max_length=2000)


class NotificationChannelTestResponse(SchemaBase):
    success: bool = True
    message: str


class NotificationDeliveryLogRead(SchemaBase):
    id: UUID
    notification_id: UUID | None = None
    channel_config_id: UUID | None = None
    channel_type: str
    recipient: str
    status: str
    title: str | None = None
    content: str
    error_message: str | None = None
    retry_count: int
    sent_at: datetime | None = None
    meta: dict[str, object]
    created_at: datetime
    updated_at: datetime
