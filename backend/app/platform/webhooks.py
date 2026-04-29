"""Webhook engine for outbound event delivery.

Usage::

    from app.platform.webhooks import WebhookEngine

    engine = WebhookEngine()
    await engine.dispatch("device.alarm", {"device_id": "123", "level": "critical"})
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import time
from dataclasses import dataclass, field
from typing import Any

import httpx


@dataclass
class WebhookDeliveryResult:
    """Outcome of a single webhook delivery attempt."""

    success: bool
    status_code: int | None = None
    response_body: str = ""
    latency_ms: float = 0.0
    error: str | None = None


class WebhookEngine:
    """Dispatch events to registered webhook subscriptions.

    * Subscriptions are matched by ``events`` list.
    * Each delivery is signed with ``X-Webhook-Signature`` (HMAC-SHA256).
    * Failed deliveries are retried with exponential backoff.
    """

    def __init__(self, timeout: float = 10.0) -> None:
        self._timeout = timeout
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(timeout=self._timeout)
        return self._client

    async def close(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def dispatch(
        self,
        event_type: str,
        payload: dict[str, Any],
        subscriptions: list[dict[str, Any]] | None = None,
    ) -> dict[str, WebhookDeliveryResult]:
        """Send *payload* to every subscription matching *event_type*.

        If *subscriptions* is ``None``, callers must load them from the DB
        beforehand.  The engine operates purely in-memory to stay testable.
        """
        if subscriptions is None:
            subscriptions = []

        targets = [sub for sub in subscriptions if event_type in sub.get("events", [])]

        semaphore = asyncio.Semaphore(20)
        results: dict[str, WebhookDeliveryResult] = {}

        async def _send_one(sub: dict[str, Any]) -> None:
            async with semaphore:
                result = await self._deliver(sub, event_type, payload)
                results[sub["id"]] = result

        await asyncio.gather(
            *[_send_one(sub) for sub in targets], return_exceptions=True
        )
        return results

    async def _deliver(
        self,
        subscription: dict[str, Any],
        event_type: str,
        payload: dict[str, Any],
    ) -> WebhookDeliveryResult:
        url: str = subscription["url"]
        secret: str | None = subscription.get("secret")
        max_retries: int = subscription.get("retry_count", 3)

        body = json.dumps(
            {"event": event_type, "timestamp": time.time(), "payload": payload},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "MonitorPlatform-Webhook/1.0",
        }
        if secret:
            signature = hmac.new(
                secret.encode("utf-8"), body.encode("utf-8"), hashlib.sha256
            ).hexdigest()
            headers["X-Webhook-Signature"] = f"sha256={signature}"

        client = await self._get_client()
        last_result: WebhookDeliveryResult | None = None

        for attempt in range(max_retries + 1):
            start = time.perf_counter()
            try:
                response = await client.post(url, content=body, headers=headers)
                latency = (time.perf_counter() - start) * 1000
                if response.is_success:
                    return WebhookDeliveryResult(
                        success=True,
                        status_code=response.status_code,
                        response_body=response.text[:512],
                        latency_ms=latency,
                    )
                # Retry on server errors or timeouts.
                if response.status_code < 500 and response.status_code != 408:
                    return WebhookDeliveryResult(
                        success=False,
                        status_code=response.status_code,
                        response_body=response.text[:512],
                        latency_ms=latency,
                    )
                last_result = WebhookDeliveryResult(
                    success=False,
                    status_code=response.status_code,
                    response_body=response.text[:512],
                    latency_ms=latency,
                )
            except httpx.RequestError as exc:
                latency = (time.perf_counter() - start) * 1000
                last_result = WebhookDeliveryResult(
                    success=False,
                    latency_ms=latency,
                    error=str(exc),
                )
                if attempt == max_retries:
                    return last_result
            # Exponential backoff: 1s, 2s, 4s, ... capped at 30s.
            if attempt < max_retries:
                await asyncio.sleep(min(2**attempt, 30))

        return last_result or WebhookDeliveryResult(
            success=False, error="max retries exceeded"
        )
