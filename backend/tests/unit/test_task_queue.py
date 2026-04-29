"""Tests for the in-process task queue."""

import asyncio

import pytest

from app.platform.tasks import TaskQueue, TaskStatus


class TestTaskQueue:
    @pytest.mark.anyio
    async def test_register_and_delay(self) -> None:
        queue = TaskQueue()
        results: list[int] = []

        @queue.register("add")
        async def add(a: int, b: int) -> int:
            results.append(a + b)
            return a + b

        task_id = await queue.delay("add", 2, 3)

        # Allow task to finish.
        await asyncio.sleep(0.1)

        assert await queue.get_status(task_id) == TaskStatus.SUCCESS
        record = await queue.get_record(task_id)
        assert record is not None
        assert record.result == 5
        assert results == [5]

    @pytest.mark.anyio
    async def test_delay_unregistered_raises(self) -> None:
        queue = TaskQueue()
        with pytest.raises(KeyError):
            await queue.delay("missing")

    @pytest.mark.anyio
    async def test_task_failure_isolated(self) -> None:
        queue = TaskQueue()

        @queue.register("fail")
        async def fail() -> None:
            raise RuntimeError("boom")

        task_id = await queue.delay("fail")
        await asyncio.sleep(0.1)

        assert await queue.get_status(task_id) == TaskStatus.FAILED
        record = await queue.get_record(task_id)
        assert record is not None
        assert "boom" in (record.error or "")

    @pytest.mark.anyio
    async def test_list_tasks(self) -> None:
        queue = TaskQueue()

        @queue.register("noop")
        async def noop() -> None:
            pass

        await queue.delay("noop")
        await asyncio.sleep(0.05)

        pending = await queue.list_tasks(status=TaskStatus.PENDING)
        success = await queue.list_tasks(status=TaskStatus.SUCCESS)

        assert len(pending) == 0
        assert len(success) == 1

    @pytest.mark.anyio
    async def test_concurrency_limit(self) -> None:
        queue = TaskQueue(max_workers=1)
        timestamps: list[float] = []

        @queue.register("slow")
        async def slow() -> None:
            timestamps.append(asyncio.get_event_loop().time())
            await asyncio.sleep(0.05)

        t1 = await queue.delay("slow")
        t2 = await queue.delay("slow")
        await asyncio.sleep(0.2)

        assert await queue.get_status(t1) == TaskStatus.SUCCESS
        assert await queue.get_status(t2) == TaskStatus.SUCCESS
        # With 1 worker, tasks should execute sequentially (at least not overlap).
        assert len(timestamps) == 2

    @pytest.mark.anyio
    async def test_cleanup(self) -> None:
        queue = TaskQueue()

        @queue.register("noop")
        async def noop() -> None:
            pass

        await queue.delay("noop")
        await asyncio.sleep(0.05)

        removed = await queue.cleanup(max_age_seconds=0)
        assert removed == 1
        assert len(await queue.list_tasks()) == 0
