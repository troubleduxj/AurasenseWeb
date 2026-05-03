from __future__ import annotations

from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.department import SystemDepartment


async def list_departments(
    session: AsyncSession,
    *,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDepartment]:
    statement = select(SystemDepartment)

    if enabled is not None:
        statement = statement.where(SystemDepartment.enabled == enabled)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                SystemDepartment.code.ilike(pattern),
                SystemDepartment.name.ilike(pattern),
                SystemDepartment.leader.ilike(pattern),
                SystemDepartment.contact_phone.ilike(pattern),
                SystemDepartment.description.ilike(pattern),
            ),
        )

    statement = statement.order_by(SystemDepartment.sort.asc(), SystemDepartment.name.asc())
    return list((await session.scalars(statement)).all())


async def get_department(session: AsyncSession, department_id: UUID) -> SystemDepartment | None:
    return await session.get(SystemDepartment, department_id)


async def get_department_by_code(session: AsyncSession, code: str) -> SystemDepartment | None:
    statement = select(SystemDepartment).where(SystemDepartment.code == code)
    return await session.scalar(statement)


async def add_department(session: AsyncSession, entity: SystemDepartment) -> SystemDepartment:
    session.add(entity)
    await session.flush()
    return entity


async def delete_department(session: AsyncSession, entity: SystemDepartment) -> None:
    await session.delete(entity)
    await session.flush()


async def count_child_departments(session: AsyncSession, department_id: UUID) -> int:
    statement = select(SystemDepartment).where(SystemDepartment.parent_id == department_id)
    return len(list((await session.scalars(statement)).all()))
