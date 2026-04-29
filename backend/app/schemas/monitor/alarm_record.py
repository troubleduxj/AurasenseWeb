from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import AlarmLevel, AlarmStatus
from app.schemas.base import SchemaBase


class AlarmRecordBase(SchemaBase):
    rule_id: UUID | None = None
    device_id: UUID
    field_id: UUID | None = None
    level: AlarmLevel
    status: AlarmStatus = AlarmStatus.ACTIVE
    current_value: str | None = None
    message: str
    threshold_snapshot: dict[str, Any] = Field(default_factory=dict)
    first_triggered_at: datetime
    last_triggered_at: datetime | None = None
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    detail: dict[str, Any] = Field(default_factory=dict)


class AlarmRecordCreate(AlarmRecordBase):
    pass


class AlarmRecordUpdate(SchemaBase):
    status: AlarmStatus | None = None
    current_value: str | None = None
    acknowledged_at: datetime | None = None
    resolved_at: datetime | None = None
    detail: dict[str, Any] | None = None


class AlarmRecordRead(AlarmRecordBase):
    id: UUID
