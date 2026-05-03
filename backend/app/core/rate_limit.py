"""In-memory rate limiting middleware.

Uses a sliding-window counter backed by an in-memory dictionary.  This is
sufficient for single-instance deployments; for horizontal scaling the
implementation should be swapped for a Redis-backed store (e.g. ``limits``
library).

Endpoints under ``/health`` and ``/metrics`` are excluded.
"""

from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import get_settings
from app.core.exceptions import TooManyRequestsError
from app.core.response import ApiResponse


class _SlidingWindow:
    """A simple in-memory sliding window counter per key."""

    def __init__(self, limit: int, window_seconds: int) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._requests: dict[str, list[float]] = {}

    def is_allowed(self, key: str) -> tuple[bool, int]:
        """Return ``(allowed, retry_after)``.

        ``retry_after`` is the number of seconds until the oldest request in
        the current window expires.
        """
        now = time.time()
        cutoff = now - self.window_seconds
        timestamps = self._requests.get(key, [])
        # Purge stale entries
        timestamps = [ts for ts in timestamps if ts > cutoff]
        self._requests[key] = timestamps

        if len(timestamps) < self.limit:
            timestamps.append(now)
            return True, 0

        oldest = timestamps[0]
        retry_after = int(oldest + self.window_seconds - now) + 1
        return False, retry_after


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate-limit requests based on client IP and path category.

    * Authentication endpoints (``/auth/*``) → stricter limit.
    * Everything else → default limit.

    The limits are read from ``settings.rate_limit_*``.
    """

    def __init__(self, app: Any) -> None:
        super().__init__(app)
        settings = get_settings()
        api_prefix = settings.api_prefix.rstrip("/")
        self._default_window = self._parse_limit(settings.rate_limit_default)
        self._auth_window = self._parse_limit(settings.rate_limit_auth)
        self._default_limiter = _SlidingWindow(*self._default_window)
        self._auth_limiter = _SlidingWindow(*self._auth_window)
        self._exclude: set[str] = {"/health", "/metrics"}
        # Only rate-limit credential submission aggressively.
        self._strict_auth_paths: set[str] = {f"{api_prefix}/auth/login"}

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.url.path in self._exclude:
            return await call_next(request)

        client_ip = self._client_ip(request)
        normalized_path = request.url.path.rstrip("/") or "/"
        is_strict_auth_path = normalized_path in self._strict_auth_paths
        limiter = self._auth_limiter if is_strict_auth_path else self._default_limiter
        key = f"{client_ip}:{normalized_path}" if is_strict_auth_path else client_ip

        allowed, retry_after = limiter.is_allowed(key)
        if not allowed:
            body = ApiResponse(
                success=False,
                code=TooManyRequestsError.code,
                message="Rate limit exceeded. Please try again later.",
                data={"retry_after": retry_after},
            )
            response = JSONResponse(
                status_code=TooManyRequestsError.status_code,
                content=body.model_dump(mode="json", exclude_none=True),
            )
            response.headers["Retry-After"] = str(retry_after)
            return response

        return await call_next(request)

    @staticmethod
    def _parse_limit(spec: str) -> tuple[int, int]:
        """Parse a limit spec like ``100/minute`` into ``(limit, window_seconds)``."""
        count_str, unit = spec.split("/")
        count = int(count_str.strip())
        unit = unit.strip().lower()
        multipliers = {
            "second": 1,
            "seconds": 1,
            "minute": 60,
            "minutes": 60,
            "hour": 3600,
            "hours": 3600,
            "day": 86400,
            "days": 86400,
        }
        window = multipliers.get(unit, 60)
        return count, window

    @staticmethod
    def _client_ip(request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        client = request.client
        return client.host if client else "unknown"
