from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.monitor.datasource import Datasource
from app.models.monitor.alarm_rule import AlarmRule
from app.models.monitor.device import Device
from app.models.monitor.device_field import DeviceField
from app.models.monitor.device_type import DeviceType


async def get_datasource_by_code(session: AsyncSession, code: str) -> Datasource | None:
    statement = select(Datasource).where(Datasource.code == code)
    return await session.scalar(statement)


async def add_datasource(session: AsyncSession, entity: Datasource) -> Datasource:
    session.add(entity)
    await session.flush()
    return entity


async def get_alarm_rule_by_code(session: AsyncSession, code: str) -> AlarmRule | None:
    statement = select(AlarmRule).where(AlarmRule.code == code)
    return await session.scalar(statement)


async def add_alarm_rule(session: AsyncSession, entity: AlarmRule) -> AlarmRule:
    session.add(entity)
    await session.flush()
    return entity


async def get_device_type_by_code(session: AsyncSession, code: str) -> DeviceType | None:
    statement = select(DeviceType).where(DeviceType.code == code)
    return await session.scalar(statement)


async def add_device_type(session: AsyncSession, entity: DeviceType) -> DeviceType:
    session.add(entity)
    await session.flush()
    return entity


async def get_device_by_code(session: AsyncSession, code: str) -> Device | None:
    statement = select(Device).where(Device.code == code)
    return await session.scalar(statement)


async def add_device(session: AsyncSession, entity: Device) -> Device:
    session.add(entity)
    await session.flush()
    return entity


async def get_device_field_by_type_and_code(
    session: AsyncSession,
    device_type_id: UUID,
    code: str,
) -> DeviceField | None:
    statement = select(DeviceField).where(
        DeviceField.device_type_id == device_type_id,
        DeviceField.code == code,
    )
    return await session.scalar(statement)


async def add_device_field(session: AsyncSession, entity: DeviceField) -> DeviceField:
    session.add(entity)
    await session.flush()
    return entity


async def datasource_exists(session: AsyncSession, datasource_id: UUID) -> bool:
    return await session.get(Datasource, datasource_id) is not None
