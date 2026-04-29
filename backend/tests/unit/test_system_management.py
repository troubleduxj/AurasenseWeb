import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_list_system_management_endpoints(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        users_response = client.get("/api/v1/system/users", headers=auth_headers)
        roles_response = client.get("/api/v1/system/roles", headers=auth_headers)
        menus_response = client.get("/api/v1/system/menus", headers=auth_headers)

    assert users_response.status_code == 200
    assert roles_response.status_code == 200
    assert menus_response.status_code == 200
    assert any(item["username"] == "admin" for item in users_response.json())
    assert any(item["code"] == "admin" for item in roles_response.json())
    assert any(item["code"] == "system" for item in menus_response.json())


def test_create_system_menu_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"system:test-menu:{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/system/menus",
            headers=auth_headers,
            json={
                "parent_id": "91000000-0000-0000-0000-000000000000",
                "code": unique_code,
                "title": "Test Menu",
                "description": "Created during system management API test",
                "path": "/system/test-menu",
                "route_name": "SystemTestMenu",
                "component": "system/test-menu",
                "redirect": None,
                "icon": "test",
                "permission_code": "system:test-menu:view",
                "menu_type": "page",
                "sort": 999,
                "is_visible": True,
                "is_enabled": True,
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert payload["parent_title"] == "System"


def test_create_system_role_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"qa-role-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/system/roles",
            headers=auth_headers,
            json={
                "code": unique_code,
                "name": "QA Role",
                "description": "Created during system management API test",
                "enabled": True,
                "is_system": False,
                "menu_ids": ["91000000-0000-0000-0000-000000000001"],
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert "91000000-0000-0000-0000-000000000001" in payload["menu_ids"]


def test_create_and_update_system_user_endpoint(auth_headers: dict[str, str]) -> None:
    unique_username = f"qa_user_{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        role_response = client.post(
            "/api/v1/system/roles",
            headers=auth_headers,
            json={
                "code": f"qa-role-{uuid.uuid4().hex[:8]}",
                "name": "QA User Role",
                "description": "Role used for user creation test",
                "enabled": True,
                "is_system": False,
                "menu_ids": ["91000000-0000-0000-0000-000000000001"],
            },
        )
        assert role_response.status_code == 201
        role_id = role_response.json()["id"]

        create_response = client.post(
            "/api/v1/system/users",
            headers=auth_headers,
            json={
                "username": unique_username,
                "display_name": "QA User",
                "email": f"{unique_username}@example.com",
                "password": "Admin123!",
                "is_active": True,
                "is_superuser": False,
                "role_ids": [role_id],
            },
        )
        assert create_response.status_code == 201
        user_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/users/{user_id}",
            headers=auth_headers,
            json={
                "display_name": "QA User Updated",
                "is_active": False,
                "role_ids": [],
            },
        )

    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["display_name"] == "QA User Updated"
    assert payload["is_active"] is False
    assert payload["role_ids"] == []
