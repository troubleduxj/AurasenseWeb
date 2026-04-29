"""Structured logging configuration with request-id context support.

Production environments emit single-line JSON.  Development environments
emit human-readable coloured text.
"""

from __future__ import annotations

import logging
import sys
from contextvars import ContextVar
from typing import Any

# Context variable that carries the current request id across async boundaries.
request_id_ctx: ContextVar[str | None] = ContextVar("request_id", default=None)


class _RequestIdFilter(logging.Filter):
    """Inject ``request_id`` into every log record from the context var."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get() or "-"  # type: ignore[attr-defined]
        return True


def configure_logging() -> None:
    """Configure root logger handlers and formatters.

    The output format is chosen based on ``settings.app_env``:

    * ``dev``  → coloured text (``%(asctime)s | %(levelname)s | %(name)s | %(request_id)s | %(message)s``)
    * ``prod`` → JSON lines (``{"timestamp": "...", "level": "...", "logger": "...", "request_id": "...", "message": "..."}``)
    """
    from app.core.config import settings

    # Remove any existing handlers so that repeated calls are idempotent.
    root = logging.getLogger()
    root.handlers.clear()

    is_prod = settings.app_env.lower() in ("prod", "production", "staging", "stg")

    if is_prod:
        formatter: logging.Formatter = _JsonFormatter()
    else:
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(request_id)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    handler.addFilter(_RequestIdFilter())

    root.addHandler(handler)
    root.setLevel(logging.INFO if is_prod else logging.DEBUG)


class _JsonFormatter(logging.Formatter):
    """Emit log records as single-line JSON objects."""

    def format(self, record: logging.LogRecord) -> str:
        import json

        payload: dict[str, Any] = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "request_id": getattr(record, "request_id", None) or "-",
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        # Merge any extra fields the caller may have supplied.
        for key, value in record.__dict__.items():
            if key not in payload and not key.startswith("_"):
                payload[key] = value
        return json.dumps(payload, default=str, ensure_ascii=False)


def set_request_id(request_id: str | None) -> None:
    """Set the request id for the current async context."""
    request_id_ctx.set(request_id)
