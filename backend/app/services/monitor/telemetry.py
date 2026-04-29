from __future__ import annotations

import math
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.device import Device
from app.models.monitor.device_field import DeviceField
from app.models.monitor.enums import AlarmStatus, DeviceStatus, FieldDataType
from app.repositories.monitor import catalog as catalog_repository
from app.schemas.monitor.telemetry import (
    TelemetryDeviceSnapshotRead,
    TelemetryFieldHistoryRead,
    TelemetryFieldSnapshotRead,
    TelemetryHistoryRead,
    TelemetryQuality,
    TelemetryRealtimeRead,
    TelemetrySampleRead,
)
from app.services.monitor.exceptions import MonitorNotFoundError


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _iter_timestamps(start_at: datetime, end_at: datetime, interval_seconds: int) -> list[datetime]:
    timestamps: list[datetime] = []
    cursor = start_at
    while cursor <= end_at:
        timestamps.append(cursor)
        cursor += timedelta(seconds=interval_seconds)

    if timestamps[-1] != end_at:
        timestamps.append(end_at)

    return timestamps


def _numeric_field(field: DeviceField) -> bool:
    return field.data_type in {FieldDataType.FLOAT, FieldDataType.INTEGER}


def _field_seed(device: Device, field: DeviceField) -> int:
    return sum(ord(char) for char in f"{device.code}:{field.code}")


def _field_baseline(device: Device, field: DeviceField) -> float:
    seed = _field_seed(device, field)

    if "temp" in field.code:
        return 68 + seed % 8

    if "pressure" in field.code:
        return 4.2 + (seed % 7) * 0.18

    if field.data_type == FieldDataType.INTEGER:
        return 40 + seed % 20

    return 10 + (seed % 12) * 0.35


def _field_precision(field: DeviceField) -> int:
    precision = field.field_config.get("precision")
    if isinstance(precision, int):
        return precision
    return 0 if field.data_type == FieldDataType.INTEGER else 2


def _normalize_numeric(field: DeviceField, value: float) -> float | int:
    precision = _field_precision(field)
    if field.data_type == FieldDataType.INTEGER:
        return int(round(value))
    return round(value, precision)


def _alarm_threshold(record: AlarmRecord | None) -> float | None:
    if record is None:
        return None

    threshold = record.threshold_snapshot.get("threshold_value")
    return float(threshold) if isinstance(threshold, (int, float)) else None


def _alarm_window_factor(record: AlarmRecord | None, timestamp: datetime) -> float:
    if record is None:
        return 0.0

    anchor = _as_utc(record.first_triggered_at)
    distance_minutes = abs((timestamp - anchor).total_seconds()) / 60
    if distance_minutes > 120:
        return 0.0

    factor = max(0.0, 1 - distance_minutes / 120)
    if record.status == AlarmStatus.ACTIVE and timestamp >= anchor:
        factor = max(factor, 0.35)

    if record.status == AlarmStatus.ACKNOWLEDGED and timestamp >= anchor:
        factor = max(factor, 0.2)

    return factor


def _build_numeric_value(device: Device, field: DeviceField, timestamp: datetime, record: AlarmRecord | None) -> float | int:
    baseline = _field_baseline(device, field)
    seed = _field_seed(device, field)
    minutes_from_midnight = timestamp.hour * 60 + timestamp.minute
    slow_wave = math.sin((minutes_from_midnight + seed % 19) / 35)
    fast_wave = math.cos((minutes_from_midnight + seed % 11) / 18)
    value = baseline + slow_wave * 1.8 + fast_wave * 0.7

    threshold = _alarm_threshold(record)
    if threshold is not None:
        factor = _alarm_window_factor(record, timestamp)
        value += factor * max(0.0, threshold - baseline + 2.4)

    if device.status == DeviceStatus.OFFLINE:
        value -= 0.8

    return _normalize_numeric(field, value)


def _build_discrete_value(device: Device, field: DeviceField, record: AlarmRecord | None) -> bool | str:
    if field.data_type == FieldDataType.BOOLEAN:
        return device.status == DeviceStatus.ONLINE

    if record is not None and record.status in {AlarmStatus.ACTIVE, AlarmStatus.ACKNOWLEDGED}:
        return "alerting"

    return "running" if device.status == DeviceStatus.ONLINE else "stopped"


def _latest_alarm_by_field(alarm_records: list[AlarmRecord]) -> dict[UUID, AlarmRecord]:
    result: dict[UUID, AlarmRecord] = {}
    for record in alarm_records:
        if record.field_id is None:
            continue

        current = result.get(record.field_id)
        if current is None or record.first_triggered_at > current.first_triggered_at:
            result[record.field_id] = record
    return result


def _sample_quality(
    device: Device,
    numeric_value: float | int | None,
    record: AlarmRecord | None,
    timestamp: datetime,
) -> TelemetryQuality:
    if device.status == DeviceStatus.OFFLINE:
        return "stale"

    threshold = _alarm_threshold(record)
    if threshold is not None and numeric_value is not None and float(numeric_value) >= threshold:
        return "alarm"

    if record is not None and record.status == AlarmStatus.ACKNOWLEDGED and _alarm_window_factor(record, timestamp) > 0:
        return "warning"

    return "good"


