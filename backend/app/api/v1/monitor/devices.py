from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import NotFoundError
from app.core.security import require_permission
from app.schemas.monitor.device import DeviceCreate, DeviceRead, DeviceUpdate
from app.services.monitor.catalog import get_device, list_devices
from app.services.monitor.management import (
    create_device,
    rollback_on_integrity_error,
    update_device,
)

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=list[DeviceRead])
async def list_devices_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:list:view")),
) -> list[DeviceRead]:
    return await list_devices(session)


@router.get("/{device_id}", response_model=DeviceRead)
async def get_device_endpoint(
    device_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:list:view")),
) -> DeviceRead:
    device = await get_device(session, device_id)
    if device is None:
        raise NotFoundError("Device not found")
    return device


@router.post("", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
async def create_device_endpoint(
    payload: DeviceCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:list:create")),
) -> DeviceRead:
    try:
        return await create_device(session, payload)
    except IntegrityError as error:
        await rollback_on_integrity_error(session, error)
        raise


@router.put("/{device_id}", response_model=DeviceRead)
async def update_device_endpoint(
    device_id: UUID,
    payload: DeviceUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:list:update")),
) -> DeviceRead:
    return await update_device(session, device_id, payload)
