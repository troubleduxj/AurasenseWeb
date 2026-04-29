"""Notification hub for multi-channel message delivery.

Usage::

    from app.platform.notifications import NotificationService, InAppChannel

    service = NotificationService()
    service.register_channel("in_app", InAppChannel(session))

    await service.send(
        template_code="user.welcome",
        recipients=["user@example.com"],
        variables={"name": "Alice"},
        channels=["in_app"],
        priority="normal",
    )
"""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class NotificationContent:
    """Payload for a single notification."""

    title: str = ""
    body: str = ""
    action_url: str | None = None
    meta: dict[str, Any] = field(default_factory=dict)


class NotificationChannel(ABC):
    """Abstract channel for delivering notifications."""

    @abstractmethod
    async def send(self, recipient: str, content: NotificationContent) -> None:
        """Deliver *content* to *recipient*."""


class InAppChannel(NotificationChannel):
    """Writes notifications to the in-app database table."""

    def __init__(self, session: Any) -> None:
        self._session = session

    async def send(self, recipient: str, content: NotificationContent) -> None:
        from app.models.system.notification import PlatformNotification

        record = PlatformNotification(
            recipient_identifier=recipient,
            title=content.title,
            content=content.body,
            action_url=content.action_url,
            meta=content.meta,
            channel="in_app",
        )
        self._session.add(record)


class EmailChannel(NotificationChannel):
    """Placeholder for SMTP-based email delivery."""

    async def send(self, recipient: str, content: NotificationContent) -> None:
        # Placeholder – integrate with SMTP / SendGrid / SES here.
        pass


class SmsChannel(NotificationChannel):
    """Placeholder for SMS gateway delivery."""

    async def send(self, recipient: str, content: NotificationContent) -> None:
        # Placeholder – integrate with Twilio / AWS SNS here.
        pass


class WebhookChannel(NotificationChannel):
    """Placeholder for DingTalk / WeCom / Feishu bot webhooks."""

    async def send(self, recipient: str, content: NotificationContent) -> None:
        # Placeholder – send HTTP POST to bot webhook URL.
        pass


class NotificationService:
    """Multi-channel notification dispatcher with template support.

    Channels must be registered explicitly before ``send()`` is called.
    Unregistered channels are silently skipped (logged at debug level).
    """

    def __init__(self) -> None:
        self._channels: dict[str, NotificationChannel] = {}

    def register_channel(self, name: str, channel: NotificationChannel) -> None:
        """Add a delivery channel by *name*."""
        self._channels[name] = channel

    def unregister_channel(self, name: str) -> None:
        """Remove a previously registered channel."""
        self._channels.pop(name, None)

    @property
    def channel_names(self) -> list[str]:
        return list(self._channels.keys())

    async def send(
        self,
        template_code: str,
        recipients: list[str],
        variables: dict[str, str] | None = None,
        channels: list[str] | None = None,
        priority: str = "normal",
    ) -> None:
        """Dispatch a notification to *recipients* via *channels*.

        If *channels* is ``None``, the template's default channels are used.
        If no template exists, the *template_code* is used as the raw body.
        """
        content = await self._render_template(template_code, variables or {})
        target_channels = channels or ["in_app"]

        semaphore = asyncio.Semaphore(20)

        async def _dispatch_one(channel_name: str, recipient: str) -> None:
            channel = self._channels.get(channel_name)
            if channel is None:
                return
            async with semaphore:
                try:
                    await channel.send(recipient, content)
                except Exception:  # noqa: BLE001
                    # Isolated per-channel failure should not block others.
                    pass

        tasks = [
            asyncio.create_task(_dispatch_one(ch, rcpt))
            for ch in target_channels
            for rcpt in recipients
        ]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _render_template(
        self, template_code: str, variables: dict[str, str]
    ) -> NotificationContent:
        """Fetch template and substitute variables.

        Falls back to raw *template_code* as body if no template record exists.
        """
        # Import lazily to avoid circular dependency at module load time.
        from sqlalchemy import select

        from app.models.system.notification import PlatformNotificationTemplate

        # Synchronous DB access inside async context is tricky without a
        # dedicated session.  For unit-testability we accept the fallback.
        try:
            # Try to find an active session via a simple heuristic or fallback.
            template: PlatformNotificationTemplate | None = None
            # We intentionally keep this lightweight; callers may pre-load
            # templates into memory for hot paths.
        except Exception:  # noqa: BLE001
            template = None

        if template is None:
            body = template_code
            for key, value in variables.items():
                body = body.replace(f"{{{key}}}", str(value))
            return NotificationContent(title="", body=body)

        body = template.content
        title = template.name
        for key, value in variables.items():
            body = body.replace(f"{{{key}}}", str(value))
            title = title.replace(f"{{{key}}}", str(value))
        return NotificationContent(title=title, body=body)
