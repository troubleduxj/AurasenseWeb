"""Event bus for in-process pub/sub.

Provides a lightweight, async-first event bus for decoupled communication
between plugins and platform modules. Events are dispatched in-process only;
for cross-process distribution a message queue (Redis/RabbitMQ) should be
layered on top.

Usage::

    from app.platform.events import event_bus, Event

    @event_bus.subscribe("user.created")
    async def on_user_created(event: Event) -> None:
        print(f"User {event.payload['id']} created")

    event_bus.publish("user.created", {"id": 1})
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, overload


@dataclass
class Event:
    """A domain event."""

    name: str
    payload: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


Handler = Callable[[Event], Awaitable[None]]


class EventBusBackend(ABC):
    """Abstract base for pluggable event bus implementations."""

    @overload
    def subscribe(self, event_name: str, handler: Handler) -> Handler: ...

    @overload
    def subscribe(self, event_name: str) -> Callable[[Handler], Handler]: ...

    @abstractmethod
    def subscribe(
        self, event_name: str, handler: Handler | None = None
    ) -> Handler | Callable[[Handler], Handler]:
        """Register a handler for an event."""

    @abstractmethod
    def unsubscribe(self, event_name: str, handler: Handler) -> None:
        """Remove a handler from an event."""

    @abstractmethod
    def publish(
        self,
        event_name: str,
        payload: dict[str, Any] | None = None,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Fire an event. Handlers are scheduled as background tasks."""

    @abstractmethod
    async def publish_and_wait(
        self,
        event_name: str,
        payload: dict[str, Any] | None = None,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Fire an event and await all handlers."""

    @abstractmethod
    def listener_count(self, event_name: str) -> int:
        """Return the number of registered listeners for an event."""


class EventBus(EventBusBackend):
    """In-process async event bus."""

    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = {}

    @overload
    def subscribe(self, event_name: str, handler: Handler) -> Handler: ...

    @overload
    def subscribe(self, event_name: str) -> Callable[[Handler], Handler]: ...

    def subscribe(
        self, event_name: str, handler: Handler | None = None
    ) -> Handler | Callable[[Handler], Handler]:
        """Register a handler for an event.

        May be used as a decorator or called directly::

            @bus.subscribe("user.created")
            async def handler(event): ...

            bus.subscribe("user.created", handler)
        """
        if handler is not None:
            self._handlers.setdefault(event_name, []).append(handler)
            return handler

        def decorator(fn: Handler) -> Handler:
            self._handlers.setdefault(event_name, []).append(fn)
            return fn

        return decorator

    def unsubscribe(self, event_name: str, handler: Handler) -> None:
        """Remove a handler from an event."""
        if event_name in self._handlers:
            self._handlers[event_name] = [
                h for h in self._handlers[event_name] if h is not handler
            ]

    def publish(
        self,
        event_name: str,
        payload: dict[str, Any] | None = None,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Fire an event. Handlers are scheduled as background tasks."""
        event = Event(name=event_name, payload=payload or {}, metadata=metadata or {})
        handlers = self._handlers.get(event_name, [])
        for handler in handlers:
            asyncio.create_task(_run_handler(handler, event))

    async def publish_and_wait(
        self,
        event_name: str,
        payload: dict[str, Any] | None = None,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Fire an event and await all handlers."""
        event = Event(name=event_name, payload=payload or {}, metadata=metadata or {})
        handlers = self._handlers.get(event_name, [])
        if handlers:
            await asyncio.gather(
                *[_run_handler(h, event) for h in handlers], return_exceptions=True
            )

    def listener_count(self, event_name: str) -> int:
        return len(self._handlers.get(event_name, []))


async def _run_handler(handler: Handler, event: Event) -> None:
    try:
        await handler(event)
    except Exception:
        # Suppress errors to prevent one bad handler from breaking others.
        # In production, integrate with your logging/observability stack.
        pass


event_bus = EventBus()
