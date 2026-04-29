"""Tests for the cache backend abstraction."""

from __future__ import annotations

import asyncio

import pytest

from app.platform.cache import InMemoryCache


class TestInMemoryCache:
    @pytest.mark.anyio
    async def test_set_and_get(self) -> None:
        cache = InMemoryCache()
        await cache.set("key1", "value1")
        assert await cache.get("key1") == "value1"

    @pytest.mark.anyio
    async def test_get_missing_returns_none(self) -> None:
        cache = InMemoryCache()
        assert await cache.get("missing") is None

    @pytest.mark.anyio
    async def test_delete(self) -> None:
        cache = InMemoryCache()
        await cache.set("key", "val")
        await cache.delete("key")
        assert await cache.get("key") is None

    @pytest.mark.anyio
    async def test_flush(self) -> None:
        cache = InMemoryCache()
        await cache.set("a", 1)
        await cache.set("b", 2)
        await cache.flush()
        assert await cache.get("a") is None
        assert await cache.get("b") is None

    @pytest.mark.anyio
    async def test_ttl_expires(self) -> None:
        cache = InMemoryCache()
        await cache.set("temp", "data", ttl=1)
        assert await cache.get("temp") == "data"
        await asyncio.sleep(1.2)
        assert await cache.get("temp") is None
