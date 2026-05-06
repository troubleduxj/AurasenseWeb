from __future__ import annotations


def _create_definition(client, auth_headers, **overrides):
    payload = {
        "name": "Repair Order Workflow",
        "description": "Repair order lifecycle workflow",
        "entity_type": "repair_order",
        "default_state": "draft",
        "states": ["draft", "pending", "approved"],
        "transitions": [
            {
                "from_state": "draft",
                "to_state": "pending",
                "trigger": "submit",
                "permissions": ["system:workflow:transition"],
                "guard_expression": None,
            },
            {
                "from_state": "pending",
                "to_state": "approved",
                "trigger": "approve",
                "permissions": ["system:workflow:transition"],
                "guard_expression": None,
            },
        ],
        "enabled": True,
    }
    payload.update(overrides)
    response = client.post(
        "/api/v1/system/workflows",
        headers=auth_headers,
        json=payload,
    )
    return response


def test_create_definition_rejects_invalid_default_state(client, auth_headers):
    response = _create_definition(
        client,
        auth_headers,
        entity_type="invalid_default_state_workflow",
        default_state="missing",
    )

    assert response.status_code == 422


def test_delete_definition_is_blocked_when_instances_exist(client, auth_headers):
    create_response = _create_definition(
        client,
        auth_headers,
        entity_type="instance_bound_workflow",
    )
    assert create_response.status_code == 201
    definition_id = create_response.json()["id"]

    instance_response = client.post(
        "/api/v1/system/workflows/instances",
        headers=auth_headers,
        json={
            "entity_type": "instance_bound_workflow",
            "entity_id": "RO-001",
            "initial_state": "draft",
            "context": {"source": "test"},
        },
    )
    assert instance_response.status_code == 201

    delete_response = client.delete(
        f"/api/v1/system/workflows/{definition_id}",
        headers=auth_headers,
    )
    assert delete_response.status_code == 409


def test_list_workflow_instances_does_not_conflict_with_definition_detail_route(
    client, auth_headers
):
    create_response = _create_definition(
        client,
        auth_headers,
        entity_type="list_instances_workflow",
    )
    assert create_response.status_code == 201

    instance_response = client.post(
        "/api/v1/system/workflows/instances",
        headers=auth_headers,
        json={
            "entity_type": "list_instances_workflow",
            "entity_id": "RO-LIST-001",
            "initial_state": "draft",
            "context": {"source": "test"},
        },
    )
    assert instance_response.status_code == 201

    list_response = client.get(
        "/api/v1/system/workflows/instances",
        headers=auth_headers,
    )
    assert list_response.status_code == 200
    payload = list_response.json()
    assert isinstance(payload, list)
    assert any(item["entity_id"] == "RO-LIST-001" for item in payload)


def test_transition_workflow_instance_persists_history(client, auth_headers):
    create_response = _create_definition(
        client,
        auth_headers,
        entity_type="transition_history_workflow",
    )
    assert create_response.status_code == 201

    instance_response = client.post(
        "/api/v1/system/workflows/instances",
        headers=auth_headers,
        json={
            "entity_type": "transition_history_workflow",
            "entity_id": "RO-002",
            "initial_state": "draft",
            "context": {"source": "test"},
        },
    )
    assert instance_response.status_code == 201
    instance_id = instance_response.json()["id"]

    transition_response = client.post(
        f"/api/v1/system/workflows/instances/{instance_id}/transitions",
        headers=auth_headers,
        json={
            "trigger": "submit",
            "reason": "submit for review",
        },
    )
    assert transition_response.status_code == 200
    assert transition_response.json()["success"] is True
    assert transition_response.json()["new_state"] == "pending"

    history_response = client.get(
        f"/api/v1/system/workflows/instances/{instance_id}/history",
        headers=auth_headers,
    )
    assert history_response.status_code == 200
    payload = history_response.json()
    assert len(payload) == 1
    assert payload[0]["from_state"] == "draft"
    assert payload[0]["to_state"] == "pending"
    assert payload[0]["trigger"] == "submit"
