from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemConfigBase(SchemaBase):
    key: str
    name: str
    category: str = "general"
    value: str
    value_type: str = "string"
    description: str | None = None
    sort: int = 0
    enabled: bool = True
    is_system: bool = False
    is_secret: bool = False


class SystemConfigCreate(SystemConfigBase):
    pass


class SystemConfigUpdate(SchemaBase):
    name: str | None = None
    category: str | None = None
    value: str | None = None
    value_type: str | None = None
    description: str | None = None
    sort: int | None = None
    enabled: bool | None = None
    is_system: bool | None = None
    is_secret: bool | None = None


class SystemConfigRead(SystemConfigBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


class SystemAuditLogRead(SchemaBase):
    id: UUID
    actor_user_id: UUID | None = None
    actor_username: str | None = None
    module: str
    action: str
    target_type: str | None = None
    target_id: str | None = None
    target_name: str | None = None
    status: str
    ip_address: str | None = None
    message: str | None = None
    detail: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
