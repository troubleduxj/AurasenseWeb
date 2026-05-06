from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import BadRequestError, ServiceUnavailableError, UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.models.system.user import SystemUser
from app.repositories.system.auth import get_user_by_email, get_user_by_username
from app.schemas.system.auth import CurrentUserRead, LoginResponse, SsoAuthorizationResponse
from app.services.system.operations import get_public_sso_provider, record_audit_log
from app.services.system.sessions import build_session_token_claims, create_user_session, get_runtime_config_int

SSO_CONFIG_KEY = "auth.sso.settings"


def _urlsafe_b64encode(payload: bytes) -> str:
    return base64.urlsafe_b64encode(payload).decode("utf-8").rstrip("=")


def _urlsafe_b64decode(value: str) -> bytes:
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode(f"{value}{padding}")


def _sign_state(payload_text: str) -> str:
    signature = hmac.new(
        settings.auth_secret_key.encode("utf-8"),
        payload_text.encode("utf-8"),
        hashlib.sha256,
    ).digest()
    return _urlsafe_b64encode(signature)


def build_sso_state(*, redirect_path: str) -> str:
    issued_at = datetime.now(timezone.utc)
    payload = {
        "nonce": secrets.token_urlsafe(18),
        "redirect": redirect_path,
        "issued_at": issued_at.isoformat(),
        "expires_at": (issued_at + timedelta(seconds=max(60, settings.sso_state_ttl_seconds))).isoformat(),
    }
    payload_text = json.dumps(payload, separators=(",", ":"), sort_keys=True)
    encoded_payload = _urlsafe_b64encode(payload_text.encode("utf-8"))
    signature = _sign_state(encoded_payload)
    return f"{encoded_payload}.{signature}"


def parse_sso_state(state: str) -> dict[str, str]:
    try:
        encoded_payload, signature = state.split(".", 1)
    except ValueError as error:
        raise UnauthorizedError("Invalid SSO state") from error

    expected_signature = _sign_state(encoded_payload)
    if not hmac.compare_digest(signature, expected_signature):
        raise UnauthorizedError("Invalid SSO state")

    try:
        payload = json.loads(_urlsafe_b64decode(encoded_payload).decode("utf-8"))
    except (ValueError, json.JSONDecodeError) as error:
        raise UnauthorizedError("Invalid SSO state") from error

    expires_at = payload.get("expires_at")
    redirect_path = payload.get("redirect")
    if not isinstance(expires_at, str) or not isinstance(redirect_path, str):
        raise UnauthorizedError("Invalid SSO state")

    try:
        expires_at_dt = datetime.fromisoformat(expires_at)
    except ValueError as error:
        raise UnauthorizedError("Invalid SSO state") from error

    if expires_at_dt <= datetime.now(timezone.utc):
        raise UnauthorizedError("SSO state expired")

    return {"redirect": redirect_path}


async def get_sso_settings(session: AsyncSession) -> dict[str, str | bool]:
    provider = await get_public_sso_provider(session)
    config_entry = await get_runtime_sso_payload(session)

    return {
        "enabled": provider.enabled,
        "provider": provider.provider,
        "display_name": provider.display_name,
        "authorization_endpoint": _resolve_string(config_entry.get("authorization_endpoint"), settings.sso_authorization_endpoint),
        "token_endpoint": _resolve_string(config_entry.get("token_endpoint"), settings.sso_token_endpoint),
        "userinfo_endpoint": _resolve_string(config_entry.get("userinfo_endpoint"), settings.sso_userinfo_endpoint),
        "client_id": _resolve_string(config_entry.get("client_id"), settings.sso_client_id),
        "client_secret": _resolve_string(config_entry.get("client_secret"), settings.sso_client_secret),
        "scope": _resolve_string(config_entry.get("scope"), settings.sso_scope),
        "redirect_uri": _resolve_string(config_entry.get("redirect_uri"), settings.sso_redirect_uri),
        "username_claim": _resolve_string(config_entry.get("username_claim"), settings.sso_username_claim),
        "email_claim": _resolve_string(config_entry.get("email_claim"), settings.sso_email_claim),
    }


