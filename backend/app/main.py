from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import build_api_router
from app.api.v1.router import build_v1_router
from app.core.config import settings
from app.core.db import AsyncSessionLocal
from app.core.handlers import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import register_middleware
from app.platform.plugin_registry import registry
from app.platform.scheduler import scheduler_engine
from app.services.system.seed import ensure_system_foundation


configure_logging()


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        debug=settings.app_debug,
        version="0.1.0",
        description="AurasenseWeb reusable backend with pluggable business modules",
    )

    # Register global exception handlers (B-02)
    register_exception_handlers(app)

    # Register custom middleware: request-id + request-log (B-05, B-07)
    register_middleware(app)

    # CORS configuration (B-09)
    _configure_cors(app)

    # Plugin system: discover, load and mount (B-13, B-14)
    registry.load(settings.enabled_plugins)
    v1_router = build_v1_router()
    registry.mount_routes(v1_router)
    api_router = build_api_router(v1_router)

    @app.on_event("startup")
    async def startup_seed_system_user() -> None:
        async with AsyncSessionLocal() as session:
            await ensure_system_foundation(session)
            # P2-03: sync plugin states and run migrations
            await registry.sync_with_db(session)
            await registry.run_migrations(session)
            await registry.seed_data(session)
            await session.commit()
        await registry.startup()
        scheduler_engine.start()
        await scheduler_engine.sync_from_db()

    @app.on_event("shutdown")
    async def shutdown_plugins() -> None:
        scheduler_engine.shutdown(wait=True)
        await registry.shutdown()

    app.include_router(api_router, prefix=settings.api_prefix)
    return app


def _configure_cors(app: FastAPI) -> None:
    """Attach CORS middleware using configuration-driven origins."""
    origins = [
        origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()
    ]
    # In production reject wildcard origins.
    if settings.app_env.lower() in ("prod", "production") and "*" in origins:
        origins.remove("*")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=[m.strip() for m in settings.cors_allow_methods.split(",")],
        allow_headers=(
            [h.strip() for h in settings.cors_allow_headers.split(",")]
            if settings.cors_allow_headers != "*"
            else ["*"]
        ),
    )


app = create_app()
