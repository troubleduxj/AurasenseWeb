"""Quick smoke tests for newly added system_tasks and system_api_keys routers."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app

app = create_app()


def _login_admin(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_list_tasks_endpoint() -> None:
    with TestClient(app) as client:
        headers = _login_admin(client)
        response = client.get("/api/v1/system/tasks", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)


def test_list_api_keys_endpoint() -> None:
    with TestClient(app) as client:
        headers = _login_admin(client)
        response = client.get("/api/v1/system/api-keys", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)


def test_list_plugins_endpoint() -> None:
    with TestClient(app) as client:
        headers = _login_admin(client)
        response = client.get("/api/v1/system/plugins", headers=headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)
        assert any(plugin["name"] == "monitor" for plugin in response.json())
