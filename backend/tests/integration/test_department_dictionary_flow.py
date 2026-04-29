"""Integration test: department hierarchy + dictionary data.

Scenarios:
1. Create department tree (parent → child → grandchild)
2. Create a new dictionary type and data entries
3. Verify department tree structure
4. Verify dictionary type reflects item count
5. Update dictionary data and verify
"""

import uuid

from fastapi.testclient import TestClient

from app.main import app


class TestDepartmentDictionaryFlow:
    def _login_admin(self, client: TestClient) -> dict[str, str]:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )
        assert response.status_code == 200
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    def test_department_tree_creation(self) -> None:
        with TestClient(app) as client:
            headers = self._login_admin(client)

            # Create parent department
            parent_code = f"qa-dept-{uuid.uuid4().hex[:8]}"
            parent_resp = client.post(
                "/api/v1/system/departments",
                headers=headers,
                json={
                    "parent_id": "94000000-0000-0000-0000-000000000001",
                    "code": parent_code,
                    "name": "QA Parent Dept",
                    "leader": "Manager Parent",
                    "contact_phone": "021-1111-0001",
                    "description": "Parent dept for integration test",
                    "sort": 10,
                    "enabled": True,
                },
            )
            assert parent_resp.status_code == 201
            parent_id = parent_resp.json()["id"]

            # Create child department
            child_code = f"qa-child-{uuid.uuid4().hex[:8]}"
            child_resp = client.post(
                "/api/v1/system/departments",
                headers=headers,
                json={
                    "parent_id": parent_id,
                    "code": child_code,
                    "name": "QA Child Dept",
                    "leader": "Manager Child",
                    "contact_phone": "021-1111-0002",
                    "description": "Child dept for integration test",
                    "sort": 20,
                    "enabled": True,
                },
            )
            assert child_resp.status_code == 201
            child_id = child_resp.json()["id"]

            # Verify tree structure
            tree_resp = client.get("/api/v1/system/departments/tree", headers=headers)
            assert tree_resp.status_code == 200
            tree = tree_resp.json()

            # Find parent in tree (recursive search since tree may be nested)
            def find_node(nodes, target_id):
                for node in nodes:
                    if node["id"] == target_id:
                        return node
                    if "children" in node:
                        found = find_node(node["children"], target_id)
                        if found:
                            return found
                return None

            parent_node = find_node(tree, parent_id)
            assert parent_node is not None
            assert any(
                child["id"] == child_id for child in parent_node.get("children", [])
            )

    def test_dictionary_type_and_data_flow(self) -> None:
        with TestClient(app) as client:
            headers = self._login_admin(client)

            # Create dictionary type
            type_code = f"qa-dict-{uuid.uuid4().hex[:8]}"
            type_resp = client.post(
                "/api/v1/system/dicts/types",
                headers=headers,
                json={
                    "code": type_code,
                    "name": "QA Integration Dictionary",
                    "category": "quality",
                    "description": "Dict type for integration test",
                    "sort": 10,
                    "enabled": True,
                    "is_system": False,
                },
            )
            assert type_resp.status_code == 201
            type_id = type_resp.json()["id"]
            assert type_resp.json()["item_count"] == 0

            # Create multiple data entries
            entries = [
                {
                    "label": "Option A",
                    "value": "a",
                    "sort": 1,
                    "enabled": True,
                    "is_default": True,
                },
                {
                    "label": "Option B",
                    "value": "b",
                    "sort": 2,
                    "enabled": True,
                    "is_default": False,
                },
            ]
            data_ids = []
            for entry in entries:
                data_resp = client.post(
                    "/api/v1/system/dicts/data",
                    headers=headers,
                    json={
                        "dict_type_id": type_id,
                        "label": entry["label"],
                        "value": entry["value"],
                        "color": "#000000",
                        "description": f"Data {entry['value']}",
                        "sort": entry["sort"],
                        "enabled": entry["enabled"],
                        "is_default": entry["is_default"],
                    },
                )
                assert data_resp.status_code == 201
                data_ids.append(data_resp.json()["id"])

            # Verify type reflects item count
            types_resp = client.get("/api/v1/system/dicts/types", headers=headers)
            type_payload = next(
                (t for t in types_resp.json() if t["id"] == type_id), None
            )
            assert type_payload is not None
            assert type_payload["item_count"] == 2

            # Update one data entry
            client.put(
                f"/api/v1/system/dicts/data/{data_ids[0]}",
                headers=headers,
                json={
                    "label": "Option A Updated",
                    "value": "a-updated",
                    "enabled": False,
                    "is_default": False,
                },
            )

            data_resp = client.get(
                f"/api/v1/system/dicts/data?dict_type_id={type_id}",
                headers=headers,
            )
            assert data_resp.status_code == 200
            updated = next(
                (d for d in data_resp.json() if d["id"] == data_ids[0]), None
            )
            assert updated["label"] == "Option A Updated"
            assert updated["value"] == "a-updated"
            assert updated["enabled"] is False

            # Cleanup
            for did in data_ids:
                client.delete(f"/api/v1/system/dicts/data/{did}", headers=headers)
            client.delete(f"/api/v1/system/dicts/types/{type_id}", headers=headers)
