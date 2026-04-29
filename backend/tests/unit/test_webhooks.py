"""Unit tests for the webhook engine."""

from __future__ import annotations

import asyncio
import json
from unittest.mock import AsyncMock, patch

import pytest

from app.platform.webhooks import WebhookDeliveryResult, WebhookEngine


class TestWebhookDeliveryResult:
    def test_defaults(self) -> None:
        r = WebhookDeliveryResult(success=True)
        assert r.status_code is None
        assert r.response_body == ""
        assert r.latency_ms == 0.0
        assert r.error is None


class TestWebhookEngine:
    @pytest.mark.anyio
    async def test_dispatch_no_subscriptions(self) -> None:
        engine = WebhookEngine()
        results = await engine.dispatch("x", {})
        assert results == {}

    @pytest.mark.anyio
    async def test_dispatch_filters_by_event(self) -> None:
        engine = WebhookEngine()

        async def mock_deliver(sub, event, payload):
            return WebhookDeliveryResult(success=True, status_code=200)

        engine._deliver = mock_deliver  # type: ignore[method-assign]

        subs = [
            {"id": "s1", "url": "http://a/hook", "events": ["a", "b"]},
            {"id": "s2", "url": "http://b/hook", "events": ["b"]},
        ]
        results = await engine.dispatch("a", {"k": 1}, subscriptions=subs)
        assert set(results.keys()) == {"s1"}

    @pytest.mark.anyio
    async def test_deliver_success(self) -> None:
        engine = WebhookEngine()
        mock_response = AsyncMock()
        mock_response.is_success = True
        mock_response.status_code = 200
        mock_response.text = "ok"

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.is_closed = False

        with patch("app.platform.webhooks.httpx.AsyncClient", return_value=mock_client):
            result = await engine._deliver(
                {"id": "s1", "url": "http://hook", "events": [], "secret": "sec"},
                "alarm",
                {"level": "high"},
            )

        assert result.success is True
        assert result.status_code == 200
        assert result.error is None
        call = mock_client.post.call_args
        assert call[1]["headers"]["Content-Type"] == "application/json"
        assert "X-Webhook-Signature" in call[1]["headers"]
        body = json.loads(call[1]["content"])
        assert body["event"] == "alarm"
        assert body["payload"] == {"level": "high"}

    @pytest.mark.anyio
    async def test_deliver_client_error_no_retry(self) -> None:
        engine = WebhookEngine()
        mock_response = AsyncMock()
        mock_response.is_success = False
        mock_response.status_code = 400
        mock_response.text = "bad request"

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.is_closed = False

        with patch("app.platform.webhooks.httpx.AsyncClient", return_value=mock_client):
            result = await engine._deliver(
                {"id": "s1", "url": "http://hook", "events": [], "retry_count": 3},
                "x",
                {},
            )

        assert result.success is False
        assert result.status_code == 400
        # 4xx should not retry – only one POST.
        assert mock_client.post.call_count == 1

    @pytest.mark.anyio
    async def test_deliver_server_error_retries(self) -> None:
        engine = WebhookEngine()
        mock_response = AsyncMock()
        mock_response.is_success = False
        mock_response.status_code = 503
        mock_response.text = "unavailable"

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.is_closed = False

        with patch("app.platform.webhooks.httpx.AsyncClient", return_value=mock_client):
            result = await engine._deliver(
                {"id": "s1", "url": "http://hook", "events": [], "retry_count": 2},
                "x",
                {},
            )

        assert result.success is False
        assert result.status_code == 503
        # Initial + 2 retries = 3 attempts.
        assert mock_client.post.call_count == 3

    @pytest.mark.anyio
    async def test_deliver_request_error_retries(self) -> None:
        engine = WebhookEngine()
        import httpx

        mock_client = AsyncMock()
        mock_client.post = AsyncMock(
            side_effect=httpx.RequestError("connection refused")
        )
        mock_client.is_closed = False

        with patch("app.platform.webhooks.httpx.AsyncClient", return_value=mock_client):
            result = await engine._deliver(
                {"id": "s1", "url": "http://hook", "events": [], "retry_count": 1},
                "x",
                {},
            )

        assert result.success is False
        assert "connection refused" in (result.error or "")
        assert mock_client.post.call_count == 2

    @pytest.mark.anyio
    async def test_dispatch_concurrent_limit(self) -> None:
        engine = WebhookEngine()
        call_times: list[float] = []

        async def slow_deliver(sub, event, payload):
            call_times.append(asyncio.get_event_loop().time())
            await asyncio.sleep(0.05)
            return WebhookDeliveryResult(success=True, status_code=200)

        engine._deliver = slow_deliver  # type: ignore[method-assign]

        subs = [
            {"id": f"s{i}", "url": "http://hook", "events": ["ev"]} for i in range(30)
        ]
        start = asyncio.get_event_loop().time()
        await engine.dispatch("ev", {}, subscriptions=subs)
        elapsed = asyncio.get_event_loop().time() - start

        # 30 calls with semaphore 20 and 0.05s sleep each batch.
        # Should take ~0.1s (2 batches) not 1.5s (sequential).
        assert elapsed < 0.3

    @pytest.mark.anyio
    async def test_close_client(self) -> None:
        engine = WebhookEngine()
        mock_client = AsyncMock()
        mock_client.is_closed = False
        engine._client = mock_client
        await engine.close()
        assert engine._client is None
        mock_client.aclose.assert_awaited_once()