async def get_runtime_sso_payload(session: AsyncSession) -> dict[str, object]:
    from app.repositories.system import operations as operations_repository

    sso_entry = await operations_repository.get_config_by_key(session, SSO_CONFIG_KEY)
    if sso_entry is None or not sso_entry.enabled or not sso_entry.value.strip():
        return {}

    try:
        parsed = json.loads(sso_entry.value)
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _resolve_string(value: object, fallback: str) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return fallback


def _normalize_redirect_path(redirect_path: str | None) -> str:
    if isinstance(redirect_path, str) and redirect_path.startswith("/"):
        return redirect_path
    return "/"


async def build_sso_authorization(
    session: AsyncSession,
    *,
    redirect_path: str | None = None,
) -> SsoAuthorizationResponse:
    sso_settings = await get_sso_settings(session)
    if not sso_settings["enabled"]:
        raise BadRequestError("Single sign-on is not enabled")

    authorization_endpoint = str(sso_settings["authorization_endpoint"])
    client_id = str(sso_settings["client_id"])
    redirect_uri = str(sso_settings["redirect_uri"])
    if not authorization_endpoint or not client_id or not redirect_uri:
        raise ServiceUnavailableError("SSO is enabled but not fully configured")

    state = build_sso_state(redirect_path=_normalize_redirect_path(redirect_path))
    query = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": str(sso_settings["scope"]),
            "state": state,
        }
    )
    return SsoAuthorizationResponse(authorization_url=f"{authorization_endpoint}?{query}")


