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
    # System and monitor plugins register resource metadata
    models = {item["model"] for item in data}
    assert "SystemConfigEntry" in models
    assert "SystemDictType" in models
    assert "SystemDictData" in models
    assert "SystemDepartment" in models
    assert "SystemMenu" in models
    assert "SystemRole" in models
    assert "SystemUser" in models
    assert "DeviceType" in models
    assert "Datasource" in models
    system_config = next(item for item in data if item["model"] == "SystemConfigEntry")
    assert system_config["base_path"] == "/api/v1/auto/system-config-entry"
    assert system_config["permission_codes"]["view"] == "system:config:view"
    assert system_config["capabilities"]["create"] is False
    assert system_config["capabilities"]["update"] is False
    dict_type = next(item for item in data if item["model"] == "SystemDictType")
    assert dict_type["base_path"] == "/api/v1/auto/system-dict-type"
    assert dict_type["permission_codes"]["view"] == "system:dictionary:view"
    assert dict_type["capabilities"]["create"] is False
    dict_data = next(item for item in data if item["model"] == "SystemDictData")
    assert dict_data["base_path"] == "/api/v1/auto/system-dict-data"
    assert dict_data["permission_codes"]["view"] == "system:dictionary:view"
    assert dict_data["capabilities"]["update"] is False
    department = next(item for item in data if item["model"] == "SystemDepartment")
    assert department["base_path"] == "/api/v1/auto/system-department"
    assert department["permission_codes"]["view"] == "system:department:view"
    assert department["capabilities"]["delete"] is False
    menu = next(item for item in data if item["model"] == "SystemMenu")
    assert menu["base_path"] == "/api/v1/auto/system-menu"
    assert menu["permission_codes"]["view"] == "system:menu:view"
    assert menu["permission_codes"]["create"] == "system:menu:create"
    assert menu["capabilities"]["create"] is False
    assert menu["capabilities"]["delete"] is False
    role = next(item for item in data if item["model"] == "SystemRole")
    assert role["base_path"] == "/api/v1/auto/system-role"
    assert role["permission_codes"]["view"] == "system:role:view"
    assert role["permission_codes"]["update"] == "system:role:update"
    assert role["capabilities"]["update"] is False
    user = next(item for item in data if item["model"] == "SystemUser")
    assert user["base_path"] == "/api/v1/auto/system-user"
    assert user["permission_codes"]["view"] == "system:user:view"
    assert user["capabilities"]["create"] is False
    assert "password_hash" not in user["list_fields"]
    assert "password_hash" not in user["detail_fields"]
    assert "password_hash" not in user["form_fields"]
    device_type = next(item for item in data if item["model"] == "DeviceType")
    assert device_type["base_path"] == "/api/v1/auto/device-type"
    assert "fields" in device_type
    assert "capabilities" in device_type
    assert device_type["capabilities"]["importable"] is True
    assert device_type["capabilities"]["exportable"] is True
    datasource = next(item for item in data if item["model"] == "Datasource")
    assert datasource["capabilities"]["importable"] is True
    assert datasource["capabilities"]["exportable"] is True


def test_auto_crud_routes_exist(client: TestClient) -> None:
    """Generated CRUD routes should be reachable."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # List endpoints for system configs, device-types and datasources
    for path in [
        "/api/v1/auto/system-config-entry",
        "/api/v1/auto/system-dict-type",
        "/api/v1/auto/system-dict-data",
        "/api/v1/auto/system-department",
        "/api/v1/auto/system-menu",
        "/api/v1/auto/system-role",
        "/api/v1/auto/system-user",
        "/api/v1/auto/device-type",
        "/api/v1/auto/datasource",
    ]:
        resp = client.get(
            path,
            headers={"Authorization": f"Bearer {token}"},
        )
        assert resp.status_code == 200, f"{path} failed: {resp.text}"
        payload = resp.json()
        assert "items" in payload
        assert "total" in payload
        assert payload["page"] == 1


def test_auto_crud_export_route(client: TestClient) -> None:
    """Export-enabled resources should return downloadable data."""
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"username": "admin", "password": "Admin123!"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    resp = client.get(
        "/api/v1/auto/device-type/export?format=json",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert resp.status_code == 200, resp.text
    assert resp.headers["content-type"].startswith("application/json")
    assert isinstance(resp.json(), list)


def test_openapi_schema_includes_generated_auto_crud_routes(client: TestClient) -> None:
    """Generated dynamic schemas must not break the API document endpoint."""
    resp = client.get("/openapi.json")

    assert resp.status_code == 200, resp.text
    schema = resp.json()
    assert schema["openapi"].startswith("3.")
    assert "/api/v1/auto/registry" in schema["paths"]
    assert "/api/v1/auto/device-type" in schema["paths"]


def test_plugin_registry_collects_admin_configs() -> None:
    """PluginRegistry.collect_admin_configs() should gather from plugins."""
    # We rely on the global registry already loaded by create_app()
    from app.platform.plugin_registry import registry as global_registry

    configs = global_registry.collect_admin_configs()
    model_names = {c.model.__name__ for c in configs}
    assert "SystemConfigEntry" in model_names
    assert "SystemDictType" in model_names
    assert "SystemDictData" in model_names
    assert "SystemDepartment" in model_names
    assert "SystemMenu" in model_names
    assert "SystemRole" in model_names
    assert "SystemUser" in model_names
    assert "DeviceType" in model_names
    assert "Datasource" in model_names
