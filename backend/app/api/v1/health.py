from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request, Response

from app.core.db import engine
from app.core.metrics import get_metrics_response
from app.platform.plugin_registry import registry
from app.schemas.monitor.health import HealthResponse

router = APIRouter()

REQUIRED_ADMIN_RESOURCE_MODELS = {
    "SystemConfigEntry",
    "SystemDictType",
    "SystemDictData",
    "SystemDepartment",
    "SystemMenu",
    "SystemRole",
    "SystemUser",
    "DeviceType",
    "Datasource",
}


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Basic health check endpoint."""
    return HealthResponse(status="ok", service="backend", version="0.1.0")


@router.get("/health/ready")
async def readiness_check() -> dict[str, str | bool]:
    """Readiness probe - checks if the service is ready to accept traffic."""
    try:
        # Test database connectivity
        from sqlalchemy import text

        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return {"status": "ready", "database": True}
    except Exception:
        return {"status": "not_ready", "database": False}


@router.get("/health/live")
async def liveness_check() -> dict[str, str]:
    """Liveness probe - checks if the service is alive."""
    return {"status": "alive"}


@router.get("/health/admin-resources")
async def admin_resource_health_check(request: Request) -> dict[str, Any]:
    """Runtime diagnostics for plugin-driven admin resources and API docs."""
    configs = registry.collect_admin_configs()
    resource_models = sorted(config.model.__name__ for config in configs)
    missing_models = sorted(REQUIRED_ADMIN_RESOURCE_MODELS.difference(resource_models))

    openapi_status: dict[str, Any] = {"ok": False, "path_count": 0, "error": None}
    try:
        schema = request.app.openapi()
        paths = schema.get("paths", {})
        openapi_status = {
            "ok": True,
            "path_count": len(paths),
            "error": None,
        }
    except Exception as exc:  # noqa: BLE001 - report diagnostics without failing the probe.
        openapi_status["error"] = f"{type(exc).__name__}: {exc}"

    status = "healthy" if not missing_models and openapi_status["ok"] else "degraded"
    return {
        "status": status,
        "plugins": {
            "count": len(registry.plugins),
            "names": sorted(plugin.name for plugin in registry.plugins),
        },
        "admin_resources": {
            "count": len(resource_models),
            "models": resource_models,
            "missing_required_models": missing_models,
        },
        "openapi": openapi_status,
    }


@router.get("/metrics")
async def metrics_endpoint() -> Response:
    """Prometheus metrics endpoint."""
    data, content_type = get_metrics_response()
    return Response(content=data, media_type=content_type)
