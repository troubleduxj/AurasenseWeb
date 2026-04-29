from fastapi import APIRouter

from app.api.v1.router import build_v1_router


def build_api_router(v1_router: APIRouter | None = None) -> APIRouter:
    """Build the API router, optionally wrapping an existing V1 router."""
    api_router = APIRouter()
    if v1_router is None:
        v1_router = build_v1_router()
    api_router.include_router(v1_router)
    return api_router
