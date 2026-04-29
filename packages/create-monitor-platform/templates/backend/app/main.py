from fastapi import FastAPI
from app.core.config import get_settings
from app.core.middleware import register_middleware
from app.api.router import build_api_router


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.project_name,
        version="0.1.0",
    )
    register_middleware(app)
    app.include_router(build_api_router(), prefix="/api/v1")
    return app
