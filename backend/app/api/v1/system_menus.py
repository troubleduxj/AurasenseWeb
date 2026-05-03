from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.management import (
    SystemMenuCreate,
    SystemMenuRead,
    SystemMenuUpdate,
)
from app.services.system.management import (
    create_system_menu,
    delete_system_menu,
    list_system_menus,
    update_system_menu,
)

router = APIRouter(prefix="/system/menus", tags=["system-menus"])


@router.get("", response_model=list[SystemMenuRead])
async def list_system_menus_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:menu:view")),
) -> list[SystemMenuRead]:
    return await list_system_menus(session)


@router.post("", response_model=SystemMenuRead, status_code=status.HTTP_201_CREATED)
async def create_system_menu_endpoint(
    payload: SystemMenuCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:menu:create")),
) -> SystemMenuRead:
    return await create_system_menu(session, payload, actor=current_user)


@router.put("/{menu_id}", response_model=SystemMenuRead)
async def update_system_menu_endpoint(
    menu_id: UUID,
    payload: SystemMenuUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:menu:update")),
) -> SystemMenuRead:
    return await update_system_menu(session, menu_id, payload, actor=current_user)


@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_menu_endpoint(
    menu_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:menu:delete")),
) -> None:
    await delete_system_menu(session, menu_id, actor=current_user)
