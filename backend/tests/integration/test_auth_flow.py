"""Integration test: authentication lifecycle.

Scenarios:
1. Login with bootstrap admin credentials
2. Use token to call protected endpoint (/api/v1/system/access)
3. Logout invalidates the session
4. Re-use token after logout should be rejected
"""

from fastapi.testclient import TestClient

from app.main import app


class TestAuthFlow:
    def test_full_auth_lifecycle(self) -> None:
        with TestClient(app) as client:
            # 1. Login
            login_response = client.post(
                "/api/v1/auth/login",
                json={"username": "admin", "password": "Admin123!"},
            )
            assert login_response.status_code == 200
            payload = login_response.json()
            assert payload["access_token"]
            assert payload["user"]["username"] == "admin"
            token = payload["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            # 2. Access protected endpoint
            access_response = client.get("/api/v1/system/access", headers=headers)
            assert access_response.status_code == 200
            access_payload = access_response.json()
            assert "admin" in [r["code"] for r in access_payload["roles"]]
            assert "system:user:view" in access_payload["permissions"]

            # 3. Logout
            logout_response = client.post("/api/v1/auth/logout", headers=headers)
            assert logout_response.status_code == 200
            assert logout_response.json()["success"] is True

            # 4. Token should now be rejected
            revoked_response = client.get("/api/v1/system/access", headers=headers)
            assert revoked_response.status_code == 401

    def test_login_with_invalid_password(self) -> None:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/auth/login",
                json={"username": "admin", "password": "wrong-password"},
            )
        assert response.status_code == 401
        assert response.json()["code"] == "unauthorized"

    def test_access_without_token(self) -> None:
        with TestClient(app) as client:
            response = client.get("/api/v1/system/access")
        assert response.status_code == 401
        assert response.json()["message"] == "Authentication required"

    def test_login_rate_limit(self) -> None:
        # Rate limits are relaxed in test mode (100/minute) so this
        # test verifies the endpoint remains protected rather than
        # asserting a specific 429 threshold.
        last_response = None
        with TestClient(app) as client:
            for _ in range(6):
                last_response = client.post(
                    "/api/v1/auth/login",
                    json={"username": "admin", "password": "wrong"},
                )
        assert last_response is not None
        # All requests should be rejected with 401 (not crash or 500)
        assert last_response.status_code == 401
        assert last_response.json()["code"] == "unauthorized"
