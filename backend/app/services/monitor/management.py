from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.alarm_rule import AlarmRule
from app.models.monitor.datasource import Datasource
from app.models.monitor.device import Device
from app.models.monitor.device_field import DeviceField
from app.models.monitor.device_type import DeviceType
from app.repositories.monitor import catalog as catalog_repository
from app.repositories.monitor import management as management_repository
from app.schemas.monitor.alarm_record import AlarmRecordRead, AlarmRecordUpdate
from app.schemas.monitor.alarm_rule import AlarmRuleCreate, AlarmRuleRead, AlarmRuleUpdate
from app.schemas.monitor.datasource import DatasourceCreate, DatasourceRead, DatasourceUpdate
from app.schemas.monitor.device import DeviceCreate, DeviceRead, DeviceUpdate
from app.schemas.monitor.device_field import DeviceFieldCreate, DeviceFieldRead, DeviceFieldUpdate
from app.schemas.monitor.device_type import DeviceTypeCreate, DeviceTypeRead, DeviceTypeUpdate
from app.models.monitor.enums import AlarmStatus
from app.services.monitor.exceptions import MonitorConflictError, MonitorNotFoundError


async def create_datasource(session: AsyncSession, payload: DatasourceCreate) -> DatasourceRead:
    if await management_repository.get_datasource_by_code(session, payload.code):
        raise MonitorConflictError(f"Datasource code '{payload.code}' already exists")

    entity = Datasource(**payload.model_dump())
    await management_repository.add_datasource(session, entity)
    await session.commit()
    await session.refresh(entity)
    return DatasourceRead.model_validate(entity)


