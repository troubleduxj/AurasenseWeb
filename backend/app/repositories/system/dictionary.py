from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.system.dictionary import SystemDictData, SystemDictType


async def list_dict_types(
    session: AsyncSession,
    *,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[tuple[SystemDictType, int]]:
    item_count = func.count(SystemDictData.id).label("item_count")
    statement = (
        select(SystemDictType, item_count)
        .outerjoin(SystemDictData, SystemDictData.dict_type_id == SystemDictType.id)
        .group_by(SystemDictType.id)
    )

    if enabled is not None:
        statement = statement.where(SystemDictType.enabled == enabled)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                SystemDictType.code.ilike(pattern),
                SystemDictType.name.ilike(pattern),
                SystemDictType.category.ilike(pattern),
                SystemDictType.description.ilike(pattern),
            ),
        )

    statement = statement.order_by(
        SystemDictType.category.asc(),
        SystemDictType.sort.asc(),
        SystemDictType.code.asc(),
    )
    return list((await session.execute(statement)).all())


async def get_dict_type(session: AsyncSession, type_id) -> SystemDictType | None:
    return await session.get(SystemDictType, type_id)


async def get_dict_type_by_code(session: AsyncSession, code: str) -> SystemDictType | None:
    statement = select(SystemDictType).where(SystemDictType.code == code)
    return await session.scalar(statement)


async def add_dict_type(session: AsyncSession, entity: SystemDictType) -> SystemDictType:
    session.add(entity)
    await session.flush()
    return entity


async def delete_dict_type(session: AsyncSession, entity: SystemDictType) -> None:
    await session.delete(entity)
    await session.flush()


async def list_dict_data(
    session: AsyncSession,
    *,
    dict_type_id=None,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDictData]:
    statement = select(SystemDictData).options(selectinload(SystemDictData.dict_type))

    if dict_type_id is not None:
        statement = statement.where(SystemDictData.dict_type_id == dict_type_id)
    if enabled is not None:
        statement = statement.where(SystemDictData.enabled == enabled)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.join(SystemDictData.dict_type).where(
            or_(
                SystemDictData.label.ilike(pattern),
                SystemDictData.value.ilike(pattern),
                SystemDictData.description.ilike(pattern),
                SystemDictType.code.ilike(pattern),
                SystemDictType.name.ilike(pattern),
            ),
        )

    statement = statement.order_by(
        SystemDictData.sort.asc(),
        SystemDictData.label.asc(),
        SystemDictData.value.asc(),
    )
    return list((await session.scalars(statement)).all())


async def get_dict_data(session: AsyncSession, data_id) -> SystemDictData | None:
    statement = (
        select(SystemDictData)
        .options(selectinload(SystemDictData.dict_type))
        .where(SystemDictData.id == data_id)
    )
    return await session.scalar(statement)


async def get_dict_data_by_value(
    session: AsyncSession,
    dict_type_id,
    value: str,
) -> SystemDictData | None:
    statement = select(SystemDictData).where(
        SystemDictData.dict_type_id == dict_type_id,
        SystemDictData.value == value,
    )
    return await session.scalar(statement)


async def add_dict_data(session: AsyncSession, entity: SystemDictData) -> SystemDictData:
    session.add(entity)
    await session.flush()
    return entity


async def delete_dict_data(session: AsyncSession, entity: SystemDictData) -> None:
    await session.delete(entity)
    await session.flush()
