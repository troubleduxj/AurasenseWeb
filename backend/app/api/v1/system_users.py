from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.management import (
    SystemUserCreate,
    SystemUserRead,
    SystemUserUpdate,
)
from app.services.system.management import (
    create_system_user,
    delete_system_user,
    list_system_users,
    update_system_user,
)

router = APIRouter(prefix="/system/users", tags=["system-users"])


@router.get("", response_model=list[SystemUserRead])
async def list_system_users_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:user:view")),
) -> list[SystemUserRead]:
    return await list_system_users(session)


@router.post("", response_model=SystemUserRead, status_code=status.HTTP_201_CREATED)
async def create_system_user_endpoint(
    payload: SystemUserCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:user:create")),
) -> SystemUserRead:
    return await create_system_user(session, payload, actor=current_user)


@router.put("/{user_id}", response_model=SystemUserRead)
async def update_system_user_endpoint(
    user_id: UUID,
    payload: SystemUserUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:user:update")),
) -> SystemUserRead:
    return await update_system_user(session, user_id, payload, actor=current_user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_user_endpoint(
    user_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:user:delete")),
) -> None:
    await delete_system_user(session, user_id, actor=current_user)
