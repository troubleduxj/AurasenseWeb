"""Integration smoke tests for framework-level platform capabilities."""

from fastapi.testclient import TestClient

from app.main import app


class TestPlatformFrameworkFlow:
    def _login_admin(self, client: TestClient) -> dict[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_platform_access_plugin_routes_and_workflow_registry(self) -> None:
        with TestClient(app) as client:
            headers = self._login_admin(client)

            access_response = client.get("/api/v1/system/access", headers=headers)
            assert access_response.status_code == 200
            access_payload = access_response.json()
            assert "system:workflow:view" in access_payload["permissions"]
            assert self._contains_menu_path(access_payload["menus"], "/system/workflow")
            assert self._contains_menu_path(access_payload["menus"], "/dashboard/system")
            assert self._contains_menu_path(access_payload["menus"], "/dashboard/device")

            plugin_routes_response = client.get(
                "/api/v1/system/plugins/routes",
                headers=headers,
            )
            assert plugin_routes_response.status_code == 200
            plugin_routes = plugin_routes_response.json()

            monitor_plugin = next((item for item in plugin_routes if item["plugin"] == "monitor"), None)
            assert monitor_plugin is not None
            assert any(page["name"] == "MonitorDashboard" for page in monitor_plugin["pages"])
            assert any(page["name"] == "Datasource" for page in monitor_plugin["pages"])

            workflows_response = client.get("/api/v1/system/workflows", headers=headers)
            assert workflows_response.status_code == 200
            assert isinstance(workflows_response.json(), list)

            plugin_state_response = client.get("/api/v1/system/plugins", headers=headers)
            assert plugin_state_response.status_code == 200
            plugin_state_payload = plugin_state_response.json()
            assert any(item["name"] == "monitor" for item in plugin_state_payload)

            task_response = client.get("/api/v1/system/tasks", headers=headers)
            assert task_response.status_code == 200
            task_payload = task_response.json()
            assert isinstance(task_payload, list)

            scheduled_jobs_response = client.get(
                "/api/v1/system/scheduled-jobs",
                headers=headers,
            )
            assert scheduled_jobs_response.status_code == 200
            scheduled_jobs_payload = scheduled_jobs_response.json()
            assert isinstance(scheduled_jobs_payload, list)

            configs_response = client.get("/api/v1/system/configs", headers=headers)
            assert configs_response.status_code == 200
            configs_payload = configs_response.json()
            assert any(item["key"] == "theme.settings" for item in configs_payload)

            workbench_overview_response = client.get(
                "/api/v1/system/workbench/overview",
                headers=headers,
            )
            assert workbench_overview_response.status_code == 200
            overview_payload = workbench_overview_response.json()
            assert "health" in overview_payload
            assert "notifications" in overview_payload
            assert "system" in overview_payload

    def _contains_menu_path(self, menus: list[dict], target_path: str) -> bool:
        for menu in menus:
            if menu.get("path") == target_path:
                return True
            children = menu.get("children") or []
            if self._contains_menu_path(children, target_path):
                return True
        return False
