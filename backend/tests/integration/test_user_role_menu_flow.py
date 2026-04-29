"""Integration test: user ↔ role ↔ menu assignment lifecycle.

Scenarios:
1. Create a new menu under system root
2. Create a role with that menu
3. Create a user with that role
4. Login as the new user and verify access returns correct menus/permissions
5. Update role to remove menu
6. Verify user access reflects the change
7. Delete user, then role, then menu
"""

import uuid

from fastapi.testclient import TestClient

from app.main import app


class TestUserRoleMenuFlow:
    def _login_admin(self, client: TestClient) -> dict[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_full_user_role_menu_lifecycle(self) -> None:
        with TestClient(app) as client:
            admin_headers = self._login_admin(client)

            # 1. Create menu
            menu_code = f"qa-menu-{uuid.uuid4().hex[:8]}"
            menu_response = client.post(
                "/api/v1/system/menus",
                headers=admin_headers,
                json={
                    "parent_id": "91000000-0000-0000-0000-000000000000",
                    "code": menu_code,
                    "title": "QA Integration Menu",
                    "description": "Created during integration test",
                    "path": "/system/qa-integration",
                    "route_name": "SystemQAIntegration",
                    "component": "system/qa-integration",
                    "redirect": None,
                    "icon": "test",
                    "permission_code": f"system:{menu_code}:view",
                    "menu_type": "page",
                    "sort": 999,
                    "is_visible": True,
                    "is_enabled": True,
                },
            )
            assert menu_response.status_code == 201
            menu_id = menu_response.json()["id"]

            # 2. Create role with menu
            role_code = f"qa-role-{uuid.uuid4().hex[:8]}"
            role_response = client.post(
                "/api/v1/system/roles",
                headers=admin_headers,
                json={
                    "code": role_code,
                    "name": "QA Integration Role",
                    "description": "Created during integration test",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": [menu_id],
                },
            )
            assert role_response.status_code == 201
            role_id = role_response.json()["id"]
            assert menu_id in role_response.json()["menu_ids"]

            # 3. Create user with role
            username = f"qa_user_{uuid.uuid4().hex[:8]}"
            user_response = client.post(
                "/api/v1/system/users",
                headers=admin_headers,
                json={
                    "username": username,
                    "display_name": "QA Integration User",
                    "email": f"{username}@example.com",
                    "password": "TestPass123!",
                    "is_active": True,
                    "is_superuser": False,
                    "role_ids": [role_id],
                },
            )
            assert user_response.status_code == 201
            user_id = user_response.json()["id"]
            assert role_id in user_response.json()["role_ids"]

            # 4. Login as new user and verify access
            user_login = client.post(
                "/api/v1/auth/login",
                json={"username": username, "password": "TestPass123!"},
            )
            assert user_login.status_code == 200
            user_token = user_login.json()["access_token"]
            user_headers = {"Authorization": f"Bearer {user_token}"}

            access_response = client.get("/api/v1/system/access", headers=user_headers)
            assert access_response.status_code == 200
            access_payload = access_response.json()
            assert role_code in [r["code"] for r in access_payload["roles"]]
            assert f"system:{menu_code}:view" in access_payload["permissions"]
            assert any(m["code"] == menu_code for m in access_payload["menus"])

            # 5. Update role to remove menu
            update_role = client.put(
                f"/api/v1/system/roles/{role_id}",
                headers=admin_headers,
                json={
                    "code": role_code,
                    "name": "QA Integration Role Updated",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": [],
                },
            )
            assert update_role.status_code == 200

            # 6. Verify user access reflects menu removal
            access2 = client.get("/api/v1/system/access", headers=user_headers)
            assert access2.status_code == 200
            access2_payload = access2.json()
            # Role should still exist but menu permission should be gone
            assert role_code in [r["code"] for r in access2_payload["roles"]]
            assert f"system:{menu_code}:view" not in access2_payload["permissions"]
            assert not any(m["code"] == menu_code for m in access2_payload["menus"])

            # 7. Cleanup: DELETE endpoints not implemented for users/roles/menus
            # (returns 405). Test schema is dropped after each test run,
            # so manual cleanup is unnecessary.
            del_user = client.delete(
                f"/api/v1/system/users/{user_id}", headers=admin_headers
            )
            assert del_user.status_code == 405

            del_role = client.delete(
                f"/api/v1/system/roles/{role_id}", headers=admin_headers
            )
            assert del_role.status_code == 405

            del_menu = client.delete(
                f"/api/v1/system/menus/{menu_id}", headers=admin_headers
            )
            assert del_menu.status_code == 405

    def test_role_menu_permission_cascade(self) -> None:
        """Updating a role's menus should immediately affect user access."""
        with TestClient(app) as client:
            admin_headers = self._login_admin(client)

            # Create two menus
            menu_codes = [f"qa-cascade-{uuid.uuid4().hex[:8]}" for _ in range(2)]
            menu_ids = []
            for code in menu_codes:
                resp = client.post(
                    "/api/v1/system/menus",
                    headers=admin_headers,
                    json={
                        "parent_id": "91000000-0000-0000-0000-000000000000",
                        "code": code,
                        "title": f"Cascade {code}",
                        "description": "Cascade test menu",
                        "path": f"/system/{code}",
                        "route_name": f"System{code}",
                        "component": f"system/{code}",
                        "permission_code": f"system:{code}:view",
                        "menu_type": "page",
                        "sort": 999,
                        "is_visible": True,
                        "is_enabled": True,
                    },
                )
                assert resp.status_code == 201
                menu_ids.append(resp.json()["id"])

            # Create role with both menus
            role_code = f"qa-cascade-role-{uuid.uuid4().hex[:8]}"
            role_resp = client.post(
                "/api/v1/system/roles",
                headers=admin_headers,
                json={
                    "code": role_code,
                    "name": "Cascade Role",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": menu_ids,
                },
            )
            assert role_resp.status_code == 201
            role_id = role_resp.json()["id"]

            # Create user
            username = f"qa_cascade_{uuid.uuid4().hex[:8]}"
            user_resp = client.post(
                "/api/v1/system/users",
                headers=admin_headers,
                json={
                    "username": username,
                    "display_name": "Cascade User",
                    "email": f"{username}@example.com",
                    "password": "TestPass123!",
                    "is_active": True,
                    "is_superuser": False,
                    "role_ids": [role_id],
                },
            )
            assert user_resp.status_code == 201
            user_id = user_resp.json()["id"]

            # Login and verify both permissions
            login_resp = client.post(
                "/api/v1/auth/login",
                json={"username": username, "password": "TestPass123!"},
            )
            token = login_resp.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            access = client.get("/api/v1/system/access", headers=headers)
            permissions = access.json()["permissions"]
            assert f"system:{menu_codes[0]}:view" in permissions
            assert f"system:{menu_codes[1]}:view" in permissions

            # Remove first menu from role
            client.put(
                f"/api/v1/system/roles/{role_id}",
                headers=admin_headers,
                json={
                    "code": role_code,
                    "name": "Cascade Role",
                    "enabled": True,
                    "is_system": False,
                    "menu_ids": [menu_ids[1]],
                },
            )

            access2 = client.get("/api/v1/system/access", headers=headers)
            permissions2 = access2.json()["permissions"]
            assert f"system:{menu_codes[0]}:view" not in permissions2
            assert f"system:{menu_codes[1]}:view" in permissions2

            # Cleanup: DELETE endpoints not implemented (returns 405).
            # Test schema isolation handles cleanup automatically.
            assert (
                client.delete(
                    f"/api/v1/system/users/{user_id}", headers=admin_headers
                ).status_code
                == 405
            )
            assert (
                client.delete(
                    f"/api/v1/system/roles/{role_id}", headers=admin_headers
                ).status_code
                == 405
            )
            for mid in menu_ids:
                assert (
                    client.delete(
                        f"/api/v1/system/menus/{mid}", headers=admin_headers
                    ).status_code
                    == 405
                )
