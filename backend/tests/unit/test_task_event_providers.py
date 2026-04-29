"""Tests for configuration-driven task queue and event bus factories (P2-01)."""

from __future__ import annotations

import pytest

from app.platform.events import EventBus
from app.platform.providers import get_event_bus, get_task_queue
from app.platform.tasks import TaskQueue


class _FakeSettings:
    """Minimal settings stand-in for unit tests."""

    _DEFAULTS: dict[str, object] = {
        "redis_url": "redis://127.0.0.1:6379/0",
    }

    def __init__(self, **kwargs: object) -> None:
        self._values: dict[str, object] = {**self._DEFAULTS, **kwargs}

    def __getattr__(self, name: str) -> object | None:
        return self._values.get(name)


def _patch_settings(monkeypatch: pytest.MonkeyPatch, **kwargs: object) -> None:
    """Temporarily replace ``settings`` in the providers module."""
    from app.platform import providers as mod

    fake = _FakeSettings(**kwargs)
    monkeypatch.setattr(mod, "settings", fake)


# ---------------------------------------------------------------------------
# Task queue provider
# ---------------------------------------------------------------------------


def test_get_task_queue_default_returns_in_memory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, task_queue_provider="memory")
    queue = get_task_queue()
    assert isinstance(queue, TaskQueue)


def test_get_task_queue_unknown_provider_falls_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, task_queue_provider="unknown")
    queue = get_task_queue()
    assert isinstance(queue, TaskQueue)


def test_get_task_queue_redis_returns_redis_or_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, task_queue_provider="redis")
    queue = get_task_queue()
    from app.platform.tasks_redis import RedisTaskQueue

    assert isinstance(queue, (RedisTaskQueue, TaskQueue))


# ---------------------------------------------------------------------------
# Event bus provider
# ---------------------------------------------------------------------------


def test_get_event_bus_default_returns_in_memory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, event_bus_provider="memory")
    bus = get_event_bus()
    assert isinstance(bus, EventBus)


def test_get_event_bus_unknown_provider_falls_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, event_bus_provider="unknown")
    bus = get_event_bus()
    assert isinstance(bus, EventBus)


def test_get_event_bus_redis_returns_redis_or_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, event_bus_provider="redis")
    bus = get_event_bus()
    from app.platform.events_redis import RedisEventBus

    assert isinstance(bus, (RedisEventBus, EventBus))
