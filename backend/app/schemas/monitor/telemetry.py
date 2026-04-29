from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import CollectMode, DeviceStatus, FieldDataType
from app.schemas.base import SchemaBase

TelemetryQuality = Literal["good", "warning", "alarm", "stale"]
TelemetryValue = float | int | bool | str


class TelemetrySampleRead(SchemaBase):
    timestamp: datetime
    value: TelemetryValue
    quality: TelemetryQuality
    in_alarm: bool = False


class TelemetryFieldHistoryRead(SchemaBase):
    field_id: UUID
    field_code: str
    field_name: str
    unit: str | None = None
    data_type: FieldDataType
    collect_mode: CollectMode
    source_path: str | None = None
    alarm_enabled: bool = False
    current_value: TelemetryValue
    min_value: float | int | None = None
    max_value: float | int | None = None
    avg_value: float | None = None
    sample_count: int
    latest_quality: TelemetryQuality
    samples: list[TelemetrySampleRead]


class TelemetryHistoryRead(SchemaBase):
    device_id: UUID
    device_code: str
    device_name: str
    device_status: DeviceStatus
    start_at: datetime
    end_at: datetime
    sample_interval_seconds: int
    fields: list[TelemetryFieldHistoryRead]


class TelemetryFieldSnapshotRead(SchemaBase):
    field_id: UUID
    field_code: str
    field_name: str
    unit: str | None = None
    data_type: FieldDataType
    collect_mode: CollectMode
    source_path: str | None = None
    alarm_enabled: bool = False
    value: TelemetryValue
    sampled_at: datetime
    quality: TelemetryQuality
    alarm_status: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class TelemetryDeviceSnapshotRead(SchemaBase):
    device_id: UUID
    device_code: str
    device_name: str
    device_status: DeviceStatus
    datasource_id: UUID | None = None
    sampled_at: datetime
    open_alarm_count: int
    fields: list[TelemetryFieldSnapshotRead]


class TelemetryRealtimeRead(SchemaBase):
    collected_at: datetime
    devices: list[TelemetryDeviceSnapshotRead]
