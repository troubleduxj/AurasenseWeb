import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_device_types_catalog_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/device-types", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert any(item["code"] == "standard-asset" for item in payload)


def test_device_detail_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/devices/44444444-4444-4444-4444-444444444444",
            headers=auth_headers,
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["code"] == "ASSET-001"
    assert payload["status"] == "online"


def test_create_device_type_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"line-type-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/device-types",
            headers=auth_headers,
            json={
                "code": unique_code,
                "name": "Line Type",
                "category": "production",
                "description": "Created during API test",
                "enabled": True,
                "sort": 30,
                "metadata_config": {"dashboard_template": "line"},
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert payload["name"] == "Line Type"


def test_create_datasource_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"collector-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/datasources",
            headers=auth_headers,
            json={
                "code": unique_code,
                "name": "Secondary MQTT Collector",
                "type": "mqtt",
                "description": "Created during API test",
                "enabled": True,
                "connection_config": {"host": "127.0.0.1", "port": 1883, "topic": "device/monitor"},
                "polling_config": {"interval_seconds": 10},
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert payload["type"] == "mqtt"


def test_create_alarm_rule_endpoint(auth_headers: dict[str, str]) -> None:
    unique_code = f"pressure-rule-{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        response = client.post(
            "/api/v1/alarm-rules",
            headers=auth_headers,
            json={
                "code": unique_code,
                "name": "Pressure Warning Alarm",
                "device_type_id": "22222222-2222-2222-2222-222222222222",
                "device_id": None,
                "field_id": "33333333-3333-3333-3333-333333333332",
                "level": "warning",
                "comparator": "gte",
                "threshold_value": 12.5,
                "recovery_value": 10.5,
                "duration_seconds": 20,
                "enabled": True,
                "message_template": "Pressure exceeded threshold.",
                "rule_config": {"notify_channels": ["ui"]},
            },
        )

    assert response.status_code == 201
    payload = response.json()
    assert payload["code"] == unique_code
    assert payload["field_id"] == "33333333-3333-3333-3333-333333333332"


def test_update_device_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/devices/44444444-4444-4444-4444-444444444444",
            headers=auth_headers,
            json={
                "status": "maintenance",
                "location": "Zone A / Segment 2",
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "maintenance"
    assert payload["location"] == "Zone A / Segment 2"


def test_update_datasource_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/datasources/11111111-1111-1111-1111-111111111111",
            headers=auth_headers,
            json={
                "name": "Primary Time-Series Collector V2",
                "enabled": False,
                "polling_config": {"interval_seconds": 15},
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "Primary Time-Series Collector V2"
    assert payload["enabled"] is False
    assert payload["polling_config"]["interval_seconds"] == 15


def test_update_alarm_rule_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/alarm-rules/55555555-5555-5555-5555-555555555555",
            headers=auth_headers,
            json={
                "name": "High Temperature Threshold V2",
                "duration_seconds": 45,
                "enabled": False,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["name"] == "High Temperature Threshold V2"
    assert payload["duration_seconds"] == 45
    assert payload["enabled"] is False


def test_acknowledge_alarm_record_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/alarm-records/66666666-6666-6666-6666-666666666666",
            headers=auth_headers,
            json={
                "status": "acknowledged",
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "acknowledged"
    assert payload["acknowledged_at"] is not None


def test_resolve_alarm_record_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/v1/alarm-records/66666666-6666-6666-6666-666666666666",
            headers=auth_headers,
            json={
                "status": "resolved",
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "resolved"
    assert payload["acknowledged_at"] is not None
    assert payload["resolved_at"] is not None
