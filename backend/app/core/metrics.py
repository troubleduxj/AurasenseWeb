"""Prometheus metrics middleware and registry.

Provides HTTP request metrics collection with counters and histograms
for latency, status codes, and request counts by path.
"""

from __future__ import annotations

import time
from typing import Any

from fastapi import Request, Response
from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST,
)

# ---------------------------------------------------------------------------
# Metric definitions
# ---------------------------------------------------------------------------

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status_code"],
)

HTTP_REQUEST_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
    buckets=[0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

HTTP_REQUESTS_IN_PROGRESS = Gauge(
    "http_requests_in_progress",
    "HTTP requests currently in progress",
    ["method", "path"],
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------


class PrometheusMiddleware:
    """ASGI middleware for Prometheus metrics collection.

    Usage:
        from app.core.metrics import PrometheusMiddleware
        app.add_middleware(PrometheusMiddleware)
    """

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        method = scope.get("method", "GET")
        path = scope.get("path", "/")

        # Skip metrics endpoint to avoid recursion
        if path == "/metrics":
            await self.app(scope, receive, send)
            return

        # Normalize path (remove IDs from path labels)
        normalized_path = self._normalize_path(path)

        HTTP_REQUESTS_IN_PROGRESS.labels(method=method, path=normalized_path).inc()
        start_time = time.perf_counter()

        status_code = "500"

        async def wrapped_send(message: dict[str, Any]) -> None:
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = str(message.get("status", 500))
            await send(message)

        try:
            await self.app(scope, receive, wrapped_send)
        finally:
            duration = time.perf_counter() - start_time
            HTTP_REQUESTS_IN_PROGRESS.labels(method=method, path=normalized_path).dec()
            HTTP_REQUEST_DURATION.labels(method=method, path=normalized_path).observe(
                duration
            )
            HTTP_REQUESTS_TOTAL.labels(
                method=method, path=normalized_path, status_code=status_code
            ).inc()

    @staticmethod
    def _normalize_path(path: str) -> str:
        """Normalize path by replacing dynamic segments with placeholders."""
        parts = path.strip("/").split("/")
        normalized = []

        for part in parts:
            # Replace UUIDs and numeric IDs
            if len(part) == 36 and part.count("-") == 4:
                normalized.append("{uuid}")
            elif part.isdigit():
                normalized.append("{id}")
            else:
                normalized.append(part)

        return "/" + "/".join(normalized) if normalized else "/"


# ---------------------------------------------------------------------------
# Metrics endpoint
# ---------------------------------------------------------------------------


def get_metrics_response() -> tuple[bytes, str]:
    """Generate Prometheus metrics response."""
    return generate_latest(), CONTENT_TYPE_LATEST
