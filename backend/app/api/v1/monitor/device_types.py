from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import NotFoundError
from app.core.security import require_permission
from app.schemas.monitor.device_type import (
    DeviceTypeCreate,
    DeviceTypeRead,
    DeviceTypeUpdate,
)
from app.services.monitor.catalog import get_device_type, list_device_types
from app.services.monitor.management import (
    create_device_type,
    rollback_on_integrity_error,
    update_device_type,
)

router = APIRouter(prefix="/device-types", tags=["device-types"])


@router.get("", response_model=list[DeviceTypeRead])
async def list_device_types_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:type:view")),
) -> list[DeviceTypeRead]:
    return await list_device_types(session)


@router.get("/{device_type_id}", response_model=DeviceTypeRead)
async def get_device_type_endpoint(
    device_type_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:type:view")),
) -> DeviceTypeRead:
    device_type = await get_device_type(session, device_type_id)
    if device_type is None:
        raise NotFoundError("Device type not found")
    return device_type


@router.post("", response_model=DeviceTypeRead, status_code=status.HTTP_201_CREATED)
async def create_device_type_endpoint(
    payload: DeviceTypeCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:type:create")),
) -> DeviceTypeRead:
    try:
        return await create_device_type(session, payload)
    except IntegrityError as error:
        await rollback_on_integrity_error(session, error)
        raise


@router.put("/{device_type_id}", response_model=DeviceTypeRead)
async def update_device_type_endpoint(
    device_type_id: UUID,
    payload: DeviceTypeUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:type:update")),
) -> DeviceTypeRead:
    return await update_device_type(session, device_type_id, payload)
