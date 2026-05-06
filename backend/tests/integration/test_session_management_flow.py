"""Integration test: session lifecycle management.

Scenarios:
1. Login creates a new session
2. List sessions shows the active session
3. Revoke another session
4. Bulk revoke sessions
5. Verify revoked sessions cannot access protected endpoints
"""

import uuid

from fastapi.testclient import TestClient

from app.main import app


class TestSessionManagementFlow:
    def _login(
        self, client: TestClient, username: str, password: str
    ) -> tuple[str, dict[str, str]]:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": username, "password": password},
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        return token, {"Authorization": f"Bearer {token}"}

    def test_session_list_and_revoke(self) -> None:
        with TestClient(app) as client:
            # Login as admin
            _, admin_headers = self._login(client, "admin", "Admin123!")

            # 1. List sessions - should include current session
            list_resp = client.get("/api/v1/system/sessions", headers=admin_headers)
            assert list_resp.status_code == 200
            payload = list_resp.json()
            sessions = payload["items"]
            assert payload["page"] == 1
            assert payload["page_size"] == 20
            assert payload["total"] >= 1
            assert len(sessions) >= 1
            # Session summary contains username directly, not nested user object
            assert any(s["username"] == "admin" for s in sessions)

    def test_create_user_and_manage_sessions(self) -> None:
        with TestClient(app) as client:
            _, admin_headers = self._login(client, "admin", "Admin123!")

            # Create a role
            role_code = f"qa-sess-role-{uuid.uuid4().hex[:8]}"
            role_resp = client.post(
                "/api/v1/system/roles",
                headers=admin_headers,
                json={
                    "code": role_code,
                    "name": "Session Test Role",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": ["91000000-0000-0000-0000-000000000001"],
                },
            )
            assert role_resp.status_code == 201
            role_id = role_resp.json()["id"]

            # Create a user
            username = f"qa_sess_{uuid.uuid4().hex[:8]}"
            user_resp = client.post(
                "/api/v1/system/users",
                headers=admin_headers,
                json={
                    "username": username,
                    "display_name": "Session Test User",
                    "email": f"{username}@example.com",
                    "password": "TestPass123!",
                    "is_active": True,
                    "is_superuser": False,
                    "role_ids": [role_id],
                },
            )
            assert user_resp.status_code == 201
            user_id = user_resp.json()["id"]

            # Login as new user (session 1)
            token1, headers1 = self._login(client, username, "TestPass123!")

            # Verify access works
            access1 = client.get("/api/v1/system/access", headers=headers1)
            assert access1.status_code == 200

            # Admin lists sessions for this user
            list_resp = client.get(
                f"/api/v1/system/sessions?user_id={user_id}",
                headers=admin_headers,
            )
            assert list_resp.status_code == 200
            user_sessions = list_resp.json()["items"]
            assert len(user_sessions) >= 1
            session_id = user_sessions[0]["id"]

            # Admin revokes the session
            revoke_resp = client.post(
                f"/api/v1/system/sessions/{session_id}/revoke",
                headers=admin_headers,
                json={"reason": "Integration test revocation"},
            )
            assert revoke_resp.status_code == 200
            assert revoke_resp.json()["status"] == "revoked"

            # Verify revoked session cannot access protected endpoint
            access2 = client.get("/api/v1/system/access", headers=headers1)
            assert access2.status_code == 401

            # Cleanup
            client.delete(f"/api/v1/system/users/{user_id}", headers=admin_headers)
            client.delete(f"/api/v1/system/roles/{role_id}", headers=admin_headers)

    def test_bulk_revoke_sessions(self) -> None:
        with TestClient(app) as client:
            _, admin_headers = self._login(client, "admin", "Admin123!")

            # Create user
            role_resp = client.post(
                "/api/v1/system/roles",
                headers=admin_headers,
                json={
                    "code": f"qa-bulk-{uuid.uuid4().hex[:8]}",
                    "name": "Bulk Role",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": ["91000000-0000-0000-0000-000000000001"],
                },
            )
            role_id = role_resp.json()["id"]

            username = f"qa_bulk_{uuid.uuid4().hex[:8]}"
            user_resp = client.post(
                "/api/v1/system/users",
                headers=admin_headers,
                json={
                    "username": username,
                    "display_name": "Bulk User",
                    "email": f"{username}@example.com",
                    "password": "TestPass123!",
                    "is_active": True,
                    "is_superuser": False,
                    "role_ids": [role_id],
                },
            )
            user_id = user_resp.json()["id"]

            # Login multiple times
            tokens = []
            for _ in range(3):
                token, _ = self._login(client, username, "TestPass123!")
                tokens.append(token)

            # List all sessions for user
            list_resp = client.get(
                f"/api/v1/system/sessions?user_id={user_id}",
                headers=admin_headers,
            )
            session_ids = [s["id"] for s in list_resp.json()["items"]]
            assert len(session_ids) >= 3

            # Bulk revoke
            bulk_resp = client.post(
                "/api/v1/system/sessions/bulk-revoke",
                headers=admin_headers,
                json={
                    "session_ids": session_ids,
                    "reason": "Bulk integration test revocation",
                },
            )
            assert bulk_resp.status_code == 200
            result = bulk_resp.json()
            assert result["revoked_count"] == len(session_ids)
            assert result["skipped_count"] == 0
            assert len(result.get("skipped_ids", [])) == 0

            # Verify all tokens are revoked
            for token in tokens:
                headers = {"Authorization": f"Bearer {token}"}
                access = client.get("/api/v1/system/access", headers=headers)
                assert access.status_code == 401

            # Cleanup: no DELETE routes available; rely on test schema cleanup
            pass
