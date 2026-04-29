"""Platform provider factory – configuration-driven backend selection.

Centralises the creation of all pluggable platform backends so that
switching from development defaults to production implementations only
requires environment-variable changes.

Example::

    from app.platform.providers import get_cache, get_storage

    cache = get_cache()
    await cache.set("key", "value", ttl=60)

    storage = get_storage()
    obj = await storage.upload(file, filename="doc.pdf")
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from app.core.config import settings

if TYPE_CHECKING:
    from app.platform.cache import CacheBackend
    from app.platform.events import EventBusBackend
    from app.platform.notifications import NotificationService
    from app.platform.storage import StorageBackend
    from app.platform.tasks import TaskQueueBackend
    from app.platform.webhooks import WebhookEngine

logger = __import__("logging").getLogger(__name__)


# ---------------------------------------------------------------------------
# Cache provider
# ---------------------------------------------------------------------------


def get_cache() -> "CacheBackend":
    """Return a ``CacheBackend`` according to ``CACHE_PROVIDER`` setting."""
    from app.platform.cache import CacheBackend, InMemoryCache

    provider = (getattr(settings, "cache_provider", "memory") or "memory").lower()

    if provider == "redis":
        try:
            return _create_redis_cache()
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Redis cache init failed (%s), falling back to in-memory", exc
            )
            return InMemoryCache()

    if provider != "memory":
        logger.warning("Unknown cache provider %r, falling back to in-memory", provider)

    return InMemoryCache()


def _create_redis_cache() -> "CacheBackend":
    """Create a Redis-backed cache instance."""
    from app.platform.cache_redis import RedisCache

    url = getattr(settings, "cache_redis_url", None) or settings.redis_url
    return RedisCache(url=url)


# ---------------------------------------------------------------------------
# Storage provider
# ---------------------------------------------------------------------------


def get_storage() -> "StorageBackend":
    """Return a ``StorageBackend`` according to ``STORAGE_PROVIDER`` setting."""
    from app.platform.storage import LocalStorage, StorageBackend

    provider = (getattr(settings, "storage_provider", "local") or "local").lower()

    if provider == "s3":
        try:
            return _create_s3_storage()
        except Exception as exc:  # noqa: BLE001
            logger.warning("S3 storage init failed (%s), falling back to local", exc)
            return _create_local_storage()

    if provider != "local":
        logger.warning("Unknown storage provider %r, falling back to local", provider)

    return _create_local_storage()


def _create_local_storage() -> "StorageBackend":
    """Create a local filesystem storage instance."""
    from app.platform.storage import LocalStorage

    base_dir = getattr(settings, "storage_local_dir", "uploads")
    base_url = getattr(settings, "storage_local_url", "/uploads")
    return LocalStorage(base_dir=base_dir, base_url=base_url)


def _create_s3_storage() -> "StorageBackend":
    """Create an S3-compatible storage instance."""
    from app.platform.storage_s3 import S3Storage

    return S3Storage(
        endpoint_url=getattr(settings, "storage_s3_endpoint", None),
        bucket=getattr(settings, "storage_s3_bucket", "monitor-platform"),
        access_key=getattr(settings, "storage_s3_access_key", None),
        secret_key=getattr(settings, "storage_s3_secret_key", None),
        region=getattr(settings, "storage_s3_region", "us-east-1"),
        base_url=getattr(settings, "storage_s3_public_url", None),
    )


# ---------------------------------------------------------------------------
# Notification provider
# ---------------------------------------------------------------------------


def get_notification_service() -> "NotificationService":
    """Return a ``NotificationService`` with channels wired from config."""
    from app.platform.notifications import (
        EmailChannel,
        InAppChannel,
        NotificationService,
        SmsChannel,
        WebhookChannel,
    )

    service = NotificationService()
    channels_cfg = getattr(settings, "notification_channels", "in_app") or "in_app"
    channel_names = {c.strip().lower() for c in channels_cfg.split(",") if c.strip()}

    # InApp channel requires a session – registered lazily by callers
    if "in_app" in channel_names:
        service.register_channel("in_app", InAppChannel(session=None))

    if "email" in channel_names:
        service.register_channel("email", EmailChannel())

    if "sms" in channel_names:
        service.register_channel("sms", SmsChannel())

    if "webhook" in channel_names:
        service.register_channel("webhook", WebhookChannel())

    return service


# ---------------------------------------------------------------------------
# Webhook delivery provider
# ---------------------------------------------------------------------------


def get_webhook_engine() -> "WebhookEngine":
    """Return a ``WebhookEngine`` configured for sync or async delivery."""
    from app.platform.webhooks import WebhookEngine

    mode = (getattr(settings, "webhook_delivery_mode", "sync") or "sync").lower()

    if mode == "async":
        try:
            return _create_async_webhook_engine()
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Async webhook engine init failed (%s), falling back to sync", exc
            )
            return WebhookEngine()

    if mode != "sync":
        logger.warning("Unknown webhook delivery mode %r, falling back to sync", mode)

    return WebhookEngine()


def _create_async_webhook_engine() -> "WebhookEngine":
    """Create a webhook engine that delegates delivery to the task queue."""
    from app.platform.webhooks_async import AsyncWebhookEngine

    return AsyncWebhookEngine()


# ---------------------------------------------------------------------------
# Task queue provider
# ---------------------------------------------------------------------------


def get_task_queue() -> "TaskQueueBackend":
    """Return a ``TaskQueueBackend`` according to ``TASK_QUEUE_PROVIDER`` setting."""
    from app.platform.tasks import TaskQueue

    provider = (getattr(settings, "task_queue_provider", "memory") or "memory").lower()

    if provider == "redis":
        try:
            return _create_redis_task_queue()
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Redis task queue init failed (%s), falling back to in-memory", exc
            )
            return TaskQueue()

    if provider != "memory":
        logger.warning(
            "Unknown task queue provider %r, falling back to in-memory", provider
        )

    return TaskQueue()


def _create_redis_task_queue() -> "TaskQueueBackend":
    """Create a Redis-backed task queue instance."""
    from app.platform.tasks_redis import RedisTaskQueue

    url = getattr(settings, "task_queue_redis_url", None) or settings.redis_url
    return RedisTaskQueue(redis_url=url)


# ---------------------------------------------------------------------------
# Event bus provider
# ---------------------------------------------------------------------------


def get_event_bus() -> "EventBusBackend":
    """Return an ``EventBusBackend`` according to ``EVENT_BUS_PROVIDER`` setting."""
    from app.platform.events import EventBus

    provider = (getattr(settings, "event_bus_provider", "memory") or "memory").lower()

    if provider == "redis":
        try:
            return _create_redis_event_bus()
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Redis event bus init failed (%s), falling back to in-memory", exc
            )
            return EventBus()

    if provider != "memory":
        logger.warning(
            "Unknown event bus provider %r, falling back to in-memory", provider
        )

    return EventBus()


def _create_redis_event_bus() -> "EventBusBackend":
    """Create a Redis-backed event bus instance."""
    from app.platform.events_redis import RedisEventBus

    url = getattr(settings, "event_bus_redis_url", None) or settings.redis_url
    return RedisEventBus(redis_url=url)
