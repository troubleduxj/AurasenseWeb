"""Tests for plugin runtime state and lifecycle management (P2-03)."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import create_app
from app.models.system.plugin_state import PlatformPluginState

app = create_app()


def _login_admin(client: TestClient) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestPluginStateEndpoints:
    def test_list_plugins_includes_state(self) -> None:
        with TestClient(app) as client:
            headers = _login_admin(client)
            response = client.get("/api/v1/system/plugins", headers=headers)
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
            assert any("enabled" in p for p in data)
            assert any("migration_version" in p for p in data)

    def test_disable_and_enable_plugin(self) -> None:
        with TestClient(app) as client:
            headers = _login_admin(client)

            # Disable monitor plugin
            resp = client.post(
                "/api/v1/system/plugins/monitor/disable",
                headers=headers,
            )
            assert resp.status_code == 200
            assert resp.json()["enabled"] is False

            # Enable monitor plugin
            resp = client.post(
                "/api/v1/system/plugins/monitor/enable",
                headers=headers,
            )
            assert resp.status_code == 200
            assert resp.json()["enabled"] is True

    def test_migrate_plugin(self) -> None:
        with TestClient(app) as client:
            headers = _login_admin(client)
            resp = client.post(
                "/api/v1/system/plugins/monitor/migrate",
                headers=headers,
            )
            assert resp.status_code == 200
            # MonitorPlugin does not implement migrate, so it should still return ok
            assert resp.json()["result"] == "ok"

    def test_migrate_unknown_plugin(self) -> None:
        with TestClient(app) as client:
            headers = _login_admin(client)
            resp = client.post(
                "/api/v1/system/plugins/unknown/migrate",
                headers=headers,
            )
            assert resp.status_code == 200
            assert "error" in resp.json()
