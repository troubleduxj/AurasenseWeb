"""Unit tests for the global exception handler infrastructure.

Covers:
* PlatformError hierarchy serialisation
* Legacy exception mapping (SystemConflictError → ConflictError, etc.)
* Handler registration on the FastAPI app
* RequestValidationError (422) envelope shape
* StarletteHTTPException envelope shape
* Catch-all handler for unexpected exceptions
"""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.testclient import TestClient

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
from app.core.handlers import (
    _map_legacy_exception,
    catchall_exception_handler,
    http_exception_handler,
    platform_error_handler,
    register_exception_handlers,
    validation_error_handler,
)
from app.core.response import ApiResponse
from app.main import create_app


# ---------------------------------------------------------------------------
# Exception hierarchy tests
# ---------------------------------------------------------------------------


def test_platform_error_to_dict_defaults() -> None:
    exc = PlatformError("Something went wrong")
    d = exc.to_dict()
    assert d["code"] == "platform_error"
    assert d["message"] == "Something went wrong"
    assert "detail" not in d


def test_platform_error_to_dict_with_detail() -> None:
    exc = NotFoundError("User not found", detail={"user_id": "123"})
    d = exc.to_dict(include_detail=True)
    assert d["code"] == "not_found"
    assert d["message"] == "User not found"
    assert d["detail"] == {"user_id": "123"}


def test_all_4xx_errors_have_correct_status() -> None:
    assert BadRequestError("").status_code == 400
    assert UnauthorizedError("").status_code == 401
    assert ForbiddenError("").status_code == 403
    assert NotFoundError("").status_code == 404
    assert ConflictError("").status_code == 409
    assert UnprocessableEntityError("").status_code == 422


def test_all_5xx_errors_have_correct_status() -> None:
    assert InternalServerError("").status_code == 500


# ---------------------------------------------------------------------------
# Legacy exception mapping
# ---------------------------------------------------------------------------


def test_legacy_system_conflict_maps_to_conflict() -> None:
    from app.services.system.exceptions import SystemConflictError

    legacy = SystemConflictError("Username already exists")
    mapped = _map_legacy_exception(legacy)
    assert isinstance(mapped, ConflictError)
    assert mapped.message == "Username already exists"


def test_legacy_system_not_found_maps_to_not_found() -> None:
    from app.services.system.exceptions import SystemNotFoundError

    legacy = SystemNotFoundError("Role does not exist")
    mapped = _map_legacy_exception(legacy)
    assert isinstance(mapped, NotFoundError)
    assert mapped.message == "Role does not exist"


def test_legacy_monitor_conflict_maps_to_conflict() -> None:
    from app.services.monitor.exceptions import MonitorConflictError

    legacy = MonitorConflictError("Device code duplicate")
    mapped = _map_legacy_exception(legacy)
    assert isinstance(mapped, ConflictError)


def test_legacy_monitor_not_found_maps_to_not_found() -> None:
    from app.services.monitor.exceptions import MonitorNotFoundError

    legacy = MonitorNotFoundError("Device missing")
    mapped = _map_legacy_exception(legacy)
    assert isinstance(mapped, NotFoundError)


def test_unknown_exception_maps_to_internal_server_error() -> None:
    mapped = _map_legacy_exception(RuntimeError("Boom"))
    assert isinstance(mapped, InternalServerError)


# ---------------------------------------------------------------------------
# Handler response shape tests (async)
# ---------------------------------------------------------------------------


@pytest.mark.anyio
async def test_platform_error_handler_returns_correct_envelope() -> None:
    exc = NotFoundError("Entity missing")
    response = await platform_error_handler(None, exc)  # type: ignore[arg-type]
    assert response.status_code == 404
    body = response.body
    assert body is not None
    payload = ApiResponse.model_validate_json(body)
    assert payload.success is False
    assert payload.code == "not_found"
    assert payload.message == "Entity missing"


