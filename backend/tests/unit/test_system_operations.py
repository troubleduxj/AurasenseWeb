import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_list_system_config_and_audit_endpoints(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        config_response = client.get("/api/v1/system/configs", headers=auth_headers)
        audit_response = client.get("/api/v1/system/audit-logs", headers=auth_headers)

    assert config_response.status_code == 200
    assert audit_response.status_code == 200
    assert any(item["key"] == "system.title" for item in config_response.json())
    assert len(audit_response.json()) >= 1


def test_get_public_branding_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/system/configs/public/branding")

    assert response.status_code == 200
    payload = response.json()
    assert payload["system_title"]
    assert "logo_text" in payload


def test_create_and_update_system_config_endpoint(auth_headers: dict[str, str]) -> None:
    unique_key = f"qa.config.{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        create_response = client.post(
            "/api/v1/system/configs",
            headers=auth_headers,
            json={
                "key": unique_key,
                "name": "QA Config",
                "category": "quality",
                "value": "{\"enabled\":true}",
                "value_type": "json",
                "description": "Created during system config API test",
                "sort": 90,
                "enabled": True,
                "is_system": False,
                "is_secret": False,
            },
        )
        assert create_response.status_code == 201
        entry_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/configs/{entry_id}",
            headers=auth_headers,
            json={
                "value": "false",
                "value_type": "boolean",
                "enabled": False,
            },
        )
        audit_response = client.get(
            "/api/v1/system/audit-logs?module=system.config",
            headers=auth_headers,
        )

    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["value"] == "false"
    assert updated["value_type"] == "boolean"
    assert updated["enabled"] is False
    assert audit_response.status_code == 200
    assert any(item["target_name"] == unique_key for item in audit_response.json())
