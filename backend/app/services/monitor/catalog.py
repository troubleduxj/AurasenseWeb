from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.monitor import catalog as catalog_repository
from app.schemas.monitor.alarm_record import AlarmRecordRead
from app.schemas.monitor.alarm_rule import AlarmRuleRead
from app.schemas.monitor.datasource import DatasourceRead
from app.schemas.monitor.device import DeviceRead
from app.schemas.monitor.device_field import DeviceFieldRead
from app.schemas.monitor.device_type import DeviceTypeRead


async def list_datasources(session: AsyncSession) -> list[DatasourceRead]:
    entities = await catalog_repository.list_datasources(session)
    return [DatasourceRead.model_validate(entity) for entity in entities]


async def get_datasource(session: AsyncSession, datasource_id: UUID) -> DatasourceRead | None:
    entity = await catalog_repository.get_datasource(session, datasource_id)
    return DatasourceRead.model_validate(entity) if entity else None


async def list_device_types(session: AsyncSession) -> list[DeviceTypeRead]:
    entities = await catalog_repository.list_device_types(session)
    return [DeviceTypeRead.model_validate(entity) for entity in entities]


async def get_device_type(session: AsyncSession, device_type_id: UUID) -> DeviceTypeRead | None:
    entity = await catalog_repository.get_device_type(session, device_type_id)
    return DeviceTypeRead.model_validate(entity) if entity else None


async def list_device_fields(session: AsyncSession) -> list[DeviceFieldRead]:
    entities = await catalog_repository.list_device_fields(session)
    return [DeviceFieldRead.model_validate(entity) for entity in entities]


async def get_device_field(session: AsyncSession, field_id: UUID) -> DeviceFieldRead | None:
    entity = await catalog_repository.get_device_field(session, field_id)
    return DeviceFieldRead.model_validate(entity) if entity else None


async def list_devices(session: AsyncSession) -> list[DeviceRead]:
    entities = await catalog_repository.list_devices(session)
    return [DeviceRead.model_validate(entity) for entity in entities]


async def get_device(session: AsyncSession, device_id: UUID) -> DeviceRead | None:
    entity = await catalog_repository.get_device(session, device_id)
    return DeviceRead.model_validate(entity) if entity else None


async def list_alarm_rules(session: AsyncSession) -> list[AlarmRuleRead]:
    entities = await catalog_repository.list_alarm_rules(session)
    return [AlarmRuleRead.model_validate(entity) for entity in entities]


async def get_alarm_rule(session: AsyncSession, rule_id: UUID) -> AlarmRuleRead | None:
    entity = await catalog_repository.get_alarm_rule(session, rule_id)
    return AlarmRuleRead.model_validate(entity) if entity else None


async def list_alarm_records(session: AsyncSession) -> list[AlarmRecordRead]:
    entities = await catalog_repository.list_alarm_records(session)
    return [AlarmRecordRead.model_validate(entity) for entity in entities]


async def get_alarm_record(session: AsyncSession, record_id: UUID) -> AlarmRecordRead | None:
    entity = await catalog_repository.get_alarm_record(session, record_id)
    return AlarmRecordRead.model_validate(entity) if entity else None
