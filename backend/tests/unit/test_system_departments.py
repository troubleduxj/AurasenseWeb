import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_list_system_department_endpoints(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        list_response = client.get("/api/v1/system/departments", headers=auth_headers)
        tree_response = client.get("/api/v1/system/departments/tree", headers=auth_headers)

    assert list_response.status_code == 200
    assert tree_response.status_code == 200
    assert any(item["code"] == "platform" for item in list_response.json())
    assert any(item["code"] == "platform" for item in tree_response.json())


def test_create_and_update_system_department_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"dept-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        create_response = client.post(
            "/api/v1/system/departments",
            headers=auth_headers,
            json={
                "parent_id": "94000000-0000-0000-0000-000000000001",
                "code": unique_code,
                "name": "QA Department",
                "leader": "Manager A",
                "contact_phone": "021-6800-9999",
                "description": "Created during department API test",
                "sort": 88,
                "enabled": True,
            },
        )
        assert create_response.status_code == 201
        department_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/departments/{department_id}",
            headers=auth_headers,
            json={
                "name": "QA Department Updated",
                "enabled": False,
            },
        )

    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["name"] == "QA Department Updated"
    assert payload["enabled"] is False
