"""In-process task queue with async execution support.

Provides a lightweight task queue for background job execution.
For distributed workloads, replace with Celery/arq + Redis.

Usage::

    from app.platform.tasks import task_queue

    @task_queue.register("send.email")
    async def send_email(to: str, subject: str) -> None:
        ...

    task_id = await task_queue.delay("send.email", "user@example.com", "Hello")
    status = await task_queue.get_status(task_id)
"""

from __future__ import annotations

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Awaitable, Callable, overload

TaskFunc = Callable[..., Awaitable[Any]]


class TaskStatus(str, Enum):
    """Lifecycle states of a queued task."""

    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


@dataclass
class TaskRecord:
    """Snapshot of a task's execution state."""

    id: str
    name: str
    status: TaskStatus
    created_at: float = field(default_factory=time.time)
    args: tuple[Any, ...] = field(default_factory=tuple)
    kwargs: dict[str, Any] = field(default_factory=dict)
    result: Any = None
    error: str | None = None


class TaskQueueBackend(ABC):
    """Abstract base for pluggable task queue implementations."""

    @overload
    def register(self, name: str) -> Callable[[TaskFunc], TaskFunc]: ...

    @overload
    def register(self, name: str, func: TaskFunc) -> TaskFunc: ...

    @abstractmethod
    def register(
        self, name: str, func: TaskFunc | None = None
    ) -> TaskFunc | Callable[[TaskFunc], TaskFunc]:
        """Register a named task."""

    @abstractmethod
    async def delay(self, name: str, *args: Any, **kwargs: Any) -> str:
        """Enqueue a task and return its id."""

    @abstractmethod
    async def get_status(self, task_id: str) -> TaskStatus | None:
        """Return the current status of a task, or ``None`` if unknown."""

    @abstractmethod
    async def get_record(self, task_id: str) -> TaskRecord | None:
        """Return the full task record, or ``None`` if unknown."""

    @abstractmethod
    async def list_tasks(
        self,
        status: TaskStatus | None = None,
        limit: int = 100,
    ) -> list[TaskRecord]:
        """List tasks, optionally filtered by status."""

    @abstractmethod
    async def cancel(self, task_id: str) -> bool:
        """Cancel a pending or running task."""

    @abstractmethod
    async def cleanup(self, max_age_seconds: float = 3600) -> int:
        """Remove completed tasks older than *max_age_seconds*."""


class TaskQueue(TaskQueueBackend):
    """In-process async task queue with semaphore-based concurrency control.

    Tasks are executed as background ``asyncio.Task`` instances.
    Completion state is kept in-memory only; for persistence integrate
    with Redis / a database table.
    """

    def __init__(self, max_workers: int = 10) -> None:
        self._registry: dict[str, TaskFunc] = {}
        self._tasks: dict[str, TaskRecord] = {}
        self._semaphore = asyncio.Semaphore(max_workers)
        self._max_workers = max_workers

    @overload
    def register(self, name: str) -> Callable[[TaskFunc], TaskFunc]: ...

    @overload
    def register(self, name: str, func: TaskFunc) -> TaskFunc: ...

    def register(
        self, name: str, func: TaskFunc | None = None
    ) -> TaskFunc | Callable[[TaskFunc], TaskFunc]:
        """Register a named task.

        May be used as a decorator::

            @queue.register("tasks.send_email")
            async def send_email(to: str, subject: str) -> None: ...

        Or called directly::

            queue.register("tasks.send_email", send_email)
        """
        if func is not None:
            self._registry[name] = func
            return func

        def decorator(fn: TaskFunc) -> TaskFunc:
            self._registry[name] = fn
            return fn

        return decorator

    async def delay(self, name: str, *args: Any, **kwargs: Any) -> str:
        """Enqueue a task and return its id."""
        if name not in self._registry:
            raise KeyError(f"Task '{name}' is not registered")

        task_id = uuid.uuid4().hex
        record = TaskRecord(
            id=task_id,
            name=name,
            status=TaskStatus.PENDING,
            args=args,
            kwargs=kwargs,
        )
        self._tasks[task_id] = record
        asyncio.create_task(self._execute(task_id, name, args, kwargs))
        return task_id

    async def _execute(
        self,
        task_id: str,
        name: str,
        args: tuple[Any, ...],
        kwargs: dict[str, Any],
    ) -> None:
        record = self._tasks[task_id]
        async with self._semaphore:
            record.status = TaskStatus.RUNNING
            func = self._registry[name]
            try:
                result = await func(*args, **kwargs)
                record.result = result
                record.status = TaskStatus.SUCCESS
            except Exception as exc:
                record.error = f"{type(exc).__name__}: {exc}"
                record.status = TaskStatus.FAILED

    async def get_status(self, task_id: str) -> TaskStatus | None:
        """Return the current status of a task, or ``None`` if unknown."""
        record = self._tasks.get(task_id)
        return record.status if record else None

    async def get_record(self, task_id: str) -> TaskRecord | None:
        """Return the full task record, or ``None`` if unknown."""
        return self._tasks.get(task_id)

    async def list_tasks(
        self,
        status: TaskStatus | None = None,
        limit: int = 100,
    ) -> list[TaskRecord]:
        """List tasks, optionally filtered by status."""
        records = list(self._tasks.values())
        if status:
            records = [r for r in records if r.status == status]
        records.sort(key=lambda r: r.created_at, reverse=True)
        return records[:limit]

    async def cancel(self, task_id: str) -> bool:
        """Cancel a pending or running task.

        Returns ``True`` if the task was found and cancelled.
        """
        record = self._tasks.get(task_id)
        if record is None:
            return False
        if record.status in (TaskStatus.PENDING, TaskStatus.RUNNING):
            record.status = TaskStatus.FAILED
            record.error = "Cancelled by user"
            return True
        return False

    async def cleanup(self, max_age_seconds: float = 3600) -> int:
        """Remove completed tasks older than *max_age_seconds*.

        Returns the number of removed records.
        """
        cutoff = time.time() - max_age_seconds
        to_remove = [
            tid
            for tid, rec in self._tasks.items()
            if rec.status in (TaskStatus.SUCCESS, TaskStatus.FAILED)
            and rec.created_at < cutoff
        ]
        for tid in to_remove:
            del self._tasks[tid]
        return len(to_remove)


task_queue = TaskQueue()
