from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.department import (
    SystemDepartmentCreate,
    SystemDepartmentRead,
    SystemDepartmentTreeRead,
    SystemDepartmentUpdate,
)
from app.services.system.departments import (
    create_system_department,
    delete_system_department,
    list_system_department_tree,
    list_system_departments,
    update_system_department,
)

router = APIRouter(prefix="/system/departments", tags=["system-departments"])


@router.get("", response_model=list[SystemDepartmentRead])
async def list_system_departments_endpoint(
    enabled: bool | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:department:view")),
) -> list[SystemDepartmentRead]:
    return await list_system_departments(session, enabled=enabled, keyword=keyword)


@router.get("/tree", response_model=list[SystemDepartmentTreeRead])
async def list_system_department_tree_endpoint(
    enabled: bool | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:department:view")),
) -> list[SystemDepartmentTreeRead]:
    return await list_system_department_tree(session, enabled=enabled, keyword=keyword)


@router.post(
    "", response_model=SystemDepartmentRead, status_code=status.HTTP_201_CREATED
)
async def create_system_department_endpoint(
    payload: SystemDepartmentCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:department:create")),
) -> SystemDepartmentRead:
    return await create_system_department(session, payload, actor=current_user)


@router.put("/{department_id}", response_model=SystemDepartmentRead)
async def update_system_department_endpoint(
    department_id: UUID,
    payload: SystemDepartmentUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:department:update")),
) -> SystemDepartmentRead:
    return await update_system_department(
        session, department_id, payload, actor=current_user
    )


@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_department_endpoint(
    department_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:department:delete")),
) -> None:
    await delete_system_department(session, department_id, actor=current_user)
