from typing import Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class DeviceTypeBase(SchemaBase):
    code: str
    name: str
    category: str
    description: str | None = None
    enabled: bool = True
    sort: int = 0
    metadata_config: dict[str, Any] = Field(default_factory=dict)


class DeviceTypeCreate(DeviceTypeBase):
    pass


class DeviceTypeUpdate(SchemaBase):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    enabled: bool | None = None
    sort: int | None = None
    metadata_config: dict[str, Any] | None = None


class DeviceTypeRead(DeviceTypeBase):
    id: UUID
