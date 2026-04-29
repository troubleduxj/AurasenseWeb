from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.audit_log import SystemAuditLog
from app.models.system.config_entry import SystemConfigEntry
from app.models.system.department import SystemDepartment
from app.models.system.dictionary import SystemDictData, SystemDictType
from app.models.system.menu import SystemMenu
from app.models.system.role import SystemRole


async def _upsert_by_id(
    session: AsyncSession,
    model: type[
        SystemRole
        | SystemMenu
        | SystemConfigEntry
        | SystemAuditLog
        | SystemDepartment
        | SystemDictType
        | SystemDictData
    ],
    entity_id: UUID,
    values: dict[str, object],
) -> (
    SystemRole
    | SystemMenu
    | SystemConfigEntry
    | SystemAuditLog
    | SystemDepartment
    | SystemDictType
    | SystemDictData
):
    entity = await session.get(model, entity_id)
    if entity is None:
        entity = model(id=entity_id, **values)
        session.add(entity)
    else:
        for field, value in values.items():
            setattr(entity, field, value)

    await session.flush()
    return entity


async def _upsert_dict_data(
    session: AsyncSession,
    entity_id: UUID,
    values: dict[str, object],
) -> SystemDictData:
    entity = await session.get(SystemDictData, entity_id)
    if entity is None:
        entity = await session.scalar(
            select(SystemDictData).where(
                SystemDictData.dict_type_id == values["dict_type_id"],
                SystemDictData.value == values["value"],
            ),
        )

    if entity is None:
        entity = SystemDictData(id=entity_id, **values)
        session.add(entity)
    else:
        for field, value in values.items():
            setattr(entity, field, value)

    await session.flush()
    return entity
