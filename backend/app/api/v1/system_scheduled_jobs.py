"""Scheduled job management endpoints."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_current_user
from app.core.db import get_db_session
from app.models.system.scheduled_job import PlatformScheduledJob
from app.models.system.user import SystemUser
from app.platform.scheduler import scheduler_engine

router = APIRouter(prefix="/system/scheduled-jobs", tags=["scheduled-jobs"])


@router.get("", response_model=list[dict[str, Any]])
async def list_scheduled_jobs(
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> list[dict[str, Any]]:
    result = await session.execute(
        select(PlatformScheduledJob).order_by(PlatformScheduledJob.created_at.desc())
    )
    jobs = result.scalars().all()
    return [
        {
            "id": str(job.id),
            "name": job.name,
            "description": job.description,
            "task_name": job.task_name,
            "trigger_type": job.trigger_type,
            "trigger_config": job.trigger_config,
            "args": job.args,
            "kwargs": job.kwargs,
            "enabled": job.enabled,
            "last_run_at": job.last_run_at.isoformat() if job.last_run_at else None,
            "last_status": job.last_status,
            "last_error": job.last_error,
            "next_run_at": job.next_run_at.isoformat() if job.next_run_at else None,
            "run_count": job.run_count,
            "max_runs": job.max_runs,
            "created_at": job.created_at.isoformat(),
            "updated_at": job.updated_at.isoformat(),
        }
        for job in jobs
    ]


@router.post("", response_model=dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_scheduled_job(
    payload: dict[str, Any],
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    job = await scheduler_engine.add_job(
        session=session,
        name=payload["name"],
        task_name=payload["task_name"],
        trigger_type=payload.get("trigger_type", "cron"),
        trigger_config=payload["trigger_config"],
        args=payload.get("args", []),
        kwargs=payload.get("kwargs", {}),
        description=payload.get("description"),
        enabled=payload.get("enabled", True),
        max_runs=payload.get("max_runs"),
    )
    await session.commit()
    return {"id": str(job.id), "message": "Scheduled job created"}


@router.put("/{job_id}", response_model=dict[str, Any])
async def update_scheduled_job(
    job_id: UUID,
    payload: dict[str, Any],
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    job = await session.get(PlatformScheduledJob, job_id)
    if job is None:
        raise ValueError("Job not found")

    await scheduler_engine.update_job(session, job, **payload)
    await session.commit()
    return {"id": str(job.id), "message": "Scheduled job updated"}


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scheduled_job(
    job_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> None:
    job = await session.get(PlatformScheduledJob, job_id)
    if job is None:
        return
    await scheduler_engine.delete_job(session, job)
    await session.commit()


@router.post("/{job_id}/run-now", response_model=dict[str, Any])
async def run_scheduled_job_now(
    job_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    job = await session.get(PlatformScheduledJob, job_id)
    if job is None:
        raise ValueError("Job not found")
    task_id = await scheduler_engine.run_job_now(job)
    return {"task_id": task_id, "message": "Job triggered"}
