"""Tests for extended health check endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_health_check_basic() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "backend"


def test_health_check_readiness() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data


def test_health_check_liveness() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health/live")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"


def test_admin_resource_health_check() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/health/admin-resources")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["plugins"]["count"] >= 2
    assert "system" in data["plugins"]["names"]
    assert "monitor" in data["plugins"]["names"]
    assert data["admin_resources"]["count"] >= 9
    assert data["admin_resources"]["missing_required_models"] == []
    assert "SystemUser" in data["admin_resources"]["models"]
    assert "DeviceType" in data["admin_resources"]["models"]
    assert data["openapi"]["ok"] is True
    assert data["openapi"]["path_count"] > 0


def test_metrics_endpoint() -> None:
    app = create_app()
    with TestClient(app) as client:
        response = client.get("/api/v1/metrics")
    assert response.status_code == 200
    content_type = response.headers.get("content-type", "")
    assert "text/plain" in content_type or "prometheus" in content_type
    content = response.content.decode()
    assert "http_requests_total" in content or "python_info" in content
