import asyncio

from fastapi.testclient import TestClient

from app.core.db import AsyncSessionLocal
from app.main import app
from app.services.system.seed import BOOTSTRAP_ADMIN_ID, ensure_bootstrap_admin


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
