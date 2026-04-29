"""monitor-platform-core – reusable platform framework.

This package exposes the stable public API of the platform so that
third-party projects can consume it without importing from the
internal ``app.*`` namespace directly.

Example::

    from monitor_platform_core import create_app, Plugin, settings

    app = create_app()
"""

from __future__ import annotations

# Application factory
from app.main import create_app

# Configuration
from app.core.config import get_settings, settings

# Database
from app.core.db import AsyncSessionLocal, get_db_session

# Exception hierarchy
from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    InternalServerError,
    NotFoundError,
    PlatformError,
    TooManyRequestsError,
    UnauthorizedError,
    UnprocessableEntityError,
)

# Platform abstractions
from app.platform.cache import CacheBackend, InMemoryCache, memory_cache
from app.platform.events import EventBus
from app.platform.notifications import (
    EmailChannel,
    InAppChannel,
    NotificationChannel,
    NotificationContent,
    NotificationService,
    SmsChannel,
)
from app.platform.plugin import Plugin
from app.platform.plugin_registry import PluginRegistry, registry
from app.platform.scheduler import SchedulerEngine, scheduler_engine
from app.platform.storage import (
    LocalStorage,
    StorageBackend,
    StorageObject,
    local_storage,
)
from app.platform.tasks import TaskQueue, task_queue
from app.platform.webhooks import WebhookDeliveryResult, WebhookEngine
from app.platform.workflow import StateMachineEngine, TransitionRule, WorkflowDefinition

__all__ = [
    # App factory
    "create_app",
    # Config
    "get_settings",
    "settings",
    # DB
    "AsyncSessionLocal",
    "get_db_session",
    # Exceptions
    "PlatformError",
    "BadRequestError",
    "UnauthorizedError",
    "ForbiddenError",
    "NotFoundError",
    "ConflictError",
    "UnprocessableEntityError",
    "TooManyRequestsError",
    "InternalServerError",
    # Platform primitives
    "Plugin",
    "PluginRegistry",
    "registry",
    "TaskQueue",
    "task_queue",
    "SchedulerEngine",
    "scheduler_engine",
    "EventBus",
    # Cache
    "CacheBackend",
    "InMemoryCache",
    "memory_cache",
    # Storage
    "StorageBackend",
    "StorageObject",
    "LocalStorage",
    "local_storage",
    # Notifications
    "NotificationChannel",
    "NotificationContent",
    "NotificationService",
    "InAppChannel",
    "EmailChannel",
    "SmsChannel",
    # Webhooks
    "WebhookEngine",
    "WebhookDeliveryResult",
    # Workflow
    "StateMachineEngine",
    "WorkflowDefinition",
    "TransitionRule",
]
