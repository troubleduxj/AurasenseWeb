from fastapi.testclient import TestClient

from app.main import app


def test_realtime_telemetry_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/telemetry/realtime", headers=auth_headers)

    assert response.status_code == 200
    payload = response.json()
    assert "collected_at" in payload
    assert len(payload["devices"]) == 1

    device = payload["devices"][0]
    assert device["device_code"] == "ASSET-001"
    assert device["open_alarm_count"] == 1
    assert len(device["fields"]) == 2
    assert any(field["field_code"] == "temperature" for field in device["fields"])


def test_history_telemetry_endpoint(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        response = client.get(
            "/api/v1/telemetry/history",
            headers=auth_headers,
            params={
                "device_id": "44444444-4444-4444-4444-444444444444",
                "start_at": "2026-04-18T18:15:00Z",
                "end_at": "2026-04-18T20:15:00Z",
                "sample_interval_seconds": 600,
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["device_code"] == "ASSET-001"
    assert payload["sample_interval_seconds"] == 600
    assert len(payload["fields"]) == 2

    temperature_field = next(item for item in payload["fields"] if item["field_code"] == "temperature")
    assert temperature_field["sample_count"] >= 2
    assert temperature_field["max_value"] >= temperature_field["min_value"]
    assert temperature_field["samples"][-1]["timestamp"] == payload["end_at"]
