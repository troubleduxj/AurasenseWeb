"""Global exception handlers for the FastAPI application.

All handlers convert exceptions into the standard ``ApiResponse`` envelope so
that clients never see raw Pydantic models or Python tracebacks in production.
"""

from __future__ import annotations

import traceback
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.exceptions import (
    BadRequestError,
    ConflictError,
    ForbiddenError,
    InternalServerError,
    NotFoundError,
    PlatformError,
    UnauthorizedError,
    UnprocessableEntityError,
)
from app.core.response import ApiResponse, error_response


# ---------------------------------------------------------------------------
# Mapping tables
# ---------------------------------------------------------------------------

# Domain exceptions that existed before the PlatformError hierarchy.
# They are mapped to the new hierarchy so that existing ``raise`` sites keep
# working during the migration period.
_LEGACY_EXCEPTION_MAP: dict[type[Exception], type[PlatformError]] = {
    # system domain
    Exception: InternalServerError,
}


def _map_legacy_exception(exc: Exception) -> PlatformError:
    """Translate a legacy domain exception into a ``PlatformError`` instance.

    This function is temporary and should be removed once all service modules
    have been migrated to raise ``PlatformError`` subclasses directly.
    """
    # Import legacy exceptions lazily to avoid circular imports at module load.
    try:
        from app.services.system.exceptions import (
            SystemConflictError,
            SystemNotFoundError,
        )
        from app.services.monitor.exceptions import (
            MonitorConflictError,
            MonitorNotFoundError,
        )
    except ImportError:  # pragma: no cover
        return InternalServerError(str(exc))

    _LEGACY_EXCEPTION_MAP[SystemConflictError] = ConflictError
    _LEGACY_EXCEPTION_MAP[SystemNotFoundError] = NotFoundError
    _LEGACY_EXCEPTION_MAP[MonitorConflictError] = ConflictError
    _LEGACY_EXCEPTION_MAP[MonitorNotFoundError] = NotFoundError

    mapped_cls = _LEGACY_EXCEPTION_MAP.get(type(exc))
    if mapped_cls is not None:
        return mapped_cls(str(exc))
    return InternalServerError(str(exc))


# ---------------------------------------------------------------------------
# Handlers
# ---------------------------------------------------------------------------


async def platform_error_handler(_request: Request, exc: PlatformError) -> JSONResponse:
    """Handle every ``PlatformError`` subclass."""
    body = ApiResponse(
        success=False,
        code=exc.code,
        message=exc.message,
        data=exc.detail if settings.app_debug else None,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=body.model_dump(mode="json", exclude_none=True),
    )


async def validation_error_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Handle Pydantic / FastAPI request validation errors (422)."""
    # Flatten the error list into a dict keyed by field location.
    detail: dict[str, Any] = {"errors": []}
    for error in exc.errors():
        location = ".".join(str(loc) for loc in error.get("loc", []))
        detail["errors"].append(
            {
                "field": location,
                "message": error.get("msg", ""),
                "type": error.get("type", ""),
            }
        )

    body = ApiResponse(
        success=False,
        code=UnprocessableEntityError.code,
        message="Request validation failed",
        data=detail,
    )
    return JSONResponse(
        status_code=UnprocessableEntityError.status_code,
        content=body.model_dump(mode="json", exclude_none=True),
    )


async def http_exception_handler(
    _request: Request, exc: StarletteHTTPException
) -> JSONResponse:
    """Handle native FastAPI / Starlette HTTPException.

    The exception detail is preserved but wrapped in the standard envelope.
    """
    code_map: dict[int, str] = {
        400: BadRequestError.code,
        401: UnauthorizedError.code,
        403: ForbiddenError.code,
        404: NotFoundError.code,
        409: ConflictError.code,
        422: UnprocessableEntityError.code,
        429: "too_many_requests",
        500: InternalServerError.code,
    }
    code = code_map.get(exc.status_code, f"http_{exc.status_code}")
    message = str(exc.detail) if exc.detail else code.replace("_", " ").title()

    body = ApiResponse(
        success=False,
        code=code,
        message=message,
        data=None,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=body.model_dump(mode="json", exclude_none=True),
    )


async def catchall_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
    """Last-resort handler for any unhandled exception.

    In production the traceback is omitted; in debug mode it is included under
    the ``detail`` key so that developers can diagnose issues quickly.
    """
    # First attempt: if it is a legacy domain exception, translate it.
    if not isinstance(exc, PlatformError):
        exc = _map_legacy_exception(exc)

    detail: dict[str, Any] | None = None
    if settings.app_debug:
        detail = {"traceback": traceback.format_exception(exc)}

    body = ApiResponse(
        success=False,
        code=exc.code if isinstance(exc, PlatformError) else InternalServerError.code,
        message=(
            exc.message
            if isinstance(exc, PlatformError)
            else "An unexpected error occurred"
        ),
        data=detail,
    )
    status = exc.status_code if isinstance(exc, PlatformError) else 500
    return JSONResponse(
        status_code=status,
        content=body.model_dump(mode="json", exclude_none=True),
    )


# ---------------------------------------------------------------------------
# Registration helper
# ---------------------------------------------------------------------------


def register_exception_handlers(app: Any) -> None:
    """Attach all global exception handlers to a FastAPI application."""
    app.add_exception_handler(PlatformError, platform_error_handler)
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, catchall_exception_handler)
