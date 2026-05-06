import asyncio
import json
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs, urlparse

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.core.exceptions import UnauthorizedError
from app.main import app
from app.models.system.config_entry import SystemConfigEntry
from app.services.system.auth import (
    authenticate_sso_code,
    build_sso_authorization,
    build_sso_state,
)
from app.services.system.seed import (
    BOOTSTRAP_ADMIN_ID,
    ensure_bootstrap_admin,
    ensure_system_foundation,
)

SSO_CONFIG_KEY = "auth.sso.settings"


async def _set_sso_settings(
    *,
    enabled: bool,
    client_id: str = "aurasense-web",
    client_secret: str = "secret-value",
    authorization_endpoint: str = "https://sso.example.com/oauth2/authorize",
    token_endpoint: str = "https://sso.example.com/oauth2/token",
    userinfo_endpoint: str = "https://sso.example.com/oauth2/userinfo",
) -> None:
    async with AsyncSessionLocal() as session:
        await ensure_system_foundation(session)
        entry = await session.scalar(
            select(SystemConfigEntry).where(SystemConfigEntry.key == SSO_CONFIG_KEY)
        )
        assert entry is not None
        entry.value = json.dumps(
            {
                "enabled": enabled,
                "provider": "oidc",
                "display_name": "企业单点登录",
                "authorization_endpoint": authorization_endpoint,
                "token_endpoint": token_endpoint,
                "userinfo_endpoint": userinfo_endpoint,
                "client_id": client_id,
                "client_secret": client_secret,
                "scope": "openid profile email",
                "redirect_uri": "http://localhost:3100/api/v1/auth/sso/callback",
                "username_claim": "preferred_username",
                "email_claim": "email",
            }
        )
        await session.commit()


class _FakeHttpxResponse:
    def __init__(self, payload: dict[str, object], *, status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code

    def json(self) -> dict[str, object]:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            request = httpx.Request("GET", "https://sso.example.com/mock")
            response = httpx.Response(self.status_code, request=request)
            raise httpx.HTTPStatusError(
                "mock response error",
                request=request,
                response=response,
            )


class _FakeAsyncClient:
    token_payload: dict[str, object] = {"access_token": "provider-access-token"}
    userinfo_payload: dict[str, object] = {
        "preferred_username": "admin",
        "email": "admin@example.com",
    }

    def __init__(self, *args, **kwargs) -> None:
        pass

    async def __aenter__(self) -> "_FakeAsyncClient":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False

    async def post(self, *args, **kwargs) -> _FakeHttpxResponse:
        return _FakeHttpxResponse(self.token_payload)

    async def get(self, *args, **kwargs) -> _FakeHttpxResponse:
        return _FakeHttpxResponse(self.userinfo_payload)


def test_login_endpoint_returns_token_and_user() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["token_type"] == "bearer"
    assert payload["access_token"]
    assert payload["user"]["username"] == "admin"
    assert payload["user"]["is_superuser"] is True


def test_login_endpoint_rejects_invalid_password() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "wrong-password"},
        )

    assert response.status_code == 401
    assert response.json()["message"] == "Invalid username or password"


def test_current_user_endpoint_requires_valid_token(
    auth_headers: dict[str, str],
) -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/auth/me", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert payload["username"] == "admin"
    assert payload["display_name"] == "System Administrator"


def test_monitor_endpoint_requires_authentication() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/devices")

    assert response.status_code == 401
    assert response.json()["message"] == "Authentication required"


def test_ensure_bootstrap_admin_returns_existing_user() -> None:
    async def scenario() -> tuple[str, str, str]:
        async with AsyncSessionLocal() as session:
            created_user = await ensure_bootstrap_admin(session)
            existing_user = await ensure_bootstrap_admin(session)
            return str(created_user.id), str(existing_user.id), existing_user.username

    created_id, existing_id, username = asyncio.run(scenario())

    assert created_id == str(BOOTSTRAP_ADMIN_ID)
    assert existing_id == created_id
    assert username == "admin"


def test_sso_authorize_rejects_when_disabled() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/auth/sso/authorize")

    assert response.status_code == 400
    assert response.json()["message"] == "Single sign-on is not enabled"


def test_sso_authorize_returns_authorization_url() -> None:
    async def scenario() -> str:
        await _set_sso_settings(enabled=True)
        async with AsyncSessionLocal() as session:
            result = await build_sso_authorization(session, redirect_path="/system/user")
            return result.authorization_url

    authorization_url = asyncio.run(scenario())
    parsed = urlparse(authorization_url)
    query = parse_qs(parsed.query)
    assert parsed.scheme == "https"
    assert parsed.netloc == "sso.example.com"
    assert query["client_id"] == ["aurasense-web"]
    assert query["redirect_uri"] == ["http://localhost:3100/api/v1/auth/sso/callback"]
    assert query["response_type"] == ["code"]
    assert query["scope"] == ["openid profile email"]
    assert "state" in query


def test_sso_callback_redirects_with_platform_token() -> None:
    async def scenario() -> tuple[str, int, str]:
        await _set_sso_settings(enabled=True)
        state = build_sso_state(redirect_path="/system/user")
        async with AsyncSessionLocal() as session:
            with patch("app.services.system.auth.httpx.AsyncClient", _FakeAsyncClient):
                result, redirect_path = await authenticate_sso_code(
                    session,
                    code="oidc-auth-code",
                    state=state,
                )
        return result.access_token, result.expires_in, redirect_path

    access_token, expires_in, redirect_path = asyncio.run(scenario())
    assert redirect_path == "/system/user"
    assert access_token
    assert expires_in > 0


def test_sso_callback_redirects_with_error_when_no_local_user_matches() -> None:
    fake_client = type(
        "NoMatchFakeAsyncClient",
        (_FakeAsyncClient,),
        {
            "userinfo_payload": {
                "preferred_username": "missing-user",
                "email": "missing@example.com",
            }
        },
    )

    async def scenario() -> None:
        await _set_sso_settings(enabled=True)
        state = build_sso_state(redirect_path="/system/user")
        async with AsyncSessionLocal() as session:
            with patch("app.services.system.auth.httpx.AsyncClient", fake_client):
                await authenticate_sso_code(
                    session,
                    code="oidc-auth-code",
                    state=state,
                )

    try:
        asyncio.run(scenario())
        assert False, "Expected SSO authentication to fail for an unmapped user"
    except UnauthorizedError as error:
        assert error.message == "No active local account is bound to this SSO identity"
