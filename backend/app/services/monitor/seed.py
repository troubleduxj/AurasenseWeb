from __future__ import annotations

from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.alarm_rule import AlarmRule
from app.models.monitor.datasource import Datasource
from app.models.monitor.device import Device
from app.models.monitor.device_field import DeviceField
from app.models.monitor.device_type import DeviceType
from app.models.monitor.enums import (
    AlarmComparator,
    AlarmLevel,
    AlarmStatus,
    CollectMode,
    DatasourceType,
    DeviceStatus,
    FieldDataType,
)

SEED_IDS = {
    "datasource_main": UUID("11111111-1111-1111-1111-111111111111"),
    "device_type_host": UUID("22222222-2222-2222-2222-222222222222"),
    "field_temperature": UUID("33333333-3333-3333-3333-333333333331"),
    "field_pressure": UUID("33333333-3333-3333-3333-333333333332"),
    "device_host_001": UUID("44444444-4444-4444-4444-444444444444"),
    "alarm_rule_high_temp": UUID("55555555-5555-5555-5555-555555555555"),
    "alarm_record_active": UUID("66666666-6666-6666-6666-666666666666"),
}


async def _upsert_by_id(
    session: AsyncSession,
    model: type[Datasource | DeviceType | DeviceField | Device | AlarmRule | AlarmRecord],
    entity_id: UUID,
    values: dict[str, object],
) -> Datasource | DeviceType | DeviceField | Device | AlarmRule | AlarmRecord:
    entity = await session.get(model, entity_id)
    if entity is None:
        entity = model(id=entity_id, **values)
        session.add(entity)
    else:
        for field, value in values.items():
            setattr(entity, field, value)

    await session.flush()
    return entity


async def seed_monitoring_demo_data(session: AsyncSession) -> None:
    await _upsert_by_id(
        session,
        Datasource,
        SEED_IDS["datasource_main"],
        {
            "code": "primary-tsdb",
            "name": "Primary Time-Series Collector",
            "type": DatasourceType.TDENGINE,
            "description": "Generic time-series collector used for demonstration and local sandbox data.",
            "enabled": True,
            "connection_config": {
                "host": "127.0.0.1",
                "port": 6030,
                "database": "device_monitor_ts",
            },
            "polling_config": {"interval_seconds": 5, "timeout_seconds": 3},
        },
    )

    await _upsert_by_id(
        session,
        DeviceType,
        SEED_IDS["device_type_host"],
        {
            "code": "standard-asset",
            "name": "Standard Asset",
            "category": "operations",
            "description": "Generic managed asset with realtime telemetry and alarm support for demo purposes.",
            "enabled": True,
            "sort": 10,
            "metadata_config": {"dashboard_template": "standard", "supports_alarm": True},
        },
    )

    await _upsert_by_id(
        session,
        DeviceField,
        SEED_IDS["field_temperature"],
        {
            "device_type_id": SEED_IDS["device_type_host"],
            "code": "temperature",
            "name": "Temperature",
            "data_type": FieldDataType.FLOAT,
            "unit": "C",
            "source_path": "telemetry.temperature",
            "collect_mode": CollectMode.POLLING,
            "required": True,
            "alarm_enabled": True,
            "sort": 10,
            "description": "Main process temperature.",
            "field_config": {"precision": 2, "display_color": "warning"},
        },
    )

    await _upsert_by_id(
        session,
        DeviceField,
        SEED_IDS["field_pressure"],
        {
            "device_type_id": SEED_IDS["device_type_host"],
            "code": "pressure",
            "name": "Pressure",
            "data_type": FieldDataType.FLOAT,
            "unit": "bar",
            "source_path": "telemetry.pressure",
            "collect_mode": CollectMode.POLLING,
            "required": True,
            "alarm_enabled": True,
            "sort": 20,
            "description": "Pipe pressure for production line.",
            "field_config": {"precision": 2, "display_color": "primary"},
        },
    )

    await _upsert_by_id(
        session,
        Device,
        SEED_IDS["device_host_001"],
        {
            "code": "ASSET-001",
            "name": "Pilot Asset 001",
            "serial_number": "SN-ASSET-001",
            "model": "PLATFORM-X1",
            "location": "Zone A / Segment 1",
            "description": "Sample monitored asset for sandbox validation and local demo walkthroughs.",
            "device_type_id": SEED_IDS["device_type_host"],
            "datasource_id": SEED_IDS["datasource_main"],
            "status": DeviceStatus.ONLINE,
            "enabled": True,
            "install_date": date(2025, 9, 1),
            "last_online_at": datetime(2026, 4, 18, 20, 30, tzinfo=timezone.utc),
            "metadata_config": {"shift_group": "A", "owner": "operations-team"},
        },
    )

    await _upsert_by_id(
        session,
        AlarmRule,
        SEED_IDS["alarm_rule_high_temp"],
        {
            "code": "temperature-threshold-demo",
            "name": "High Temperature Threshold",
            "device_type_id": SEED_IDS["device_type_host"],
            "device_id": None,
            "field_id": SEED_IDS["field_temperature"],
            "level": AlarmLevel.CRITICAL,
            "comparator": AlarmComparator.GTE,
            "threshold_value": 85.0,
            "recovery_value": 80.0,
            "duration_seconds": 30,
            "enabled": True,
            "message_template": "Temperature exceeded threshold for 30 seconds.",
            "rule_config": {"notify_channels": ["ui", "email"]},
        },
    )

    await _upsert_by_id(
        session,
        AlarmRecord,
        SEED_IDS["alarm_record_active"],
        {
            "rule_id": SEED_IDS["alarm_rule_high_temp"],
            "device_id": SEED_IDS["device_host_001"],
            "field_id": SEED_IDS["field_temperature"],
            "level": AlarmLevel.CRITICAL,
            "status": AlarmStatus.ACTIVE,
            "current_value": "87.4",
            "message": "Pilot Asset 001 temperature exceeded threshold.",
            "threshold_snapshot": {"threshold_value": 85.0, "recovery_value": 80.0},
            "first_triggered_at": datetime(2026, 4, 18, 20, 15, tzinfo=timezone.utc),
            "last_triggered_at": datetime(2026, 4, 18, 20, 29, tzinfo=timezone.utc),
            "acknowledged_at": None,
            "resolved_at": None,
            "detail": {"datasource_code": "primary-tsdb", "source_path": "telemetry.temperature"},
        },
    )

    await session.commit()


async def monitoring_demo_data_exists(session: AsyncSession) -> bool:
    statement = select(DeviceType.id).limit(1)
    return (await session.scalar(statement)) is not None


async def seed_monitoring_baseline(session: AsyncSession) -> None:
    await seed_monitoring_demo_data(session)


async def monitoring_baseline_exists(session: AsyncSession) -> bool:
    return await monitoring_demo_data_exists(session)