async def get_realtime_snapshot(session: AsyncSession) -> TelemetryRealtimeRead:
    devices = await catalog_repository.list_devices(session)
    fields = await catalog_repository.list_device_fields(session)
    alarm_records = await catalog_repository.list_alarm_records(session)

    fields_by_type_id: dict[UUID, list[DeviceField]] = defaultdict(list)
    for field in fields:
        fields_by_type_id[field.device_type_id].append(field)

    alarms_by_device_id: dict[UUID, list[AlarmRecord]] = defaultdict(list)
    for record in alarm_records:
        if record.status == AlarmStatus.RESOLVED:
            continue
        alarms_by_device_id[record.device_id].append(record)

    snapshots: list[TelemetryDeviceSnapshotRead] = []
    collected_at = datetime.now(timezone.utc)

    for device in devices:
        device_alarms = alarms_by_device_id.get(device.id, [])
        alarm_by_field = _latest_alarm_by_field(device_alarms)
        field_snapshots: list[TelemetryFieldSnapshotRead] = []

        for field in sorted(fields_by_type_id.get(device.device_type_id, []), key=lambda item: item.sort):
            record = alarm_by_field.get(field.id)
            if _numeric_field(field):
                value = _build_numeric_value(device, field, collected_at, record)
                quality = _sample_quality(device, value, record, collected_at)
            else:
                value = _build_discrete_value(device, field, record)
                quality = "stale" if device.status == DeviceStatus.OFFLINE else "good"

            field_snapshots.append(
                TelemetryFieldSnapshotRead(
                    field_id=field.id,
                    field_code=field.code,
                    field_name=field.name,
                    unit=field.unit,
                    data_type=field.data_type,
                    collect_mode=field.collect_mode,
                    source_path=field.source_path,
                    alarm_enabled=field.alarm_enabled,
                    value=value,
                    sampled_at=collected_at,
                    quality=quality,
                    alarm_status=record.status.value if record else None,
                    metadata={
                        "description": field.description,
                        "precision": field.field_config.get("precision"),
                    },
                )
            )

        snapshots.append(
            TelemetryDeviceSnapshotRead(
                device_id=device.id,
                device_code=device.code,
                device_name=device.name,
                device_status=device.status,
                datasource_id=device.datasource_id,
                sampled_at=collected_at,
                open_alarm_count=len(device_alarms),
                fields=field_snapshots,
            )
        )

    return TelemetryRealtimeRead(collected_at=collected_at, devices=snapshots)


async def get_telemetry_history(
    session: AsyncSession,
    *,
    device_id: UUID,
    start_at: datetime,
    end_at: datetime,
    field_id: UUID | None = None,
    sample_interval_seconds: int = 300,
) -> TelemetryHistoryRead:
    if sample_interval_seconds < 60:
        sample_interval_seconds = 60
    if sample_interval_seconds > 3600:
        sample_interval_seconds = 3600

    start_at = _as_utc(start_at)
    end_at = _as_utc(end_at)

    if end_at <= start_at:
        raise ValueError("end_at must be later than start_at")

    device = await catalog_repository.get_device(session, device_id)
    if device is None:
        raise MonitorNotFoundError("Device not found")

    all_fields = await catalog_repository.list_device_fields(session)
    device_fields = [item for item in all_fields if item.device_type_id == device.device_type_id]
    if field_id is not None:
        device_fields = [item for item in device_fields if item.id == field_id]

    alarm_records = await catalog_repository.list_alarm_records(session)
    device_alarms = [item for item in alarm_records if item.device_id == device.id]
    alarm_by_field = _latest_alarm_by_field(device_alarms)
    timestamps = _iter_timestamps(start_at, end_at, sample_interval_seconds)

    field_histories: list[TelemetryFieldHistoryRead] = []

    for field in sorted(device_fields, key=lambda item: item.sort):
        record = alarm_by_field.get(field.id)
        samples: list[TelemetrySampleRead] = []
        numeric_values: list[float] = []

        for timestamp in timestamps:
            if _numeric_field(field):
                value = _build_numeric_value(device, field, timestamp, record)
                numeric_value = float(value)
                numeric_values.append(numeric_value)
                quality = _sample_quality(device, value, record, timestamp)
            else:
                value = _build_discrete_value(device, field, record)
                numeric_value = None
                quality = "stale" if device.status == DeviceStatus.OFFLINE else "good"

            samples.append(
                TelemetrySampleRead(
                    timestamp=timestamp,
                    value=value,
                    quality=quality,
                    in_alarm=quality == "alarm",
                )
            )

        current_value = samples[-1].value
        field_histories.append(
            TelemetryFieldHistoryRead(
                field_id=field.id,
                field_code=field.code,
                field_name=field.name,
                unit=field.unit,
                data_type=field.data_type,
                collect_mode=field.collect_mode,
                source_path=field.source_path,
                alarm_enabled=field.alarm_enabled,
                current_value=current_value,
                min_value=min(numeric_values) if numeric_values else None,
                max_value=max(numeric_values) if numeric_values else None,
                avg_value=round(sum(numeric_values) / len(numeric_values), 3) if numeric_values else None,
                sample_count=len(samples),
                latest_quality=samples[-1].quality,
                samples=samples,
            )
        )

    return TelemetryHistoryRead(
        device_id=device.id,
        device_code=device.code,
        device_name=device.name,
        device_status=device.status,
        start_at=start_at,
        end_at=end_at,
        sample_interval_seconds=sample_interval_seconds,
        fields=field_histories,
    )