async def update_datasource(
    session: AsyncSession,
    datasource_id: UUID,
    payload: DatasourceUpdate,
) -> DatasourceRead:
    entity = await catalog_repository.get_datasource(session, datasource_id)
    if entity is None:
        raise MonitorNotFoundError("Datasource not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entity, field, value)

    await session.commit()
    await session.refresh(entity)
    return DatasourceRead.model_validate(entity)


async def create_alarm_rule(session: AsyncSession, payload: AlarmRuleCreate) -> AlarmRuleRead:
    if await management_repository.get_alarm_rule_by_code(session, payload.code):
        raise MonitorConflictError(f"Alarm rule code '{payload.code}' already exists")

    device_type, device, field = await _resolve_alarm_rule_targets(
        session,
        payload.device_type_id,
        payload.device_id,
        payload.field_id,
    )
    entity_data = payload.model_dump(
        exclude={"device_type_id", "device_id", "field_id"},
    )

    entity = AlarmRule(
        **entity_data,
        device_type_id=device_type.id if device_type else None,
        device_id=device.id if device else None,
        field_id=field.id if field else None,
    )
    await management_repository.add_alarm_rule(session, entity)
    await session.commit()
    await session.refresh(entity)
    return AlarmRuleRead.model_validate(entity)


async def update_alarm_rule(
    session: AsyncSession,
    rule_id: UUID,
    payload: AlarmRuleUpdate,
) -> AlarmRuleRead:
    entity = await catalog_repository.get_alarm_rule(session, rule_id)
    if entity is None:
        raise MonitorNotFoundError("Alarm rule not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entity, field, value)

    await session.commit()
    await session.refresh(entity)
    return AlarmRuleRead.model_validate(entity)


async def update_alarm_record(
    session: AsyncSession,
    record_id: UUID,
    payload: AlarmRecordUpdate,
) -> AlarmRecordRead:
    entity = await catalog_repository.get_alarm_record(session, record_id)
    if entity is None:
        raise MonitorNotFoundError("Alarm record not found")

    update_data = payload.model_dump(exclude_unset=True)
    next_status = update_data.get("status")
    now = datetime.now(timezone.utc)

    for field, value in update_data.items():
        setattr(entity, field, value)

    if next_status == AlarmStatus.ACKNOWLEDGED:
        entity.acknowledged_at = update_data.get("acknowledged_at") or entity.acknowledged_at or now
        if entity.resolved_at is not None:
            entity.resolved_at = None

    if next_status == AlarmStatus.RESOLVED:
        entity.acknowledged_at = update_data.get("acknowledged_at") or entity.acknowledged_at or now
        entity.resolved_at = update_data.get("resolved_at") or entity.resolved_at or now

    if next_status == AlarmStatus.ACTIVE:
        entity.resolved_at = None

    await session.commit()
    await session.refresh(entity)
    return AlarmRecordRead.model_validate(entity)


async def create_device_type(session: AsyncSession, payload: DeviceTypeCreate) -> DeviceTypeRead:
    if await management_repository.get_device_type_by_code(session, payload.code):
        raise MonitorConflictError(f"Device type code '{payload.code}' already exists")

    entity = DeviceType(**payload.model_dump())
    await management_repository.add_device_type(session, entity)
    await session.commit()
    await session.refresh(entity)
    return DeviceTypeRead.model_validate(entity)


async def update_device_type(
    session: AsyncSession,
    device_type_id: UUID,
    payload: DeviceTypeUpdate,
) -> DeviceTypeRead:
    entity = await catalog_repository.get_device_type(session, device_type_id)
    if entity is None:
        raise MonitorNotFoundError("Device type not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entity, field, value)

    await session.commit()
    await session.refresh(entity)
    return DeviceTypeRead.model_validate(entity)


async def create_device(session: AsyncSession, payload: DeviceCreate) -> DeviceRead:
    if await management_repository.get_device_by_code(session, payload.code):
        raise MonitorConflictError(f"Device code '{payload.code}' already exists")

    if await catalog_repository.get_device_type(session, payload.device_type_id) is None:
        raise MonitorNotFoundError("Device type not found")

    if payload.datasource_id and not await management_repository.datasource_exists(session, payload.datasource_id):
        raise MonitorNotFoundError("Datasource not found")

    entity = Device(**payload.model_dump())
    await management_repository.add_device(session, entity)
    await session.commit()
    await session.refresh(entity)
    return DeviceRead.model_validate(entity)


async def update_device(session: AsyncSession, device_id: UUID, payload: DeviceUpdate) -> DeviceRead:
    entity = await catalog_repository.get_device(session, device_id)
    if entity is None:
        raise MonitorNotFoundError("Device not found")

    update_data = payload.model_dump(exclude_unset=True)
    datasource_id = update_data.get("datasource_id")
    if datasource_id and not await management_repository.datasource_exists(session, datasource_id):
        raise MonitorNotFoundError("Datasource not found")

    for field, value in update_data.items():
        setattr(entity, field, value)

    await session.commit()
    await session.refresh(entity)
    return DeviceRead.model_validate(entity)


async def create_device_field(session: AsyncSession, payload: DeviceFieldCreate) -> DeviceFieldRead:
    if await catalog_repository.get_device_type(session, payload.device_type_id) is None:
        raise MonitorNotFoundError("Device type not found")

    if await management_repository.get_device_field_by_type_and_code(
        session,
        payload.device_type_id,
        payload.code,
    ):
        raise MonitorConflictError(
            f"Field code '{payload.code}' already exists for the selected device type",
        )

    entity = DeviceField(**payload.model_dump())
    await management_repository.add_device_field(session, entity)
    await session.commit()
    await session.refresh(entity)
    return DeviceFieldRead.model_validate(entity)


async def update_device_field(
    session: AsyncSession,
    field_id: UUID,
    payload: DeviceFieldUpdate,
) -> DeviceFieldRead:
    entity = await catalog_repository.get_device_field(session, field_id)
    if entity is None:
        raise MonitorNotFoundError("Device field not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(entity, field, value)

    await session.commit()
    await session.refresh(entity)
    return DeviceFieldRead.model_validate(entity)


async def rollback_on_integrity_error(session: AsyncSession, error: IntegrityError) -> None:
    await session.rollback()


async def _resolve_alarm_rule_targets(
    session: AsyncSession,
    device_type_id: UUID | None,
    device_id: UUID | None,
    field_id: UUID | None,
) -> tuple[DeviceType | None, Device | None, DeviceField | None]:
    device_type = None
    device = None
    field = None

    if device_type_id:
        device_type = await catalog_repository.get_device_type(session, device_type_id)
        if device_type is None:
            raise MonitorNotFoundError("Device type not found")

    if device_id:
        device = await catalog_repository.get_device(session, device_id)
        if device is None:
            raise MonitorNotFoundError("Device not found")

    if field_id:
        field = await catalog_repository.get_device_field(session, field_id)
        if field is None:
            raise MonitorNotFoundError("Device field not found")

    if device_type and device and device.device_type_id != device_type.id:
        raise MonitorConflictError("Selected device does not belong to the selected device type")

    if device_type and field and field.device_type_id != device_type.id:
        raise MonitorConflictError("Selected field does not belong to the selected device type")

    if device and field and field.device_type_id != device.device_type_id:
        raise MonitorConflictError("Selected field does not match the selected device")

    return device_type, device, field
