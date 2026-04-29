"""Monitor platform – pluggable backend abstractions.

Re-exports the most commonly-used platform symbols so that consumers
can write::

    from app.platform import Plugin, get_cache, get_storage
"""

from __future__ import annotations

from app.platform.cache import CacheBackend, InMemoryCache
from app.platform.notifications import (
    EmailChannel,
    InAppChannel,
    NotificationChannel,
    NotificationContent,
    NotificationService,
    SmsChannel,
    WebhookChannel,
)
from app.platform.plugin import Plugin
from app.platform.plugin_registry import PluginRegistry, registry
from app.platform.providers import (
    get_cache,
    get_event_bus,
    get_notification_service,
    get_storage,
    get_task_queue,
    get_webhook_engine,
)
from app.platform.storage import LocalStorage, StorageBackend, StorageObject
from app.platform.tasks import TaskQueueBackend
from app.platform.events import EventBusBackend
from app.platform.webhooks import WebhookDeliveryResult, WebhookEngine

__all__ = [
    # Core abstractions
    "Plugin",
    "PluginRegistry",
    "registry",
    # Cache
    "CacheBackend",
    "InMemoryCache",
    # Storage
    "StorageBackend",
    "LocalStorage",
    "StorageObject",
    # Notifications
    "NotificationChannel",
    "NotificationContent",
    "NotificationService",
    "InAppChannel",
    "EmailChannel",
    "SmsChannel",
    "WebhookChannel",
    # Webhooks
    "WebhookEngine",
    "WebhookDeliveryResult",
    # Provider factories (P2-02)
    "get_cache",
    "get_storage",
    "get_notification_service",
    "get_webhook_engine",
    # Provider factories (P2-01)
    "get_task_queue",
    "get_event_bus",
    "TaskQueueBackend",
    "EventBusBackend",
]
