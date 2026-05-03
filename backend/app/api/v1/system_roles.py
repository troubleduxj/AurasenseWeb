from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.management import (
    SystemRoleCreate,
    SystemRoleRead,
    SystemRoleUpdate,
)
from app.services.system.management import (
    create_system_role,
    delete_system_role,
    list_system_roles,
    update_system_role,
)

router = APIRouter(prefix="/system/roles", tags=["system-roles"])


@router.get("", response_model=list[SystemRoleRead])
async def list_system_roles_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:role:view")),
) -> list[SystemRoleRead]:
    return await list_system_roles(session)


@router.post("", response_model=SystemRoleRead, status_code=status.HTTP_201_CREATED)
async def create_system_role_endpoint(
    payload: SystemRoleCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:role:create")),
) -> SystemRoleRead:
    return await create_system_role(session, payload, actor=current_user)


@router.put("/{role_id}", response_model=SystemRoleRead)
async def update_system_role_endpoint(
    role_id: UUID,
    payload: SystemRoleUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:role:update")),
) -> SystemRoleRead:
    return await update_system_role(session, role_id, payload, actor=current_user)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_role_endpoint(
    role_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:role:delete")),
) -> None:
    await delete_system_role(session, role_id, actor=current_user)
