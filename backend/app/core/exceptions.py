"""Platform-level exception hierarchy.

All domain exceptions should inherit from ``PlatformError`` (or one of its
concrete subclasses) so that the global exception handler can produce a
consistent API response without per-endpoint ``try/except`` blocks.
"""

from __future__ import annotations


class PlatformError(Exception):
    """Base class for every exception the platform can translate into an HTTP
    response.

    Attributes:
        code: A stable, machine-readable identifier (e.g. ``"not_found"``).
        message: A human-readable description shown to the caller.
        status_code: The HTTP status code that should be returned.
        detail: Arbitrary extra data for debugging (omitted in production).
    """

    code: str = "platform_error"
    status_code: int = 500

    def __init__(
        self,
        message: str | None = None,
        *,
        detail: dict[str, object] | None = None,
    ) -> None:
        self.message = message or self.code.replace("_", " ").title()
        self.detail = detail
        super().__init__(self.message)

    def to_dict(self, *, include_detail: bool = False) -> dict[str, object]:
        """Serialize the exception to a dictionary suitable for JSON encoding."""
        payload: dict[str, object] = {
            "code": self.code,
            "message": self.message,
        }
        if include_detail and self.detail is not None:
            payload["detail"] = self.detail
        return payload


# ---------------------------------------------------------------------------
# 4xx client errors
# ---------------------------------------------------------------------------


class BadRequestError(PlatformError):
    """The request payload is malformed or violates a syntactic constraint."""

    code = "bad_request"
    status_code = 400


class UnauthorizedError(PlatformError):
    """Authentication is required but missing or invalid."""

    code = "unauthorized"
    status_code = 401


class ForbiddenError(PlatformError):
    """The caller is authenticated but lacks permission for this operation."""

    code = "forbidden"
    status_code = 403


class NotFoundError(PlatformError):
    """The requested entity does not exist."""

    code = "not_found"
    status_code = 404


class ConflictError(PlatformError):
    """The request conflicts with the current state of the server
    (e.g. a duplicate unique key).
    """

    code = "conflict"
    status_code = 409


class UnprocessableEntityError(PlatformError):
    """The payload is syntactically valid but semantically invalid
    (e.g. a validation error in a specific field).
    """

    code = "unprocessable_entity"
    status_code = 422


class TooManyRequestsError(PlatformError):
    """The caller has exceeded a rate limit."""

    code = "too_many_requests"
    status_code = 429


# ---------------------------------------------------------------------------
# 5xx server errors
# ---------------------------------------------------------------------------


class InternalServerError(PlatformError):
    """An unexpected server-side error."""

    code = "internal_server_error"
    status_code = 500


class ServiceUnavailableError(PlatformError):
    """A downstream dependency is temporarily unavailable."""

    code = "service_unavailable"
    status_code = 503
