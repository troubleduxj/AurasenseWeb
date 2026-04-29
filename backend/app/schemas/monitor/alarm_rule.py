from typing import Any
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import AlarmComparator, AlarmLevel
from app.schemas.base import SchemaBase


class AlarmRuleBase(SchemaBase):
    code: str
    name: str
    device_type_id: UUID | None = None
    device_id: UUID | None = None
    field_id: UUID | None = None
    level: AlarmLevel = AlarmLevel.WARNING
    comparator: AlarmComparator
    threshold_value: float | None = None
    recovery_value: float | None = None
    duration_seconds: int = 0
    enabled: bool = True
    message_template: str | None = None
    rule_config: dict[str, Any] = Field(default_factory=dict)


class AlarmRuleCreate(AlarmRuleBase):
    pass


class AlarmRuleUpdate(SchemaBase):
    name: str | None = None
    level: AlarmLevel | None = None
    comparator: AlarmComparator | None = None
    threshold_value: float | None = None
    recovery_value: float | None = None
    duration_seconds: int | None = None
    enabled: bool | None = None
    message_template: str | None = None
    rule_config: dict[str, Any] | None = None


class AlarmRuleRead(AlarmRuleBase):
    id: UUID
