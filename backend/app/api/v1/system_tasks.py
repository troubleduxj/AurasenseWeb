"""Task queue management endpoints."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.models.system.user import SystemUser
from app.platform.tasks import TaskStatus, task_queue

router = APIRouter(prefix="/system/tasks", tags=["tasks"])


def _record_to_dict(record: Any) -> dict[str, Any]:
    progress = 100 if record.status == TaskStatus.SUCCESS else 0
    return {
        "id": record.id,
        "name": record.name,
        "status": record.status.value,
        "progress": progress,
        "result": record.result,
        "error": record.error,
        "created_at": record.created_at,
        "updated_at": record.created_at,
    }


@router.get("", response_model=list[dict[str, Any]])
async def list_tasks(
    status: str | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> list[dict[str, Any]]:
    task_status = TaskStatus(status) if status else None
    records = await task_queue.list_tasks(status=task_status, limit=500)
    items = [_record_to_dict(r) for r in records]
    if keyword:
        kw = keyword.lower()
        items = [i for i in items if kw in i["name"].lower() or kw in i["id"].lower()]
    return items


@router.post("/{task_id}/cancel", response_model=dict[str, Any])
async def cancel_task(
    task_id: str,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    ok = await task_queue.cancel(task_id)
    if not ok:
        raise ValueError("Task not found or already completed")
    record = await task_queue.get_record(task_id)
    return _record_to_dict(record)
