from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.monitor.telemetry import TelemetryHistoryRead, TelemetryRealtimeRead
from app.services.monitor.telemetry import get_realtime_snapshot, get_telemetry_history

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.get("/realtime", response_model=TelemetryRealtimeRead)
async def get_realtime_snapshot_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:realtime:view")),
) -> TelemetryRealtimeRead:
    return await get_realtime_snapshot(session)


@router.get("/history", response_model=TelemetryHistoryRead)
async def get_telemetry_history_endpoint(
    device_id: UUID,
    start_at: datetime | None = Query(default=None),
    end_at: datetime | None = Query(default=None),
    field_id: UUID | None = Query(default=None),
    sample_interval_seconds: int = Query(default=300, ge=60, le=3600),
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:history:view")),
) -> TelemetryHistoryRead:
    resolved_end = (
        end_at.astimezone(timezone.utc) if end_at else datetime.now(timezone.utc)
    )
    resolved_start = (
        start_at.astimezone(timezone.utc)
        if start_at
        else resolved_end - timedelta(hours=8)
    )

    return await get_telemetry_history(
        session,
        device_id=device_id,
        start_at=resolved_start,
        end_at=resolved_end,
        field_id=field_id,
        sample_interval_seconds=sample_interval_seconds,
    )