async def issue_login_response_for_user(
    session: AsyncSession,
    user: SystemUser,
    *,
    ip_address: str | None = None,
    user_agent: str | None = None,
    audit_detail: dict[str, object] | None = None,
    login_method: str = "password",
) -> LoginResponse:
    user.last_login_at = datetime.now(timezone.utc)
    timeout_hours = await get_runtime_config_int(
        session,
        key="security.session_timeout_hours",
        default=max(1, settings.auth_access_token_expire_minutes // 60),
        minimum=1,
    )
    expires_in = timeout_hours * 60 * 60
    active_session = await create_user_session(
        session,
        user=user,
        expires_in_seconds=expires_in,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    token_jti, token_payload = build_session_token_claims(
        user_id=user.id,
        session_id=active_session.id,
        expires_in_seconds=expires_in,
    )
    active_session.token_jti = token_jti
    await record_audit_log(
        session,
        actor=user,
        module="auth",
        action="login",
        status="success",
        target_type="session",
        target_id=str(active_session.id),
        target_name=active_session.session_key,
        ip_address=ip_address,
        message="User signed in successfully.",
        detail={
            "last_login_at": user.last_login_at.isoformat(),
            "session_key": active_session.session_key,
            "user_agent": user_agent,
            "login_method": login_method,
            **(audit_detail or {}),
        },
    )
    await session.commit()
    await session.refresh(user)

    token, expires_in = create_access_token(token_payload)
    return LoginResponse(
        access_token=token,
        expires_in=expires_in,
        user=CurrentUserRead.model_validate(user).model_copy(
            update={"current_session_id": active_session.id},
        ),
    )


async def authenticate_user(
    session: AsyncSession,
    username: str,
    password: str,
    *,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> LoginResponse | None:
    user = await get_user_by_username(session, username)
    if user is None or not user.is_active:
        await record_audit_log(
            session,
            actor_username=username,
            module="auth",
            action="login",
            status="failed",
            target_type="session",
            target_name=username,
            ip_address=ip_address,
            message="Login failed due to invalid username or inactive account.",
            detail={"reason": "invalid_username_or_inactive"},
        )
        await session.commit()
        return None

    if not verify_password(password, user.password_hash):
        await record_audit_log(
            session,
            actor=user,
            module="auth",
            action="login",
            status="failed",
            target_type="session",
            target_id=str(user.id),
            target_name=user.username,
            ip_address=ip_address,
            message="Login failed due to invalid password.",
            detail={"reason": "invalid_password"},
        )
        await session.commit()
        return None

    return await issue_login_response_for_user(
        session,
        user=user,
        ip_address=ip_address,
        user_agent=user_agent,
        login_method="password",
    )


async def authenticate_sso_code(
    session: AsyncSession,
    *,
    code: str,
    state: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[LoginResponse, str]:
    redirect_path = parse_sso_state(state)["redirect"]
    sso_settings = await get_sso_settings(session)
    if not sso_settings["enabled"]:
        raise BadRequestError("Single sign-on is not enabled")

    token_endpoint = str(sso_settings["token_endpoint"])
    userinfo_endpoint = str(sso_settings["userinfo_endpoint"])
    client_id = str(sso_settings["client_id"])
    client_secret = str(sso_settings["client_secret"])
    redirect_uri = str(sso_settings["redirect_uri"])
    username_claim = str(sso_settings["username_claim"])
    email_claim = str(sso_settings["email_claim"])
    if not token_endpoint or not userinfo_endpoint or not client_id or not redirect_uri:
        raise ServiceUnavailableError("SSO is enabled but not fully configured")

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            token_response = await client.post(
                token_endpoint,
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": redirect_uri,
                    "client_id": client_id,
                    "client_secret": client_secret,
                },
                headers={"Accept": "application/json"},
            )
            token_response.raise_for_status()
            token_payload = token_response.json()

            access_token = token_payload.get("access_token")
            if not isinstance(access_token, str) or not access_token:
                raise UnauthorizedError("Failed to retrieve SSO access token")

            userinfo_response = await client.get(
                userinfo_endpoint,
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/json",
                },
            )
            userinfo_response.raise_for_status()
            userinfo_payload = userinfo_response.json()
    except httpx.HTTPStatusError as error:
        raise UnauthorizedError("Single sign-on authentication failed") from error
    except httpx.HTTPError as error:
        raise ServiceUnavailableError("Single sign-on provider is unavailable") from error

    if not isinstance(userinfo_payload, dict):
        raise UnauthorizedError("Single sign-on user information is invalid")

    username = userinfo_payload.get(username_claim)
    email = userinfo_payload.get(email_claim)

    user = None
    if isinstance(username, str) and username.strip():
        user = await get_user_by_username(session, username.strip())
    if user is None and isinstance(email, str) and email.strip():
        user = await get_user_by_email(session, email.strip())

    if user is None or not user.is_active:
        await record_audit_log(
            session,
            actor_username=str(username).strip() if isinstance(username, str) else None,
            module="auth",
            action="sso_login",
            status="failed",
            target_type="session",
            target_name=str(username or email or "sso-user"),
            ip_address=ip_address,
            message="Single sign-on failed because no matching active local user was found.",
            detail={
                "reason": "local_user_not_found",
                "username_claim": username_claim,
                "email_claim": email_claim,
            },
        )
        await session.commit()
        raise UnauthorizedError("No active local account is bound to this SSO identity")

    result = await issue_login_response_for_user(
        session,
        user,
        ip_address=ip_address,
        user_agent=user_agent,
        login_method="sso",
        audit_detail={
            "sso_provider": sso_settings["provider"],
            "sso_username": str(username).strip() if isinstance(username, str) else None,
            "sso_email": str(email).strip() if isinstance(email, str) else None,
        },
    )
    return result, redirect_path


def build_current_user_read(user: SystemUser, *, current_session_id=None) -> CurrentUserRead:
    return CurrentUserRead.model_validate(user).model_copy(
        update={"current_session_id": current_session_id},
    )
