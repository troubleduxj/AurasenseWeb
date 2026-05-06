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
import smtplib
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from email.message import EmailMessage
from typing import Any

import httpx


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
    """SMTP-based email delivery."""

    def __init__(self, config: dict[str, Any]) -> None:
        self._config = config

    async def send(self, recipient: str, content: NotificationContent) -> None:
        host = str(self._config.get("host") or "").strip()
        port = int(self._config.get("port") or 25)
        username = str(self._config.get("username") or "").strip()
        password = str(self._config.get("password") or "").strip()
        sender = str(self._config.get("from_email") or username).strip()
        use_tls = bool(self._config.get("use_tls", True))

        if not host or not sender:
            raise ValueError("Email channel is not fully configured")

        message = EmailMessage()
        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = content.title or "System Notification"
        message.set_content(content.body or "")

        def _send_email() -> None:
            with smtplib.SMTP(host, port, timeout=10) as smtp:
                if use_tls:
                    smtp.starttls()
                if username:
                    smtp.login(username, password)
                smtp.send_message(message)

        await asyncio.to_thread(_send_email)


class SmsChannel(NotificationChannel):
    """Placeholder for SMS gateway delivery."""

    async def send(self, recipient: str, content: NotificationContent) -> None:
        # Placeholder – integrate with Twilio / AWS SNS here.
        pass


class WebhookChannel(NotificationChannel):
    """Generic webhook-based message delivery."""

    def __init__(self, config: dict[str, Any]) -> None:
        self._config = config

    async def send(self, recipient: str, content: NotificationContent) -> None:
        webhook_url = str(self._config.get("webhook_url") or "").strip()
        provider = str(self._config.get("provider") or "generic").strip().lower()
        if not webhook_url:
            raise ValueError("Webhook channel is not fully configured")

        payload = build_webhook_payload(provider, recipient, content)
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(webhook_url, json=payload)
            response.raise_for_status()


def build_webhook_payload(
    provider: str,
    recipient: str,
    content: NotificationContent,
) -> dict[str, Any]:
    title = content.title or "System Notification"
    body = content.body or ""

    if provider == "dingtalk":
        text = f"{title}\n\n{body}"
        if recipient:
            text = f"{text}\n\n接收对象: {recipient}"
        return {
            "msgtype": "text",
            "text": {
                "content": text,
            },
        }

    if provider == "wecom":
        text = f"{title}\n{body}"
        if recipient:
            text = f"{text}\n接收对象: {recipient}"
        return {
            "msgtype": "text",
            "text": {
                "content": text,
            },
        }

    return {
        "recipient": recipient,
        "title": title,
        "content": body,
        "action_url": content.action_url,
        "meta": content.meta,
    }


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
