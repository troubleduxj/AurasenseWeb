"""Unit tests for the notification hub."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from app.platform.notifications import (
    EmailChannel,
    InAppChannel,
    NotificationChannel,
    NotificationContent,
    NotificationService,
    SmsChannel,
    WebhookChannel,
)


class _FakeChannel(NotificationChannel):
    """Capture-all fake channel for unit tests."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, NotificationContent]] = []
        self.should_fail = False

    async def send(self, recipient: str, content: NotificationContent) -> None:
        if self.should_fail:
            raise RuntimeError("boom")
        self.sent.append((recipient, content))


class _SlowChannel(NotificationChannel):
    """Simulates slow delivery to test concurrency limits."""

    def __init__(self, delay: float = 0.0) -> None:
        self.delay = delay
        self.sent: list[tuple[str, NotificationContent]] = []
        self.max_concurrent = 0
        self._current = 0

    async def send(self, recipient: str, content: NotificationContent) -> None:
        self._current += 1
        self.max_concurrent = max(self.max_concurrent, self._current)
        await asyncio.sleep(self.delay)
        self.sent.append((recipient, content))
        self._current -= 1


class TestNotificationContent:
    def test_defaults(self) -> None:
        c = NotificationContent()
        assert c.title == ""
        assert c.body == ""
        assert c.action_url is None
        assert c.meta == {}

    def test_custom_values(self) -> None:
        c = NotificationContent(title="t", body="b", action_url="/a", meta={"k": 1})
        assert c.title == "t"
        assert c.body == "b"
        assert c.action_url == "/a"
        assert c.meta == {"k": 1}


class TestChannels:
    @pytest.mark.anyio
    async def test_fake_channel_send(self) -> None:
        ch = _FakeChannel()
        content = NotificationContent(body="hello")
        await ch.send("user-1", content)
        assert ch.sent == [("user-1", content)]

    @pytest.mark.anyio
    async def test_email_channel_requires_configuration(self) -> None:
        ch = EmailChannel({})
        with pytest.raises(ValueError, match="fully configured"):
            await ch.send("a@b.com", NotificationContent(body="x"))

    @pytest.mark.anyio
    async def test_sms_channel_is_noop(self) -> None:
        ch = SmsChannel()
        await ch.send("+123", NotificationContent(body="x"))

    @pytest.mark.anyio
    async def test_webhook_channel_requires_configuration(self) -> None:
        ch = WebhookChannel({})
        with pytest.raises(ValueError, match="fully configured"):
            await ch.send("https://hook", NotificationContent(body="x"))

    @pytest.mark.anyio
    async def test_in_app_channel_with_mock_session(self) -> None:
        class _MockSession:
            def __init__(self) -> None:
                self.added: list[Any] = []

            def add(self, obj: Any) -> None:
                self.added.append(obj)

        session = _MockSession()
        ch = InAppChannel(session)
        await ch.send(
            "user-1",
            NotificationContent(
                title="Welcome", body="Hello {name}", action_url="/home", meta={"k": 1}
            ),
        )
        assert len(session.added) == 1
        record = session.added[0]
        assert record.recipient_identifier == "user-1"
        assert record.title == "Welcome"
        assert record.content == "Hello {name}"
        assert record.action_url == "/home"
        assert record.meta == {"k": 1}
        assert record.channel == "in_app"


class TestNotificationService:
    @pytest.mark.anyio
    async def test_register_and_unregister_channel(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("fake", ch)
        assert svc.channel_names == ["fake"]
        svc.unregister_channel("fake")
        assert svc.channel_names == []

    @pytest.mark.anyio
    async def test_send_dispatches_to_registered_channel(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("fake", ch)
        await svc.send(
            template_code="Hello {name}",
            recipients=["u1", "u2"],
            variables={"name": "Alice"},
            channels=["fake"],
        )
        assert len(ch.sent) == 2
        assert ch.sent[0][0] == "u1"
        assert ch.sent[0][1].body == "Hello Alice"
        assert ch.sent[1][0] == "u2"

    @pytest.mark.anyio
    async def test_send_ignores_unregistered_channel(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("fake", ch)
        await svc.send(
            template_code="Hi",
            recipients=["u1"],
            channels=["fake", "missing"],
        )
        # Only 'fake' should deliver; missing is silently skipped.
        assert len(ch.sent) == 1

    @pytest.mark.anyio
    async def test_isolated_channel_failure(self) -> None:
        svc = NotificationService()
        ok = _FakeChannel()
        bad = _FakeChannel()
        bad.should_fail = True
        svc.register_channel("ok", ok)
        svc.register_channel("bad", bad)
        await svc.send(
            template_code="msg",
            recipients=["u1"],
            channels=["ok", "bad"],
        )
        assert len(ok.sent) == 1
        assert len(bad.sent) == 0

    @pytest.mark.anyio
    async def test_concurrent_dispatch_limited(self) -> None:
        svc = NotificationService()
        ch = _SlowChannel(delay=0.05)
        svc.register_channel("slow", ch)
        await svc.send(
            template_code="x",
            recipients=[f"u{i}" for i in range(30)],
            channels=["slow"],
        )
        assert len(ch.sent) == 30
        assert ch.max_concurrent <= 20

    @pytest.mark.anyio
    async def test_send_without_channels_uses_in_app_default(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("in_app", ch)
        await svc.send(
            template_code="Hello",
            recipients=["u1"],
        )
        assert len(ch.sent) == 1
        assert ch.sent[0][1].body == "Hello"

    @pytest.mark.anyio
    async def test_send_priority_parameter_accepted(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("fake", ch)
        await svc.send(
            template_code="Alert",
            recipients=["u1"],
            channels=["fake"],
            priority="urgent",
        )
        assert len(ch.sent) == 1

    @pytest.mark.anyio
    async def test_send_raw_template_when_no_db_record(self) -> None:
        svc = NotificationService()
        ch = _FakeChannel()
        svc.register_channel("fake", ch)
        await svc.send(
            template_code="Code {x}",
            recipients=["u1"],
            variables={"x": "99"},
            channels=["fake"],
        )
        assert ch.sent[0][1].body == "Code 99"
        assert ch.sent[0][1].title == ""
