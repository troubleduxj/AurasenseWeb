from datetime import date, datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import DeviceStatus
from app.schemas.base import SchemaBase


class DeviceBase(SchemaBase):
    code: str
    name: str
    serial_number: str | None = None
    model: str | None = None
    location: str | None = None
    description: str | None = None
    device_type_id: UUID
    datasource_id: UUID | None = None
    status: DeviceStatus = DeviceStatus.OFFLINE
    enabled: bool = True
    install_date: date | None = None
    last_online_at: datetime | None = None
    metadata_config: dict[str, Any] = Field(default_factory=dict)


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(SchemaBase):
    name: str | None = None
    serial_number: str | None = None
    model: str | None = None
    location: str | None = None
    description: str | None = None
    datasource_id: UUID | None = None
    status: DeviceStatus | None = None
    enabled: bool | None = None
    install_date: date | None = None
    last_online_at: datetime | None = None
    metadata_config: dict[str, Any] | None = None


class DeviceRead(DeviceBase):
    id: UUID
