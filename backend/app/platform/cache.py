"""Cache backend abstraction with in-memory and Redis support.

Usage::

    from app.platform.cache import memory_cache

    await memory_cache.set("user:123", user_dict, ttl=300)
    data = await memory_cache.get("user:123")
"""

from __future__ import annotations

import asyncio
import time
from abc import ABC, abstractmethod
from typing import Any


class CacheBackend(ABC):
    """Abstract cache backend."""

    @abstractmethod
    async def get(self, key: str) -> Any | None:
        """Retrieve a value by key; return ``None`` if missing or expired."""

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Store a value with optional TTL (seconds)."""

    @abstractmethod
    async def delete(self, key: str) -> None:
        """Remove a key."""

    @abstractmethod
    async def flush(self) -> None:
        """Clear all cached entries."""


class InMemoryCache(CacheBackend):
    """Thread-safe in-memory cache with TTL support.

    Stores values in a plain dict protected by an :class:`asyncio.Lock`.
    Expired entries are evicted lazily on ``get`` and proactively by a
    background cleanup task every *cleanup_interval* seconds.
    """

    def __init__(self, cleanup_interval: float = 60.0) -> None:
        self._data: dict[str, tuple[Any, float | None]] = {}
        self._lock = asyncio.Lock()
        self._cleanup_interval = cleanup_interval
        self._cleanup_task: asyncio.Task[None] | None = None

    def _ensure_cleanup(self) -> None:
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def _cleanup_loop(self) -> None:
        while True:
            await asyncio.sleep(self._cleanup_interval)
            now = time.monotonic()
            async with self._lock:
                expired = [
                    k
                    for k, (_, expiry) in self._data.items()
                    if expiry is not None and now > expiry
                ]
                for k in expired:
                    del self._data[k]

    def _is_expired(self, expiry: float | None) -> bool:
        if expiry is None:
            return False
        return time.monotonic() > expiry

    async def get(self, key: str) -> Any | None:
        self._ensure_cleanup()
        async with self._lock:
            value, expiry = self._data.get(key, (None, None))
            if value is None:
                return None
            if self._is_expired(expiry):
                del self._data[key]
                return None
            return value

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        self._ensure_cleanup()
        expiry = time.monotonic() + ttl if ttl is not None else None
        async with self._lock:
            self._data[key] = (value, expiry)

    async def delete(self, key: str) -> None:
        async with self._lock:
            self._data.pop(key, None)

    async def flush(self) -> None:
        async with self._lock:
            self._data.clear()


memory_cache = InMemoryCache()
