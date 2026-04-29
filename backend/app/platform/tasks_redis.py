"""Redis-backed distributed task queue.

Uses Redis LIST (LPUSH / BRPOP) for the queue and Redis HASH for task
metadata.  A background worker loop consumes the queue and executes
registered handlers.
"""

from __future__ import annotations

import asyncio
import json
import time
import uuid
from typing import Any, Callable

from app.platform.tasks import TaskQueueBackend, TaskFunc, TaskRecord, TaskStatus

from app.platform.tasks import TaskQueueBackend, TaskFunc, TaskRecord, TaskStatus

logger = __import__("logging").getLogger(__name__)


class RedisTaskQueue(TaskQueueBackend):
    """Distributed task queue backed by Redis.

    Tasks are pushed to a Redis LIST and consumed by a background worker
    that uses BRPOP for blocking reads.  Metadata (status, result, error)
    is stored in a Redis HASH keyed by task id.
    """

    def __init__(
        self,
        redis_url: str = "redis://127.0.0.1:6379/0",
        max_workers: int = 10,
        queue_key: str = "platform:task_queue",
        task_hash_key: str = "platform:task_records",
    ) -> None:
        from redis.asyncio import Redis

        self._redis: Redis = Redis.from_url(redis_url, decode_responses=True)
        self._registry: dict[str, TaskFunc] = {}
        self._semaphore = asyncio.Semaphore(max_workers)
        self._max_workers = max_workers
        self._queue_key = queue_key
        self._task_hash_key = task_hash_key
        self._running = False
        self._worker_task: asyncio.Task[Any] | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self) -> None:
        """Start the background worker loop."""
        if not self._running:
            self._running = True
            self._worker_task = asyncio.create_task(self._worker_loop())
            logger.info("RedisTaskQueue worker started")

    async def stop(self) -> None:
        """Stop the background worker loop."""
        self._running = False
        if self._worker_task:
            self._worker_task.cancel()
            try:
                await self._worker_task
            except asyncio.CancelledError:
                pass
            self._worker_task = None
        logger.info("RedisTaskQueue worker stopped")

    async def _worker_loop(self) -> None:
        while self._running:
            try:
                result = await self._redis.brpop(self._queue_key, timeout=1)
                if result:
                    _, payload = result
                    data = json.loads(payload)
                    await self._process_task(data)
            except Exception as exc:  # noqa: BLE001
                logger.warning("RedisTaskQueue worker error: %s", exc)
                await asyncio.sleep(0.5)

    async def _process_task(self, data: dict[str, Any]) -> None:
        task_id = data["id"]
        name = data["name"]
        args = data.get("args", [])
        kwargs = data.get("kwargs", {})
        created_at = data.get("created_at", time.time())

        await self._update_record(
            task_id, name, TaskStatus.RUNNING, created_at, args, kwargs
        )

        func = self._registry.get(name)
        if func is None:
            await self._update_record(
                task_id,
                name,
                TaskStatus.FAILED,
                created_at,
                args,
                kwargs,
                error=f"Task '{name}' is not registered",
            )
            return

        async with self._semaphore:
            try:
                result = await func(*args, **kwargs)
                await self._update_record(
                    task_id,
                    name,
                    TaskStatus.SUCCESS,
                    created_at,
                    args,
                    kwargs,
                    result=result,
                )
            except Exception as exc:  # noqa: BLE001
                await self._update_record(
                    task_id,
                    name,
                    TaskStatus.FAILED,
                    created_at,
                    args,
                    kwargs,
                    error=f"{type(exc).__name__}: {exc}",
                )

    async def _update_record(
        self,
        task_id: str,
        name: str,
        status: TaskStatus,
        created_at: float,
        args: list[Any],
        kwargs: dict[str, Any],
        result: Any = None,
        error: str | None = None,
    ) -> None:
        record = {
            "id": task_id,
            "name": name,
            "status": status.value,
            "created_at": created_at,
            "args": args,
            "kwargs": kwargs,
            "result": result,
            "error": error,
        }
        await self._redis.hset(self._task_hash_key, task_id, json.dumps(record))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(
        self, name: str, func: TaskFunc | None = None
    ) -> TaskFunc | Callable[[TaskFunc], TaskFunc]:
        if func is not None:
            self._registry[name] = func
            return func

        def decorator(fn: TaskFunc) -> TaskFunc:
            self._registry[name] = fn
            return fn

        return decorator

    async def delay(self, name: str, *args: Any, **kwargs: Any) -> str:
        if name not in self._registry:
            raise KeyError(f"Task '{name}' is not registered")

        task_id = uuid.uuid4().hex
        created_at = time.time()
        data = {
            "id": task_id,
            "name": name,
            "args": args,
            "kwargs": kwargs,
            "created_at": created_at,
        }

        await self._redis.hset(
            self._task_hash_key,
            task_id,
            json.dumps(
                {
                    **data,
                    "status": TaskStatus.PENDING.value,
                    "result": None,
                    "error": None,
                }
            ),
        )
        await self._redis.lpush(self._queue_key, json.dumps(data))
        return task_id

    async def get_status(self, task_id: str) -> TaskStatus | None:
        raw = await self._redis.hget(self._task_hash_key, task_id)
        if raw is None:
            return None
        data = json.loads(raw)
        return TaskStatus(data["status"])

    async def get_record(self, task_id: str) -> TaskRecord | None:
        raw = await self._redis.hget(self._task_hash_key, task_id)
        if raw is None:
            return None
        data = json.loads(raw)
        return TaskRecord(
            id=data["id"],
            name=data["name"],
            status=TaskStatus(data["status"]),
            created_at=data["created_at"],
            args=tuple(data.get("args", [])),
            kwargs=data.get("kwargs", {}),
            result=data.get("result"),
            error=data.get("error"),
        )

    async def list_tasks(
        self,
        status: TaskStatus | None = None,
        limit: int = 100,
    ) -> list[TaskRecord]:
        records: list[TaskRecord] = []
        async for key, raw in self._redis.hscan_iter(self._task_hash_key):
            data = json.loads(raw)
            rec = TaskRecord(
                id=data["id"],
                name=data["name"],
                status=TaskStatus(data["status"]),
                created_at=data["created_at"],
                args=tuple(data.get("args", [])),
                kwargs=data.get("kwargs", {}),
                result=data.get("result"),
                error=data.get("error"),
            )
            if status is None or rec.status == status:
                records.append(rec)
        records.sort(key=lambda r: r.created_at, reverse=True)
        return records[:limit]

    async def cancel(self, task_id: str) -> bool:
        raw = await self._redis.hget(self._task_hash_key, task_id)
        if raw is None:
            return False
        data = json.loads(raw)
        if data["status"] in (TaskStatus.PENDING.value, TaskStatus.RUNNING.value):
            data["status"] = TaskStatus.FAILED.value
            data["error"] = "Cancelled by user"
            await self._redis.hset(self._task_hash_key, task_id, json.dumps(data))
            return True
        return False

    async def cleanup(self, max_age_seconds: float = 3600) -> int:
        cutoff = time.time() - max_age_seconds
        removed = 0
        async for key, raw in self._redis.hscan_iter(self._task_hash_key):
            data = json.loads(raw)
            if (
                data["status"]
                in (
                    TaskStatus.SUCCESS.value,
                    TaskStatus.FAILED.value,
                )
                and data["created_at"] < cutoff
            ):
                await self._redis.hdel(self._task_hash_key, data["id"])
                removed += 1
        return removed
