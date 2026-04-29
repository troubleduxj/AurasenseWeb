"""Tests for configuration-driven provider factories (P2-02).

Validates that ``get_cache()``, ``get_storage()``, ``get_webhook_engine()``
and ``get_notification_service()`` return the correct backend according to
settings overrides.
"""

from __future__ import annotations

import pytest

from app.platform.cache import InMemoryCache
from app.platform.notifications import NotificationService
from app.platform.providers import (
    get_cache,
    get_notification_service,
    get_storage,
    get_webhook_engine,
)
from app.platform.storage import LocalStorage
from app.platform.webhooks import WebhookEngine


class _FakeSettings:
    """Minimal settings stand-in for unit tests."""

    _DEFAULTS: dict[str, object] = {
        "storage_local_dir": "uploads",
        "storage_local_url": "/uploads",
        "storage_s3_bucket": "test-bucket",
        "storage_s3_region": "us-east-1",
        "cache_redis_url": "redis://127.0.0.1:6379/0",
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
# Cache provider
# ---------------------------------------------------------------------------


def test_get_cache_default_returns_in_memory(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_settings(monkeypatch, cache_provider="memory")
    cache = get_cache()
    assert isinstance(cache, InMemoryCache)


def test_get_cache_unknown_provider_falls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_settings(monkeypatch, cache_provider="unknown")
    cache = get_cache()
    assert isinstance(cache, InMemoryCache)


def test_get_cache_redis_returns_redis_or_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, cache_provider="redis")
    cache = get_cache()
    # If redis is unavailable it falls back to InMemoryCache
    from app.platform.cache_redis import RedisCache

    assert isinstance(cache, (RedisCache, InMemoryCache))


# ---------------------------------------------------------------------------
# Storage provider
# ---------------------------------------------------------------------------


def test_get_storage_default_returns_local(monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_settings(monkeypatch, storage_provider="local")
    storage = get_storage()
    assert isinstance(storage, LocalStorage)


def test_get_storage_unknown_provider_falls_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, storage_provider="unknown")
    storage = get_storage()
    assert isinstance(storage, LocalStorage)


# ---------------------------------------------------------------------------
# Webhook engine provider
# ---------------------------------------------------------------------------


def test_get_webhook_engine_default_returns_sync(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, webhook_delivery_mode="sync")
    engine = get_webhook_engine()
    assert isinstance(engine, WebhookEngine)


def test_get_webhook_engine_async_returns_async_or_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, webhook_delivery_mode="async")
    engine = get_webhook_engine()
    from app.platform.webhooks_async import AsyncWebhookEngine

    assert isinstance(engine, (AsyncWebhookEngine, WebhookEngine))


def test_get_webhook_engine_unknown_mode_falls_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, webhook_delivery_mode="unknown")
    engine = get_webhook_engine()
    assert isinstance(engine, WebhookEngine)


# ---------------------------------------------------------------------------
# Notification service provider
# ---------------------------------------------------------------------------


def test_get_notification_service_default_has_in_app(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, notification_channels="in_app")
    service = get_notification_service()
    assert isinstance(service, NotificationService)
    assert "in_app" in service.channel_names


def test_get_notification_service_multi_channel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_settings(monkeypatch, notification_channels="in_app,email,sms")
    service = get_notification_service()
    assert set(service.channel_names) == {"in_app", "email", "sms"}
