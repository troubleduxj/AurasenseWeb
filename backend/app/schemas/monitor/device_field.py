from typing import Any
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import CollectMode, FieldDataType
from app.schemas.base import SchemaBase


class DeviceFieldBase(SchemaBase):
    device_type_id: UUID
    code: str
    name: str
    data_type: FieldDataType
    unit: str | None = None
    source_path: str | None = None
    collect_mode: CollectMode = CollectMode.POLLING
    required: bool = False
    alarm_enabled: bool = False
    sort: int = 0
    description: str | None = None
    field_config: dict[str, Any] = Field(default_factory=dict)


class DeviceFieldCreate(DeviceFieldBase):
    pass


class DeviceFieldUpdate(SchemaBase):
    name: str | None = None
    unit: str | None = None
    source_path: str | None = None
    collect_mode: CollectMode | None = None
    required: bool | None = None
    alarm_enabled: bool | None = None
    sort: int | None = None
    description: str | None = None
    field_config: dict[str, Any] | None = None


class DeviceFieldRead(DeviceFieldBase):
    id: UUID
