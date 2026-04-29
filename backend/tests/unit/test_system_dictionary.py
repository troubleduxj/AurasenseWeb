import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_list_system_dictionary_endpoints(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        types_response = client.get("/api/v1/system/dicts/types", headers=auth_headers)
        data_response = client.get("/api/v1/system/dicts/data", headers=auth_headers)

    assert types_response.status_code == 200
    assert data_response.status_code == 200
    assert any(item["code"] == "device_status" for item in types_response.json())
    assert any(item["dict_type_code"] == "device_status" for item in data_response.json())


def test_create_system_dict_type_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"qa-dict-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/system/dicts/types",
            headers=auth_headers,
            json={
                "code": unique_code,
                "name": "QA Dictionary",
                "category": "quality",
                "description": "Created during dictionary API test",
                "sort": 99,
                "enabled": True,
                "is_system": False,
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert payload["item_count"] == 0


def test_create_and_update_system_dict_data_endpoint(auth_headers: dict[str, str]) -> None:
    type_code = f"qa-dict-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        type_response = client.post(
            "/api/v1/system/dicts/types",
            headers=auth_headers,
            json={
                "code": type_code,
                "name": "QA Dictionary Data Type",
                "category": "quality",
                "description": "Used for dictionary data test",
                "sort": 10,
                "enabled": True,
                "is_system": False,
            },
        )
        assert type_response.status_code == 201
        type_id = type_response.json()["id"]

        create_response = client.post(
            "/api/v1/system/dicts/data",
            headers=auth_headers,
            json={
                "dict_type_id": type_id,
                "label": "Pending Review",
                "value": "pending_review",
                "color": "#c58f12",
                "description": "Created during dictionary data API test",
                "sort": 10,
                "enabled": True,
                "is_default": True,
            },
        )
        assert create_response.status_code == 201
        data_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/dicts/data/{data_id}",
            headers=auth_headers,
            json={
                "label": "Approved",
                "value": "approved",
                "enabled": False,
                "is_default": False,
            },
        )

    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["label"] == "Approved"
    assert payload["value"] == "approved"
    assert payload["enabled"] is False
