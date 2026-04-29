"""Integration test for auto-CRUD main chain (P1-04).

Validates that:
1. Plugin.register_admin_configs() feeds into PluginRegistry.collect_admin_configs()
2. Build router creates endpoints under /api/v1/auto
3. GET /api/v1/auto/registry returns metadata for all registered models
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.platform.plugin_registry import PluginRegistry


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(create_app()) as c:
        yield c


def test_auto_crud_registry_endpoint(client: TestClient) -> None:
    """/api/v1/auto/registry should list registered admin configs."""
    # Login to get a valid token (bootstrap admin)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert login_resp.status_code == 200, login_resp.text
    token = login_resp.json()["access_token"]

    resp = client.get(
        "/api/v1/auto/registry",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200, resp.text
    data = resp.json()
    assert isinstance(data, list)
    # Monitor plugin registers DeviceType and Datasource
    models = {item["model"] for item in data}
    assert "DeviceType" in models
    assert "Datasource" in models


def test_auto_crud_routes_exist(client: TestClient) -> None:
    """Generated CRUD routes should be reachable."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # List endpoints for device-types and datasources
    for path in ["/api/v1/auto/device-type", "/api/v1/auto/datasource"]:
        resp = client.get(
            path,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200, f"{path} failed: {resp.text}"


def test_plugin_registry_collects_admin_configs() -> None:
    """PluginRegistry.collect_admin_configs() should gather from plugins."""
    # We rely on the global registry already loaded by create_app()
    from app.platform.plugin_registry import registry as global_registry

    configs = global_registry.collect_admin_configs()
    model_names = {c.model.__name__ for c in configs}
    assert "DeviceType" in model_names
    assert "Datasource" in model_names
