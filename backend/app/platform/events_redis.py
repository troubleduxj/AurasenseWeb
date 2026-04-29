"""Redis-backed distributed event bus.

Uses Redis Pub/Sub for cross-process event distribution.  Each instance
subscribes to a channel per event name and publishes JSON-encoded payloads.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from app.platform.events import Event, EventBusBackend, Handler

logger = __import__("logging").getLogger(__name__)


class RedisEventBus(EventBusBackend):
    """Distributed event bus backed by Redis Pub/Sub.

    Events are serialised to JSON and published to ``platform:events:<name>``
    channels.  A background listener task dispatches received messages to
    in-process handlers.
    """

    def __init__(
        self,
        redis_url: str = "redis://127.0.0.1:6379/0",
        channel_prefix: str = "platform:events",
    ) -> None:
        from redis.asyncio import Redis

        self._redis: Redis = Redis.from_url(redis_url, decode_responses=True)
        self._channel_prefix = channel_prefix
        self._handlers: dict[str, list[Handler]] = {}
        self._running = False
        self._listener_task: asyncio.Task[Any] | None = None
        self._pubsub: Any | None = None

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self) -> None:
        """Subscribe to Redis Pub/Sub and start the listener loop."""
        if self._running:
            return
        self._running = True
        self._pubsub = self._redis.pubsub()
        await self._pubsub.psubscribe(f"{self._channel_prefix}:*")
        self._listener_task = asyncio.create_task(self._listener_loop())
        logger.info("RedisEventBus listener started")

    async def stop(self) -> None:
        """Unsubscribe and stop the listener loop."""
        self._running = False
        if self._pubsub:
            try:
                await self._pubsub.punsubscribe()
                await self._pubsub.close()
            except Exception as exc:  # noqa: BLE001
                logger.warning("RedisEventBus unsubscribe error: %s", exc)
            self._pubsub = None
        if self._listener_task:
            self._listener_task.cancel()
            try:
                await self._listener_task
            except asyncio.CancelledError:
                pass
            self._listener_task = None
        logger.info("RedisEventBus listener stopped")

    async def _listener_loop(self) -> None:
        while self._running and self._pubsub:
            try:
                message = await self._pubsub.get_message(
                    ignore_subscribe_messages=True, timeout=1.0
                )
                if message is not None:
                    await self._on_message(message)
            except Exception as exc:  # noqa: BLE001
                logger.warning("RedisEventBus listener error: %s", exc)
                await asyncio.sleep(0.5)

    async def _on_message(self, message: dict[str, Any]) -> None:
        channel: str = message.get("channel", "")
        data_raw = message.get("data", "{}")
        try:
            data = json.loads(data_raw)
        except json.JSONDecodeError:
            return

        # channel format: platform:events:<event_name>
        prefix = f"{self._channel_prefix}:"
        if channel.startswith(prefix):
            event_name = channel[len(prefix) :]
        else:
            event_name = channel

        event = Event(
            name=event_name,
            payload=data.get("payload", {}),
            metadata=data.get("metadata", {}),
        )
        handlers = self._handlers.get(event_name, [])
        for handler in handlers:
            asyncio.create_task(_run_handler(handler, event))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def subscribe(
        self, event_name: str, handler: Handler | None = None
    ) -> Handler | Any:
        if handler is not None:
            self._handlers.setdefault(event_name, []).append(handler)
            return handler

        def decorator(fn: Handler) -> Handler:
            self._handlers.setdefault(event_name, []).append(fn)
            return fn

        return decorator

    def unsubscribe(self, event_name: str, handler: Handler) -> None:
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
        data = {
            "payload": payload or {},
            "metadata": metadata or {},
        }
        channel = f"{self._channel_prefix}:{event_name}"
        asyncio.create_task(self._redis.publish(channel, json.dumps(data)))

    async def publish_and_wait(
        self,
        event_name: str,
        payload: dict[str, Any] | None = None,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        event = Event(name=event_name, payload=payload or {}, metadata=metadata or {})
        handlers = self._handlers.get(event_name, [])
        if handlers:
            await asyncio.gather(
                *[_run_handler(h, event) for h in handlers], return_exceptions=True
            )
        # Also broadcast to Redis so other instances receive it
        self.publish(event_name, payload, metadata=metadata)

    def listener_count(self, event_name: str) -> int:
        return len(self._handlers.get(event_name, []))


async def _run_handler(handler: Handler, event: Event) -> None:
    try:
        await handler(event)
    except Exception:
        pass
