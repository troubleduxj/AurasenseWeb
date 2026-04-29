from fastapi import APIRouter

from app.api.v1.health import router as health_router


def build_api_router() -> APIRouter:
    router = APIRouter()
    router.include_router(health_router, tags=["health"])
    return router
