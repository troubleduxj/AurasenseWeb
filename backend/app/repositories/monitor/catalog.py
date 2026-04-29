from __future__ import annotations

from typing import TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.alarm_rule import AlarmRule
from app.models.monitor.datasource import Datasource
from app.models.monitor.device import Device
from app.models.monitor.device_field import DeviceField
from app.models.monitor.device_type import DeviceType

ModelT = TypeVar("ModelT")


async def _list_entities(
    session: AsyncSession,
    model: type[ModelT],
    *order_by: object,
) -> list[ModelT]:
    statement = select(model)
    if order_by:
        statement = statement.order_by(*order_by)
    return list((await session.scalars(statement)).all())


async def _get_entity(session: AsyncSession, model: type[ModelT], entity_id: UUID) -> ModelT | None:
    return await session.get(model, entity_id)


async def list_datasources(session: AsyncSession) -> list[Datasource]:
    return await _list_entities(session, Datasource, Datasource.name)


async def get_datasource(session: AsyncSession, datasource_id: UUID) -> Datasource | None:
    return await _get_entity(session, Datasource, datasource_id)


async def list_device_types(session: AsyncSession) -> list[DeviceType]:
    return await _list_entities(session, DeviceType, DeviceType.sort, DeviceType.name)


async def get_device_type(session: AsyncSession, device_type_id: UUID) -> DeviceType | None:
    return await _get_entity(session, DeviceType, device_type_id)


async def list_device_fields(session: AsyncSession) -> list[DeviceField]:
    return await _list_entities(session, DeviceField, DeviceField.sort, DeviceField.name)


async def get_device_field(session: AsyncSession, field_id: UUID) -> DeviceField | None:
    return await _get_entity(session, DeviceField, field_id)


async def list_devices(session: AsyncSession) -> list[Device]:
    return await _list_entities(session, Device, Device.name)


async def get_device(session: AsyncSession, device_id: UUID) -> Device | None:
    return await _get_entity(session, Device, device_id)


async def list_alarm_rules(session: AsyncSession) -> list[AlarmRule]:
    return await _list_entities(session, AlarmRule, AlarmRule.name)


async def get_alarm_rule(session: AsyncSession, rule_id: UUID) -> AlarmRule | None:
    return await _get_entity(session, AlarmRule, rule_id)


async def list_alarm_records(session: AsyncSession) -> list[AlarmRecord]:
    return await _list_entities(session, AlarmRecord, AlarmRecord.first_triggered_at.desc())


async def get_alarm_record(session: AsyncSession, record_id: UUID) -> AlarmRecord | None:
    return await _get_entity(session, AlarmRecord, record_id)
