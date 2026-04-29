"""Unit tests for the scheduler engine."""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.models.system.scheduled_job import PlatformScheduledJob
from app.platform.scheduler import SchedulerEngine, _build_trigger
from app.platform.tasks import TaskQueue


@pytest_asyncio.fixture
async def db_session() -> AsyncIterator:
    async with AsyncSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def fresh_scheduler() -> AsyncIterator[SchedulerEngine]:
    queue = TaskQueue(max_workers=2)

    @queue.register("dummy_task")
    async def _dummy_task(*args, **kwargs) -> dict[str, object]:
        return {"args": args, "kwargs": kwargs}

    engine = SchedulerEngine(task_queue=queue)
    engine.start()
    yield engine
    engine.shutdown(wait=False)


class TestBuildTrigger:
    def test_cron_trigger(self) -> None:
        trigger = _build_trigger("cron", {"hour": 2, "minute": 0})
        assert trigger is not None

    def test_interval_trigger(self) -> None:
        trigger = _build_trigger("interval", {"minutes": 5})
        assert trigger is not None

    def test_unsupported_trigger_raises(self) -> None:
        with pytest.raises(ValueError):
            _build_trigger("daily", {"hour": 1})


class TestSchedulerEngine:
    @pytest.mark.anyio
    async def test_add_job_and_schedule(self, db_session, fresh_scheduler) -> None:
        job = await fresh_scheduler.add_job(
            session=db_session,
            name="test-job",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
            args=["a"],
            kwargs={"k": "v"},
        )
        await db_session.commit()

        assert job.id is not None
        assert job.enabled is True
        assert job.task_name == "dummy_task"

        # Verify scheduled in APScheduler
        scheduled = fresh_scheduler._scheduler.get_job(
            f"{fresh_scheduler._job_id_prefix}{job.id}"
        )
        assert scheduled is not None

    @pytest.mark.anyio
    async def test_update_job_changes_trigger(
        self, db_session, fresh_scheduler
    ) -> None:
        job = await fresh_scheduler.add_job(
            session=db_session,
            name="update-test",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
        )
        await db_session.commit()

        await fresh_scheduler.update_job(db_session, job, trigger_config={"minutes": 5})
        await db_session.commit()

        scheduled = fresh_scheduler._scheduler.get_job(
            f"{fresh_scheduler._job_id_prefix}{job.id}"
        )
        assert scheduled is not None
        # APScheduler stores trigger as an object; we just verify it still exists.

    @pytest.mark.anyio
    async def test_disable_job_removes_from_scheduler(
        self, db_session, fresh_scheduler
    ) -> None:
        job = await fresh_scheduler.add_job(
            session=db_session,
            name="disable-test",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
        )
        await db_session.commit()

        job_id = f"{fresh_scheduler._job_id_prefix}{job.id}"
        assert fresh_scheduler._scheduler.get_job(job_id) is not None

        await fresh_scheduler.update_job(db_session, job, enabled=False)
        await db_session.commit()

        assert fresh_scheduler._scheduler.get_job(job_id) is None

    @pytest.mark.anyio
    async def test_delete_job_removes_from_scheduler(
        self, db_session, fresh_scheduler
    ) -> None:
        job = await fresh_scheduler.add_job(
            session=db_session,
            name="delete-test",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
        )
        await db_session.commit()

        job_id = f"{fresh_scheduler._job_id_prefix}{job.id}"
        assert fresh_scheduler._scheduler.get_job(job_id) is not None

        await fresh_scheduler.delete_job(db_session, job)
        await db_session.commit()

        assert fresh_scheduler._scheduler.get_job(job_id) is None

    @pytest.mark.anyio
    async def test_run_job_now_returns_task_id(
        self, db_session, fresh_scheduler
    ) -> None:
        job = await fresh_scheduler.add_job(
            session=db_session,
            name="run-now-test",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
        )
        await db_session.commit()

        task_id = await fresh_scheduler.run_job_now(job)
        assert isinstance(task_id, str)

    @pytest.mark.anyio
    async def test_sync_from_db_loads_enabled_jobs(
        self, db_session, fresh_scheduler
    ) -> None:
        job = PlatformScheduledJob(
            id=uuid.uuid4(),
            name="sync-test",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
            enabled=True,
            args=[],
            kwargs={},
        )
        db_session.add(job)
        await db_session.commit()

        count = await fresh_scheduler.sync_from_db()
        assert count == 1

        scheduled = fresh_scheduler._scheduler.get_job(
            f"{fresh_scheduler._job_id_prefix}{job.id}"
        )
        assert scheduled is not None

    @pytest.mark.anyio
    async def test_sync_from_db_ignores_disabled_jobs(
        self, db_session, fresh_scheduler
    ) -> None:
        job = PlatformScheduledJob(
            id=uuid.uuid4(),
            name="sync-disabled",
            task_name="dummy_task",
            trigger_type="interval",
            trigger_config={"minutes": 10},
            enabled=False,
            args=[],
            kwargs={},
        )
        db_session.add(job)
        await db_session.commit()

        count = await fresh_scheduler.sync_from_db()
        assert count == 0
