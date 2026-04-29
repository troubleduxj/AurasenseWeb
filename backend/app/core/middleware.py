"""ASGI middleware collection.

* ``RequestIdMiddleware`` – injects / propagates ``X-Request-ID``.
* ``RequestLogMiddleware`` – logs every request with timing and status.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Awaitable, Callable
from typing import Any

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import request_id_ctx, set_request_id


# ---------------------------------------------------------------------------
# Request-ID middleware (B-07)
# ---------------------------------------------------------------------------


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Ensure every request carries a unique ``X-Request-ID`` header.

    If the client already sent an ``X-Request-ID`` it is preserved and
    propagated.  Otherwise a new UUID4 is generated.  The value is stored in
    a context variable so that loggers and downstream calls can access it
    without threading the request object through every layer.
    """

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
        set_request_id(request_id)

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response


# ---------------------------------------------------------------------------
# Request logging middleware (B-05)
# ---------------------------------------------------------------------------


class RequestLogMiddleware(BaseHTTPMiddleware):
    """Log every HTTP request with method, path, status, duration and request id.

    Errors (status >= 400) are logged at ``WARNING`` level; everything else at
    ``INFO``.  The log line includes the request id so that a single request
    can be traced through all backend logs.
    """

    def __init__(
        self,
        app: Any,
        *,
        exclude_paths: set[str] | None = None,
    ) -> None:
        super().__init__(app)
        self.exclude_paths = exclude_paths or {"/health", "/metrics"}
        self.logger = __import__("logging").getLogger("http.access")

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        if request.url.path in self.exclude_paths:
            return await call_next(request)

        start = time.perf_counter()
        response = await call_next(request)
        duration_ms = (time.perf_counter() - start) * 1000

        request_id = request_id_ctx.get() or "-"
        status = response.status_code
        level = "WARNING" if status >= 400 else "INFO"

        extra = {
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "query": str(request.query_params),
            "status": status,
            "duration_ms": round(duration_ms, 2),
            "client_ip": self._client_ip(request),
            "user_agent": request.headers.get("user-agent", ""),
        }

        self.logger.log(
            __import__("logging").getLevelName(level),
            "%(method)s %(path)s %(status)d %(duration_ms).2fms",
            extra,
        )
        return response

    @staticmethod
    def _client_ip(request: Request) -> str:
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        client = request.client
        return client.host if client else "-"


# ---------------------------------------------------------------------------
# Registration helper
# ---------------------------------------------------------------------------


def register_middleware(app: Any) -> None:
    """Attach all custom middleware to a FastAPI / Starlette application.

    Order matters: ``RequestIdMiddleware`` must run *before*
    ``RequestLogMiddleware`` so that the log line already contains the id.
    Rate limiting is added last so that it sees the request first.
    Prometheus metrics are added first (outermost) to capture all requests.
    """
    from app.core.rate_limit import RateLimitMiddleware
    from app.core.metrics import PrometheusMiddleware

    app.add_middleware(PrometheusMiddleware)
    app.add_middleware(RequestIdMiddleware)
    app.add_middleware(RequestLogMiddleware)
    app.add_middleware(RateLimitMiddleware)
