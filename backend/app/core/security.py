from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_db_session
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.repositories.system.access import list_accessible_menus
from app.repositories.system.auth import get_user_by_id
from app.repositories.system.sessions import get_session_by_id


bearer_scheme = HTTPBearer(auto_error=False)


def _base64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("utf-8")


def _base64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        settings.auth_password_iterations,
    )
    return (
        f"pbkdf2_sha256${settings.auth_password_iterations}"
        f"${_base64url_encode(salt)}${_base64url_encode(digest)}"
    )


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = stored_hash.split(
            "$", maxsplit=3
        )
    except ValueError:
        return False

    if algorithm != "pbkdf2_sha256":
        return False

    iterations = int(iterations_text)
    salt = _base64url_decode(salt_text)
    expected_digest = _base64url_decode(digest_text)
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def create_access_token(payload: dict[str, object]) -> tuple[str, int]:
    expires_in = settings.auth_access_token_expire_minutes * 60
    header = {"alg": "HS256", "typ": "JWT"}

    header_segment = _base64url_encode(
        json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"),
    )
    payload_segment = _base64url_encode(
        json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"),
    )
    signing_input = f"{header_segment}.{payload_segment}".encode("utf-8")
    signature = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    return (
        f"{header_segment}.{payload_segment}.{_base64url_encode(signature)}",
        expires_in,
    )


def decode_access_token(token: str) -> dict[str, object]:
    try:
        header_segment, payload_segment, signature_segment = token.split(
            ".", maxsplit=2
        )
    except ValueError as error:
        raise ValueError("Invalid token format") from error

    signing_input = f"{header_segment}.{payload_segment}".encode("utf-8")
    expected_signature = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()
    actual_signature = _base64url_decode(signature_segment)

    if not hmac.compare_digest(expected_signature, actual_signature):
        raise ValueError("Invalid token signature")

    payload = json.loads(_base64url_decode(payload_segment))
    expires_at = payload.get("exp")

    if not isinstance(expires_at, int):
        raise ValueError("Invalid token expiry")

    if expires_at <= int(datetime.now(timezone.utc).timestamp()):
        raise ValueError("Token expired")

    return payload


async def get_current_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_db_session),
):
    if credentials is None:
        raise UnauthorizedError("Authentication required")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = UUID(str(payload["sub"]))
        session_id = UUID(str(payload["sid"]))
        token_jti = str(payload["jti"])
    except (KeyError, ValueError) as error:
        raise UnauthorizedError("Invalid access token") from error

    active_session = await get_session_by_id(session, session_id)
    if active_session is None:
        raise UnauthorizedError("Session expired or revoked")
    now = datetime.now(timezone.utc)
    if (
        active_session.token_jti != token_jti
        or active_session.status != "active"
        or active_session.expires_at <= now
    ):
        raise UnauthorizedError("Session expired or revoked")
    active_session.last_seen_at = now
    await session.commit()
    await session.refresh(active_session)
    user = await get_user_by_id(session, user_id)
    if user is None:
        raise UnauthorizedError("User not found")

    if not user.is_active:
        raise ForbiddenError("User is disabled")

    return {"user": user, "session": active_session, "payload": payload}


async def get_current_user(auth=Depends(get_current_auth)):
    return auth["user"]


async def get_current_session(auth=Depends(get_current_auth)):
    return auth["session"]


async def ensure_user_permission(
    permission_code: str,
    user,
    session: AsyncSession,
):
    if user.is_superuser:
        return user

    menus = await list_accessible_menus(session, user)
    permissions = {
        menu.permission_code
        for menu in menus
        if menu.permission_code and menu.is_enabled
    }

    if permission_code not in permissions:
        raise ForbiddenError(f"Permission denied: {permission_code}")

    return user


def require_permission(permission_code: str):
    async def dependency(
        auth=Depends(get_current_auth),
        session: AsyncSession = Depends(get_db_session),
    ):
        user = auth["user"]
        return await ensure_user_permission(permission_code, user=user, session=session)

    return dependency
