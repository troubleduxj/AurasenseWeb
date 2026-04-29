"""Standardised API response envelope.

Every successful endpoint should return an ``ApiResponse[T]`` so that clients
can rely on a single, predictable envelope shape regardless of the underlying
data type.
"""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Uniform envelope for every API response.

    Attributes:
        success: ``True`` for 2xx responses, ``False`` otherwise.
        code: A stable machine-readable identifier (e.g. ``"ok"`` or
            ``"not_found"``).
        message: Human-readable description.  For errors it should explain
            *what* went wrong; for successes it can be empty or a generic
            confirmation.
        data: The actual payload.  ``None`` for responses that only need to
            signal success/failure.
    """

    success: bool = Field(..., description="Whether the request succeeded")
    code: str = Field(..., description="Machine-readable response code")
    message: str = Field(default="", description="Human-readable description")
    data: T | None = Field(default=None, description="Response payload")

    model_config = {"arbitrary_types_allowed": True}


# ---------------------------------------------------------------------------
# Convenience constructors
# ---------------------------------------------------------------------------


def success_response(
    data: T | None = None,
    *,
    code: str = "ok",
    message: str = "",
) -> ApiResponse[T]:
    """Build a success envelope."""
    return ApiResponse(success=True, code=code, message=message, data=data)


def error_response(
    code: str,
    message: str,
    *,
    detail: dict[str, Any] | None = None,
) -> ApiResponse[Any]:
    """Build an error envelope.

    ``detail`` is attached to the response but is **not** typed into the
    generic payload so that callers do not have to specialise on it.
    """
    payload: dict[str, Any] = {"success": False, "code": code, "message": message}
    if detail is not None:
        payload["data"] = detail
    return ApiResponse.model_validate(payload)
