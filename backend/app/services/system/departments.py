from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.department import SystemDepartment
from app.models.system.user import SystemUser
from app.repositories.system import departments as department_repository
from app.schemas.system.department import (
    SystemDepartmentCreate,
    SystemDepartmentRead,
    SystemDepartmentTreeRead,
    SystemDepartmentUpdate,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.operations import record_audit_log


def _build_department_reads(departments: list[SystemDepartment]) -> list[SystemDepartmentRead]:
    name_map = {item.id: item.name for item in departments}
    return [
        SystemDepartmentRead(
            id=item.id,
            parent_id=item.parent_id,
            parent_name=name_map.get(item.parent_id) if item.parent_id else None,
            code=item.code,
            name=item.name,
            leader=item.leader,
            contact_phone=item.contact_phone,
            description=item.description,
            sort=item.sort,
            enabled=item.enabled,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )
        for item in departments
    ]


def _build_department_tree(departments: list[SystemDepartment]) -> list[SystemDepartmentTreeRead]:
    nodes = {
        item.id: SystemDepartmentTreeRead(
            id=item.id,
            parent_id=item.parent_id,
            code=item.code,
            name=item.name,
            leader=item.leader,
            contact_phone=item.contact_phone,
            description=item.description,
            sort=item.sort,
            enabled=item.enabled,
        )
        for item in departments
    }
    roots: list[SystemDepartmentTreeRead] = []
    for item in sorted(departments, key=lambda row: (row.sort, row.name)):
        node = nodes[item.id]
        if item.parent_id and item.parent_id in nodes:
            nodes[item.parent_id].children.append(node)
        else:
            roots.append(node)
    return roots


async def list_system_departments(
    session: AsyncSession,
    *,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDepartmentRead]:
    departments = await department_repository.list_departments(session, enabled=enabled, keyword=keyword)
    return _build_department_reads(departments)


async def list_system_department_tree(
    session: AsyncSession,
    *,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemDepartmentTreeRead]:
    departments = await department_repository.list_departments(session, enabled=enabled, keyword=keyword)
    return _build_department_tree(departments)


async def create_system_department(
    session: AsyncSession,
    payload: SystemDepartmentCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemDepartmentRead:
    if await department_repository.get_department_by_code(session, payload.code):
        raise SystemConflictError(f"Department code '{payload.code}' already exists")
    if payload.parent_id is not None and await department_repository.get_department(session, payload.parent_id) is None:
        raise SystemNotFoundError("Parent department not found")

    entity = SystemDepartment(**payload.model_dump())
    await department_repository.add_department(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.department",
        action="create",
        target_type="system_department",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Created system department '{entity.code}'.",
        detail={"parent_id": str(entity.parent_id) if entity.parent_id else None, "enabled": entity.enabled},
    )
    await session.commit()
    return await get_system_department_read(session, entity.id)


async def update_system_department(
    session: AsyncSession,
    department_id: UUID,
    payload: SystemDepartmentUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemDepartmentRead:
    entity = await department_repository.get_department(session, department_id)
    if entity is None:
        raise SystemNotFoundError("Department not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "parent_id" in update_data:
        parent_id = update_data["parent_id"]
        if parent_id == department_id:
            raise SystemConflictError("Department cannot be its own parent")
        if parent_id is not None and await department_repository.get_department(session, parent_id) is None:
            raise SystemNotFoundError("Parent department not found")

    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.department",
        action="update",
        target_type="system_department",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Updated system department '{entity.code}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    return await get_system_department_read(session, department_id)


async def get_system_department_read(session: AsyncSession, department_id: UUID) -> SystemDepartmentRead:
    departments = await department_repository.list_departments(session)
    for item in _build_department_reads(departments):
        if item.id == department_id:
            return item
    raise SystemNotFoundError("Department not found")


async def delete_system_department(
    session: AsyncSession,
    department_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await department_repository.get_department(session, department_id)
    if entity is None:
        raise SystemNotFoundError("Department not found")
    child_count = await department_repository.count_child_departments(session, department_id)
    if child_count > 0:
        raise SystemConflictError("Department with child nodes cannot be deleted")

    department_code = entity.code
    await department_repository.delete_department(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.department",
        action="delete",
        target_type="system_department",
        target_id=str(department_id),
        target_name=department_code,
        message=f"Deleted system department '{department_code}'.",
        detail={},
    )
    await session.commit()
