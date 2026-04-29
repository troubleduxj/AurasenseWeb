from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import NotFoundError
from app.core.security import require_permission
from app.schemas.monitor.device_field import (
    DeviceFieldCreate,
    DeviceFieldRead,
    DeviceFieldUpdate,
)
from app.services.monitor.catalog import get_device_field, list_device_fields
from app.services.monitor.management import (
    create_device_field,
    rollback_on_integrity_error,
    update_device_field,
)

router = APIRouter(prefix="/device-fields", tags=["device-fields"])


@router.get("", response_model=list[DeviceFieldRead])
async def list_device_fields_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:field:view")),
) -> list[DeviceFieldRead]:
    return await list_device_fields(session)


@router.get("/{field_id}", response_model=DeviceFieldRead)
async def get_device_field_endpoint(
    field_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:field:view")),
) -> DeviceFieldRead:
    field = await get_device_field(session, field_id)
    if field is None:
        raise NotFoundError("Device field not found")
    return field


@router.post("", response_model=DeviceFieldRead, status_code=status.HTTP_201_CREATED)
async def create_device_field_endpoint(
    payload: DeviceFieldCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:field:create")),
) -> DeviceFieldRead:
    try:
        return await create_device_field(session, payload)
    except IntegrityError as error:
        await rollback_on_integrity_error(session, error)
        raise


@router.put("/{field_id}", response_model=DeviceFieldRead)
async def update_device_field_endpoint(
    field_id: UUID,
    payload: DeviceFieldUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:device:field:update")),
) -> DeviceFieldRead:
    return await update_device_field(session, field_id, payload)
