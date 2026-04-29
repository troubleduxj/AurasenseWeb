from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.monitor.alarm_record import AlarmRecordRead, AlarmRecordUpdate
from app.services.monitor.catalog import get_alarm_record, list_alarm_records
from app.services.monitor.management import update_alarm_record

router = APIRouter(prefix="/alarm-records", tags=["alarm-records"])


@router.get("", response_model=list[AlarmRecordRead])
async def list_alarm_records_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:records:view")),
) -> list[AlarmRecordRead]:
    return await list_alarm_records(session)


@router.get("/{record_id}", response_model=AlarmRecordRead)
async def get_alarm_record_endpoint(
    record_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:records:view")),
) -> AlarmRecordRead:
    record = await get_alarm_record(session, record_id)
    if record is None:
        from app.core.exceptions import NotFoundError

        raise NotFoundError("Alarm record not found")
    return record


@router.put("/{record_id}", response_model=AlarmRecordRead)
async def update_alarm_record_endpoint(
    record_id: UUID,
    payload: AlarmRecordUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:records:update")),
) -> AlarmRecordRead:
    return await update_alarm_record(session, record_id, payload)
