from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.dictionary import (
    SystemDictDataCreate,
    SystemDictDataRead,
    SystemDictDataUpdate,
    SystemDictTypeCreate,
    SystemDictTypeRead,
    SystemDictTypeUpdate,
)
from app.services.system.dictionary import (
    create_system_dict_data,
    create_system_dict_type,
    delete_system_dict_data,
    delete_system_dict_type,
    list_system_dict_data,
    list_system_dict_types,
    update_system_dict_data,
    update_system_dict_type,
)

router = APIRouter(prefix="/system/dicts", tags=["system-dictionaries"])


@router.get("/types", response_model=list[SystemDictTypeRead])
async def list_system_dict_types_endpoint(
    enabled: bool | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:view")),
) -> list[SystemDictTypeRead]:
    return await list_system_dict_types(session, enabled=enabled, keyword=keyword)


@router.post(
    "/types", response_model=SystemDictTypeRead, status_code=status.HTTP_201_CREATED
)
async def create_system_dict_type_endpoint(
    payload: SystemDictTypeCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:type:create")),
) -> SystemDictTypeRead:
    return await create_system_dict_type(session, payload, actor=current_user)


@router.put("/types/{type_id}", response_model=SystemDictTypeRead)
async def update_system_dict_type_endpoint(
    type_id: UUID,
    payload: SystemDictTypeUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:type:update")),
) -> SystemDictTypeRead:
    return await update_system_dict_type(session, type_id, payload, actor=current_user)


@router.delete("/types/{type_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_dict_type_endpoint(
    type_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:type:delete")),
) -> None:
    await delete_system_dict_type(session, type_id, actor=current_user)


@router.get("/data", response_model=list[SystemDictDataRead])
async def list_system_dict_data_endpoint(
    dict_type_id: UUID | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:view")),
) -> list[SystemDictDataRead]:
    return await list_system_dict_data(
        session, dict_type_id=dict_type_id, enabled=enabled, keyword=keyword
    )


@router.post(
    "/data", response_model=SystemDictDataRead, status_code=status.HTTP_201_CREATED
)
async def create_system_dict_data_endpoint(
    payload: SystemDictDataCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:data:create")),
) -> SystemDictDataRead:
    return await create_system_dict_data(session, payload, actor=current_user)


@router.put("/data/{data_id}", response_model=SystemDictDataRead)
async def update_system_dict_data_endpoint(
    data_id: UUID,
    payload: SystemDictDataUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:data:update")),
) -> SystemDictDataRead:
    return await update_system_dict_data(session, data_id, payload, actor=current_user)


@router.delete("/data/{data_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_system_dict_data_endpoint(
    data_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:dictionary:data:delete")),
) -> None:
    await delete_system_dict_data(session, data_id, actor=current_user)
