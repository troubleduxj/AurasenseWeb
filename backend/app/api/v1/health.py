from __future__ import annotations

from fastapi import APIRouter, Response

from app.core.db import engine
from app.core.metrics import get_metrics_response
from app.schemas.monitor.health import HealthResponse

router = APIRouter()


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


@router.get("/metrics")
async def metrics_endpoint() -> Response:
    """Prometheus metrics endpoint."""
    data, content_type = get_metrics_response()
    return Response(content=data, media_type=content_type)
