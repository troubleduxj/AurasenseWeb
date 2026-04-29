"""Tests for the in-process event bus."""

import asyncio

import pytest

from app.platform.events import Event, EventBus


class TestEventBus:
    @pytest.mark.anyio
    async def test_subscribe_and_publish(self) -> None:
        bus = EventBus()
        received: list[Event] = []

        async def handler(event: Event) -> None:
            received.append(event)

        bus.subscribe("test.event", handler)
        bus.publish("test.event", {"key": "value"})

        # Give the event loop a tick to process the background task.
        await asyncio.sleep(0.05)

        assert len(received) == 1
        assert received[0].name == "test.event"
        assert received[0].payload == {"key": "value"}

    @pytest.mark.anyio
    async def test_decorator_subscribe(self) -> None:
        bus = EventBus()
        received: list[Event] = []

        @bus.subscribe("decorator.event")
        async def handler(event: Event) -> None:
            received.append(event)

        bus.publish("decorator.event", {"x": 1})
        await asyncio.sleep(0.05)

        assert len(received) == 1
        assert received[0].payload == {"x": 1}

    @pytest.mark.anyio
    async def test_multiple_handlers(self) -> None:
        bus = EventBus()
        results: list[str] = []

        async def h1(event: Event) -> None:
            results.append("h1")

        async def h2(event: Event) -> None:
            results.append("h2")

        bus.subscribe("multi", h1)
        bus.subscribe("multi", h2)
        bus.publish("multi")
        await asyncio.sleep(0.05)

        assert set(results) == {"h1", "h2"}

    @pytest.mark.anyio
    async def test_unsubscribe(self) -> None:
        bus = EventBus()
        received: list[Event] = []

        async def handler(event: Event) -> None:
            received.append(event)

        bus.subscribe("unsub", handler)
        bus.unsubscribe("unsub", handler)
        bus.publish("unsub")
        await asyncio.sleep(0.05)

        assert len(received) == 0

    @pytest.mark.anyio
    async def test_no_handler_no_error(self) -> None:
        bus = EventBus()
        # Publishing an event with no handlers should not raise.
        bus.publish("nonexistent")
        await asyncio.sleep(0.01)

    @pytest.mark.anyio
    async def test_handler_exception_isolated(self) -> None:
        bus = EventBus()
        results: list[str] = []

        async def bad_handler(_event: Event) -> None:
            raise RuntimeError("boom")

        async def good_handler(_event: Event) -> None:
            results.append("ok")

        bus.subscribe("isolated", bad_handler)
        bus.subscribe("isolated", good_handler)
        bus.publish("isolated")
        await asyncio.sleep(0.05)

        # good_handler should still run despite bad_handler crashing.
        assert results == ["ok"]

    @pytest.mark.anyio
    async def test_publish_and_wait(self) -> None:
        bus = EventBus()
        received: list[Event] = []

        async def handler(event: Event) -> None:
            await asyncio.sleep(0.01)
            received.append(event)

        bus.subscribe("wait", handler)
        await bus.publish_and_wait("wait", {"id": 42})

        assert len(received) == 1
        assert received[0].payload == {"id": 42}

    def test_listener_count(self) -> None:
        bus = EventBus()

        async def handler(_event: Event) -> None:
            pass

        assert bus.listener_count("count") == 0
        bus.subscribe("count", handler)
        assert bus.listener_count("count") == 1
