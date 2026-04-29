"""Redis-backed cache implementation.

Requires ``redis`` package (``pip install redis``).
"""

from __future__ import annotations

import json
from typing import Any

from app.platform.cache import CacheBackend


class RedisCache(CacheBackend):
    """Async Redis cache backend using ``redis.asyncio``."""

    def __init__(self, url: str = "redis://127.0.0.1:6379/0") -> None:
        from redis.asyncio import Redis

        self._redis: Redis = Redis.from_url(url, decode_responses=True)

    async def get(self, key: str) -> Any | None:
        raw = await self._redis.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        raw = json.dumps(value, ensure_ascii=False, default=str)
        await self._redis.set(key, raw, ex=ttl)

    async def delete(self, key: str) -> None:
        await self._redis.delete(key)

    async def flush(self) -> None:
        await self._redis.flushdb()
