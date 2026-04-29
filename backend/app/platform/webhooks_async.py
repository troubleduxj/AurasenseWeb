"""Async webhook engine backed by the task queue.

Delegates actual HTTP delivery to background tasks so that the caller
is not blocked by slow or unreliable subscribers.
"""

from __future__ import annotations

from typing import Any

from app.platform.webhooks import WebhookDeliveryResult, WebhookEngine


class AsyncWebhookEngine(WebhookEngine):
    """Webhook engine that queues deliveries via the platform task queue."""

    async def dispatch(
        self,
        event_type: str,
        payload: dict[str, Any],
        subscriptions: list[dict[str, Any]] | None = None,
    ) -> dict[str, WebhookDeliveryResult]:
        """Queue webhook deliveries instead of sending inline."""
        from app.platform.tasks import task_queue

        if subscriptions is None:
            subscriptions = []

        targets = [sub for sub in subscriptions if event_type in sub.get("events", [])]
        results: dict[str, WebhookDeliveryResult] = {}

        for sub in targets:
            sub_id = sub["id"]
            try:
                await task_queue.delay(
                    "webhook.deliver",
                    subscription=sub,
                    event_type=event_type,
                    payload=payload,
                )
                results[sub_id] = WebhookDeliveryResult(
                    success=True,
                    response_body="queued",
                )
            except Exception as exc:  # noqa: BLE001
                results[sub_id] = WebhookDeliveryResult(
                    success=False,
                    error=f"queue failed: {exc}",
                )

        return results
