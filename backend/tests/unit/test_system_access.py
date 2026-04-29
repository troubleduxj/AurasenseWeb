from fastapi.testclient import TestClient

from app.main import app


def test_current_user_access_endpoint_returns_menu_tree_and_permissions(
    auth_headers: dict[str, str],
) -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/system/access", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()

    assert payload["roles"]
    assert payload["roles"][0]["code"] == "admin"
    assert "monitor:dashboard:view" in payload["permissions"]
    assert "system:plugin:view" in payload["permissions"]
    assert "system:user:view" in payload["permissions"]
    assert any(menu["code"] == "monitor" for menu in payload["menus"])
    assert any(menu["code"] == "system" for menu in payload["menus"])
    assert any(menu["code"] == "platform" for menu in payload["menus"])


def test_current_user_access_endpoint_requires_authentication() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/system/access")

    assert response.status_code == 401
    assert response.json()["message"] == "Authentication required"
