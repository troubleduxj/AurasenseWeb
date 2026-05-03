from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.dictionary import SystemDictData, SystemDictType
from app.models.system.user import SystemUser
from app.repositories.system import dictionary as dictionary_repository
from app.schemas.system.dictionary import (
    SystemDictDataCreate,
    SystemDictDataRead,
    SystemDictDataUpdate,
    SystemDictTypeCreate,
    SystemDictTypeRead,
    SystemDictTypeUpdate,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.operations import record_audit_log


async def list_system_dict_types(
    session: AsyncSession,
    *,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDictTypeRead]:
    rows = await dictionary_repository.list_dict_types(session, enabled=enabled, keyword=keyword)
    return [
        SystemDictTypeRead.model_validate(
            {
                **entity.__dict__,
                "item_count": item_count,
            },
        )
        for entity, item_count in rows
    ]


async def create_system_dict_type(
    session: AsyncSession,
    payload: SystemDictTypeCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemDictTypeRead:
    if await dictionary_repository.get_dict_type_by_code(session, payload.code):
        raise SystemConflictError(f"Dictionary type code '{payload.code}' already exists")

    entity = SystemDictType(
        code=payload.code,
        name=payload.name,
        category=payload.category,
        description=payload.description,
        sort=payload.sort,
        enabled=payload.enabled,
        is_system=payload.is_system,
    )
    await dictionary_repository.add_dict_type(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="create_type",
        target_type="dict_type",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Created dictionary type '{entity.code}'.",
        detail={"category": entity.category, "enabled": entity.enabled},
    )
    await session.commit()
    await session.refresh(entity)
    return SystemDictTypeRead.model_validate({**entity.__dict__, "item_count": 0})


async def update_system_dict_type(
    session: AsyncSession,
    type_id: UUID,
    payload: SystemDictTypeUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemDictTypeRead:
    entity = await dictionary_repository.get_dict_type(session, type_id)
    if entity is None:
        raise SystemNotFoundError("Dictionary type not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="update_type",
        target_type="dict_type",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Updated dictionary type '{entity.code}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    await session.refresh(entity)
    item_count = len(await dictionary_repository.list_dict_data(session, dict_type_id=entity.id))
    return SystemDictTypeRead.model_validate({**entity.__dict__, "item_count": item_count})


async def delete_system_dict_type(
    session: AsyncSession,
    type_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await dictionary_repository.get_dict_type(session, type_id)
    if entity is None:
        raise SystemNotFoundError("Dictionary type not found")
    if entity.is_system:
        raise SystemConflictError("System dictionary type cannot be deleted")

    type_code = entity.code
    await dictionary_repository.delete_dict_type(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="delete_type",
        target_type="dict_type",
        target_id=str(type_id),
        target_name=type_code,
        message=f"Deleted dictionary type '{type_code}'.",
        detail={},
    )
    await session.commit()


async def list_system_dict_data(
    session: AsyncSession,
    *,
    dict_type_id: UUID | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDictDataRead]:
    rows = await dictionary_repository.list_dict_data(
        session,
        dict_type_id=dict_type_id,
        enabled=enabled,
        keyword=keyword,
    )
    return [_build_dict_data_read(row) for row in rows]


async def create_system_dict_data(
    session: AsyncSession,
    payload: SystemDictDataCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemDictDataRead:
    dict_type = await dictionary_repository.get_dict_type(session, payload.dict_type_id)
    if dict_type is None:
        raise SystemNotFoundError("Dictionary type not found")
    if await dictionary_repository.get_dict_data_by_value(session, payload.dict_type_id, payload.value):
        raise SystemConflictError(f"Dictionary value '{payload.value}' already exists in '{dict_type.code}'")

    entity = SystemDictData(
        dict_type_id=payload.dict_type_id,
        label=payload.label,
        value=payload.value,
        color=payload.color,
        description=payload.description,
        sort=payload.sort,
        enabled=payload.enabled,
        is_default=payload.is_default,
    )
    await dictionary_repository.add_dict_data(session, entity)
    await _normalize_default_entry(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="create_data",
        target_type="dict_data",
        target_id=str(entity.id),
        target_name=f"{dict_type.code}:{entity.value}",
        message=f"Created dictionary data '{entity.value}' in '{dict_type.code}'.",
        detail={"dict_type": dict_type.code, "enabled": entity.enabled, "is_default": entity.is_default},
    )
    await session.commit()
    refreshed = await dictionary_repository.get_dict_data(session, entity.id)
    if refreshed is None:
        raise SystemNotFoundError("Dictionary data not found after creation")
    return _build_dict_data_read(refreshed)


async def update_system_dict_data(
    session: AsyncSession,
    data_id: UUID,
    payload: SystemDictDataUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemDictDataRead:
    entity = await dictionary_repository.get_dict_data(session, data_id)
    if entity is None:
        raise SystemNotFoundError("Dictionary data not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "value" in update_data and update_data["value"] != entity.value:
        conflict = await dictionary_repository.get_dict_data_by_value(session, entity.dict_type_id, update_data["value"])
        if conflict is not None and conflict.id != entity.id:
            raise SystemConflictError(
                f"Dictionary value '{update_data['value']}' already exists in '{entity.dict_type.code}'",
            )

    for field, value in update_data.items():
        setattr(entity, field, value)

    await _normalize_default_entry(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="update_data",
        target_type="dict_data",
        target_id=str(entity.id),
        target_name=f"{entity.dict_type.code}:{entity.value}",
        message=f"Updated dictionary data '{entity.value}' in '{entity.dict_type.code}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    refreshed = await dictionary_repository.get_dict_data(session, entity.id)
    if refreshed is None:
        raise SystemNotFoundError("Dictionary data not found after update")
    return _build_dict_data_read(refreshed)


async def delete_system_dict_data(
    session: AsyncSession,
    data_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await dictionary_repository.get_dict_data(session, data_id)
    if entity is None:
        raise SystemNotFoundError("Dictionary data not found")

    target_name = f"{entity.dict_type.code}:{entity.value}"
    await dictionary_repository.delete_dict_data(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.dictionary",
        action="delete_data",
        target_type="dict_data",
        target_id=str(data_id),
        target_name=target_name,
        message=f"Deleted dictionary data '{target_name}'.",
        detail={},
    )
    await session.commit()


async def _normalize_default_entry(session: AsyncSession, entity: SystemDictData) -> None:
    if not entity.is_default:
        return

    statement = select(SystemDictData).where(
        SystemDictData.dict_type_id == entity.dict_type_id,
        SystemDictData.id != entity.id,
        SystemDictData.is_default.is_(True),
    )
    rows = (await session.scalars(statement)).all()
    for row in rows:
        row.is_default = False


def _build_dict_data_read(entity: SystemDictData) -> SystemDictDataRead:
    return SystemDictDataRead.model_validate(
        {
            **entity.__dict__,
            "dict_type_code": entity.dict_type.code,
            "dict_type_name": entity.dict_type.name,
        },
    )
