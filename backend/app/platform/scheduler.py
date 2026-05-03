"""Persistent scheduler built on APScheduler.

Integrates with the existing ``TaskQueue`` so that scheduled jobs dispatch
through the same worker pool and record the same execution state.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any, Callable

from apscheduler.schedulers.base import (
    SchedulerAlreadyRunningError,
    SchedulerNotRunningError,
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import AsyncSessionLocal
from app.models.system.scheduled_job import PlatformScheduledJob
from app.platform.tasks import TaskQueue, task_queue

logger = logging.getLogger(__name__)

TriggerFactory = Callable[[dict[str, Any]], CronTrigger | IntervalTrigger]


def _build_trigger(
    trigger_type: str, config: dict[str, Any]
) -> CronTrigger | IntervalTrigger:
    if trigger_type == "cron":
        return CronTrigger(**config)
    if trigger_type == "interval":
        return IntervalTrigger(**config)
    raise ValueError(f"Unsupported trigger_type: {trigger_type}")


@dataclass
class SchedulerEngine:
    """Wraps APScheduler with database-backed job definitions."""

    task_queue: TaskQueue
    _scheduler: AsyncIOScheduler = field(default_factory=AsyncIOScheduler)
    _job_id_prefix: str = "platform_scheduled_job_"

    def start(self) -> None:
        if self._scheduler.running:
            logger.debug("SchedulerEngine start skipped because it is already running")
            return
        try:
            self._scheduler.start()
            logger.info("SchedulerEngine started")
        except SchedulerAlreadyRunningError:
            logger.debug("SchedulerEngine start skipped because it is already running")

    def shutdown(self, wait: bool = True) -> None:
        if not self._scheduler.running:
            logger.debug("SchedulerEngine shutdown skipped because it is not running")
            return
        try:
            self._scheduler.shutdown(wait=wait)
            logger.info("SchedulerEngine shut down")
        except SchedulerNotRunningError:
            logger.debug("SchedulerEngine shutdown skipped because it is not running")

    async def sync_from_db(self) -> int:
        """Load all enabled jobs from DB and schedule them."""
        async with AsyncSessionLocal() as session:
            result = await session.execute(
                select(PlatformScheduledJob).where(
                    PlatformScheduledJob.enabled.is_(True)
                )
            )
            jobs = result.scalars().all()

        for job in jobs:
            self._schedule_job(job)

        return len(jobs)

    def _schedule_job(self, job: PlatformScheduledJob) -> None:
        job_id = f"{self._job_id_prefix}{job.id}"
        if self._scheduler.get_job(job_id):
            self._scheduler.remove_job(job_id)

        try:
            trigger = _build_trigger(job.trigger_type, job.trigger_config)
        except Exception as exc:
            logger.warning("Failed to build trigger for job %s: %s", job.id, exc)
            return

        self._scheduler.add_job(
            func=self._run_job,
            trigger=trigger,
            id=job_id,
            replace_existing=True,
            args=(str(job.id), job.task_name, job.args, job.kwargs),
            next_run_time=None if job.next_run_at is None else job.next_run_at,
        )
        logger.debug("Scheduled job %s (%s)", job.id, job.name)

    def _run_job(
        self,
        job_id: str,
        task_name: str,
        args: list[Any],
        kwargs: dict[str, Any],
    ) -> None:
        """Dispatch the scheduled task through the task queue asynchronously."""
        asyncio.create_task(self._execute_job(job_id, task_name, args, kwargs))

    async def _execute_job(
        self,
        job_id: str,
        task_name: str,
        args: list[Any],
        kwargs: dict[str, Any],
    ) -> None:
        task_id = await self.task_queue.delay(task_name, *args, **kwargs)

        async with AsyncSessionLocal() as session:
            job = await session.get(PlatformScheduledJob, job_id)
            if job is None:
                return
            from datetime import datetime, timezone

            job.last_run_at = datetime.now(timezone.utc)
            job.run_count += 1
            if job.max_runs and job.run_count >= job.max_runs:
                job.enabled = False
                self._scheduler.remove_job(f"{self._job_id_prefix}{job_id}")
            await session.commit()

        # Poll task status briefly
        for _ in range(30):
            await asyncio.sleep(1)
            status = await self.task_queue.get_status(task_id)
            if status in ("success", "failed"):
                break

        async with AsyncSessionLocal() as session:
            job = await session.get(PlatformScheduledJob, job_id)
            if job is None:
                return
            final_status = await self.task_queue.get_status(task_id)
            if final_status is not None:
                job.last_status = final_status.value
            record = await self.task_queue.get_record(task_id)
            if record and record.error:
                job.last_error = record.error
            await session.commit()

    async def add_job(
        self,
        session: AsyncSession,
        name: str,
        task_name: str,
        trigger_type: str,
        trigger_config: dict[str, Any],
        args: list[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
        description: str | None = None,
        enabled: bool = True,
        max_runs: int | None = None,
    ) -> PlatformScheduledJob:
        job = PlatformScheduledJob(
            name=name,
            task_name=task_name,
            trigger_type=trigger_type,
            trigger_config=trigger_config,
            args=args or [],
            kwargs=kwargs or {},
            description=description,
            enabled=enabled,
            max_runs=max_runs,
        )
        session.add(job)
        await session.flush()
        if enabled:
            self._schedule_job(job)
        return job

    async def update_job(
        self,
        session: AsyncSession,
        job: PlatformScheduledJob,
        **changes: Any,
    ) -> PlatformScheduledJob:
        for key, value in changes.items():
            if hasattr(job, key):
                setattr(job, key, value)
        await session.flush()
        if job.enabled:
            self._schedule_job(job)
        else:
            job_id = f"{self._job_id_prefix}{job.id}"
            if self._scheduler.get_job(job_id):
                self._scheduler.remove_job(job_id)
        return job

    async def delete_job(
        self, session: AsyncSession, job: PlatformScheduledJob
    ) -> None:
        job_id = f"{self._job_id_prefix}{job.id}"
        if self._scheduler.get_job(job_id):
            self._scheduler.remove_job(job_id)
        await session.delete(job)

    async def run_job_now(self, job: PlatformScheduledJob) -> str:
        """Trigger a job immediately (one-shot) via the task queue."""
        return await self.task_queue.delay(
            job.task_name,
            *job.args,
            **job.kwargs,
        )


# Global singleton — mounted during application startup
scheduler_engine = SchedulerEngine(task_queue=task_queue)
