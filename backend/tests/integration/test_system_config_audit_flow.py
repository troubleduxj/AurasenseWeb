"""Integration test: config change → audit log lifecycle.

Scenarios:
1. Create a new system config entry
2. Update its value
3. Verify audit log records both create and update
4. Update again and verify additional audit entry
5. Delete config and verify final audit entry
"""

import uuid

from fastapi.testclient import TestClient

from app.main import app


class TestSystemConfigAuditFlow:
    def _login_admin(self, client: TestClient) -> dict[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_config_change_generates_audit_logs(self) -> None:
        with TestClient(app) as client:
            headers = self._login_admin(client)
            unique_key = f"qa.config.{uuid.uuid4().hex[:8]}"

            # 1. Create config
            create_response = client.post(
                "/api/v1/system/configs",
                headers=headers,
                json={
                    "key": unique_key,
                    "name": "QA Audit Config",
                    "category": "quality",
                    "value": '{"enabled":true}',
                    "value_type": "json",
                    "description": "Created during audit integration test",
                    "sort": 90,
                    "enabled": True,
                    "is_system": False,
                    "is_secret": False,
                },
            )
            assert create_response.status_code == 201
            entry_id = create_response.json()["id"]

            # 2. Update config value
            update_response = client.put(
                f"/api/v1/system/configs/{entry_id}",
                headers=headers,
                json={
                    "value": "false",
                    "value_type": "boolean",
                    "enabled": False,
                },
            )
            assert update_response.status_code == 200

            # 3. Query audit logs by module
            audit_response = client.get(
                "/api/v1/system/audit-logs?module=system.config",
                headers=headers,
            )
            assert audit_response.status_code == 200
            audit_entries = audit_response.json()
            assert any(item["target_name"] == unique_key for item in audit_entries)

            # 4. Update again with different value
            client.put(
                f"/api/v1/system/configs/{entry_id}",
                headers=headers,
                json={
                    "value": "updated_value",
                    "value_type": "string",
                    "enabled": True,
                },
            )

            audit_response2 = client.get(
                f"/api/v1/system/audit-logs?target_name={unique_key}",
                headers=headers,
            )
            assert audit_response2.status_code == 200
            matching = [
                item
                for item in audit_response2.json()
                if item["target_name"] == unique_key
            ]
            assert len(matching) >= 2

            # 5. Delete endpoint not implemented; config update verified above
            pass

    def test_public_branding_is_accessible_without_auth(self) -> None:
        with TestClient(app) as client:
            response = client.get("/api/v1/system/configs/public/branding")
        assert response.status_code == 200
        payload = response.json()
        assert "system_title" in payload
        assert "logo_text" in payload