@pytest.mark.anyio
async def test_validation_error_handler_flattenes_errors() -> None:
    exc = RequestValidationError(
        errors=[
            {"loc": ("body", "username"), "msg": "Field required", "type": "missing"},
            {"loc": ("query", "page"), "msg": "Must be >= 1", "type": "value_error"},
        ]
    )
    response = await validation_error_handler(None, exc)  # type: ignore[arg-type]
    assert response.status_code == 422
    payload = ApiResponse.model_validate_json(response.body)
    assert payload.code == "unprocessable_entity"
    assert payload.data is not None
    errors = payload.data.get("errors", [])
    assert len(errors) == 2
    assert errors[0]["field"] == "body.username"
    assert errors[1]["field"] == "query.page"


@pytest.mark.anyio
async def test_http_exception_handler_preserves_detail() -> None:
    exc = StarletteHTTPException(status_code=404, detail="Custom not found")
    response = await http_exception_handler(None, exc)  # type: ignore[arg-type]
    assert response.status_code == 404
    payload = ApiResponse.model_validate_json(response.body)
    assert payload.code == "not_found"
    assert payload.message == "Custom not found"


@pytest.mark.anyio
async def test_catchall_handler_maps_legacy_exceptions() -> None:
    from app.services.system.exceptions import SystemConflictError

    legacy = SystemConflictError("Duplicate key")
    response = await catchall_exception_handler(None, legacy)  # type: ignore[arg-type]
    assert response.status_code == 409
    payload = ApiResponse.model_validate_json(response.body)
    assert payload.code == "conflict"


@pytest.mark.anyio
async def test_catchall_handler_returns_500_for_unexpected() -> None:
    response = await catchall_exception_handler(None, RuntimeError("Boom"))  # type: ignore[arg-type]
    assert response.status_code == 500
    payload = ApiResponse.model_validate_json(response.body)
    assert payload.code == "internal_server_error"


# ---------------------------------------------------------------------------
# Integration tests via TestClient
# ---------------------------------------------------------------------------


def test_not_found_endpoint_returns_envelope() -> None:
    """Hit a non-existent path and verify the 404 is wrapped."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/non-existent")
    assert response.status_code == 404
    payload = response.json()
    assert payload["success"] is False
    assert "code" in payload
    assert "message" in payload


def test_auth_endpoint_rejects_invalid_credentials() -> None:
    """Login with wrong password should return 401 envelope."""
    app = create_app()
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "wrong"},
        )
    assert response.status_code == 401
    payload = response.json()
    assert payload["success"] is False
    assert payload["code"] == "unauthorized"


def test_protected_endpoint_requires_auth() -> None:
    """A protected endpoint without token should return 401 envelope."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/devices")
    assert response.status_code == 401
    payload = response.json()
    assert payload["success"] is False
    assert payload["code"] == "unauthorized"


def test_request_id_header_is_propagated() -> None:
    """X-Request-ID header should be present in every response."""
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert "X-Request-ID" in response.headers
    assert len(response.headers["X-Request-ID"]) > 0


def test_rate_limit_returns_429_envelope() -> None:
    """Exceeding the auth rate limit should return a structured 429."""
    import os
    from unittest.mock import patch

    from app.core.config import get_settings

    # conftest.py relaxes RATE_LIMIT_AUTH to 100/minute; temporarily
    # restore the strict default so this test can actually hit the limit.
    with patch.dict(os.environ, {"RATE_LIMIT_AUTH": "5/minute"}):
        get_settings.cache_clear()
        try:
            app = create_app()
            last_response = None
            with TestClient(app) as client:
                # Auth endpoint limit is 5/minute; fire 6 requests quickly.
                for _ in range(6):
                    last_response = client.post(
                        "/api/v1/auth/login",
                        json={"username": "admin", "password": "x"},
                    )
            # At least one request should be rate-limited.
            assert last_response is not None
            assert last_response.status_code == 429
            payload = last_response.json()
            assert payload["success"] is False
            assert payload["code"] == "too_many_requests"
            assert "Retry-After" in last_response.headers
        finally:
            get_settings.cache_clear()
