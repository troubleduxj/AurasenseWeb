import logging
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Awaitable, Callable, Literal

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
logger = logging.getLogger(__name__)

LifecyclePhase = Literal["startup", "shutdown"]


@dataclass(frozen=True)
class LifecycleStageStatus:
    """Resolved lifecycle stage status for the current runtime settings."""

    name: str
    phase: LifecyclePhase
    enabled: bool
    skip_reason: str | None = None


def _system_bootstrap_enabled() -> bool:
    return not settings.disable_system_bootstrap


def _plugin_sync_enabled() -> bool:
    return not settings.disable_plugin_sync


def _plugin_migrations_enabled() -> bool:
    return not settings.disable_plugin_migrations


def _plugin_seed_enabled() -> bool:
    return not settings.disable_plugin_seed


def _plugin_startup_enabled() -> bool:
    return not settings.disable_plugin_startup


def _scheduler_enabled() -> bool:
    return not settings.disable_scheduler


def _resolve_stage_status(
    name: str,
    phase: LifecyclePhase,
    enabled: bool,
    skip_reason: str | None = None,
) -> LifecycleStageStatus:
    return LifecycleStageStatus(
        name=name,
        phase=phase,
        enabled=enabled,
        skip_reason=None if enabled else skip_reason,
    )


def get_lifecycle_stage_statuses() -> tuple[LifecycleStageStatus, ...]:
    """Describe which lifecycle stages are active under the current settings."""
    return (
        _resolve_stage_status(
            "system_bootstrap",
            "startup",
            _system_bootstrap_enabled(),
            "DISABLE_SYSTEM_BOOTSTRAP",
        ),
        _resolve_stage_status(
            "plugin_sync",
            "startup",
            _plugin_sync_enabled(),
            "DISABLE_PLUGIN_SYNC",
        ),
        _resolve_stage_status(
            "plugin_migrations",
            "startup",
            _plugin_migrations_enabled(),
            "DISABLE_PLUGIN_MIGRATIONS",
        ),
        _resolve_stage_status(
            "plugin_seed",
            "startup",
            _plugin_seed_enabled(),
            "DISABLE_PLUGIN_SEED",
        ),
        _resolve_stage_status(
            "plugin_startup",
            "startup",
            _plugin_startup_enabled(),
            "DISABLE_PLUGIN_STARTUP",
        ),
        _resolve_stage_status(
            "scheduler_startup",
            "startup",
            _scheduler_enabled(),
            "DISABLE_SCHEDULER",
        ),
        _resolve_stage_status(
            "scheduler_shutdown",
            "shutdown",
            _scheduler_enabled(),
            "DISABLE_SCHEDULER",
        ),
        _resolve_stage_status(
            "plugin_shutdown",
            "shutdown",
            _plugin_startup_enabled(),
            "DISABLE_PLUGIN_STARTUP",
        ),
    )


async def _run_stage(
    name: str,
    enabled: bool,
    skip_reason: str,
    runner: Callable[[], Awaitable[None]],
) -> None:
    if not enabled:
        logger.info("Lifecycle stage skipped: %s (%s)", name, skip_reason)
        return

    logger.info("Lifecycle stage begin: %s", name)
    await runner()
    logger.info("Lifecycle stage complete: %s", name)


async def _run_system_bootstrap() -> None:
    """Seed platform baseline data and synchronise plugin metadata."""
    async with AsyncSessionLocal() as session:
        async def run_system_foundation() -> None:
            await ensure_system_foundation(session)

        async def run_plugin_sync() -> None:
            await registry.sync_with_db(session)

        async def run_plugin_migrations() -> None:
            await registry.run_migrations(session)

        async def run_plugin_seed() -> None:
            await registry.seed_data(session)

        await _run_stage(
            "system_bootstrap",
            _system_bootstrap_enabled(),
            "DISABLE_SYSTEM_BOOTSTRAP",
            run_system_foundation,
        )
        await _run_stage(
            "plugin_sync",
            _plugin_sync_enabled(),
            "DISABLE_PLUGIN_SYNC",
            run_plugin_sync,
        )
        await _run_stage(
            "plugin_migrations",
            _plugin_migrations_enabled(),
            "DISABLE_PLUGIN_MIGRATIONS",
            run_plugin_migrations,
        )
        await _run_stage(
            "plugin_seed",
            _plugin_seed_enabled(),
            "DISABLE_PLUGIN_SEED",
            run_plugin_seed,
        )
        await session.commit()


async def _run_plugin_startup() -> None:
    """Start all active plugins after metadata and seeds are ready."""
    await _run_stage(
        "plugin_startup",
        _plugin_startup_enabled(),
        "DISABLE_PLUGIN_STARTUP",
        registry.startup,
    )


async def _run_scheduler_startup() -> None:
    """Start scheduler services when enabled for the current environment."""
    async def run_scheduler() -> None:
        scheduler_engine.start()
        await scheduler_engine.sync_from_db()

    await _run_stage(
        "scheduler_startup",
        _scheduler_enabled(),
        "DISABLE_SCHEDULER",
        run_scheduler,
    )


async def _run_scheduler_shutdown() -> None:
    """Stop scheduler services when they were enabled for this process."""
    async def shutdown_scheduler() -> None:
        scheduler_engine.shutdown(wait=True)

    await _run_stage(
        "scheduler_shutdown",
        _scheduler_enabled(),
        "DISABLE_SCHEDULER",
        shutdown_scheduler,
    )


async def _run_plugin_shutdown() -> None:
    """Shutdown plugins in reverse dependency order."""
    await _run_stage(
        "plugin_shutdown",
        _plugin_startup_enabled(),
        "DISABLE_PLUGIN_STARTUP",
        registry.shutdown,
    )


@asynccontextmanager
async def _app_lifespan(_: FastAPI):
    logger.info("Platform startup sequence begin")
    for status in get_lifecycle_stage_statuses():
        logger.info(
            "Lifecycle stage resolved: %s phase=%s enabled=%s reason=%s",
            status.name,
            status.phase,
            status.enabled,
            status.skip_reason or "-",
        )

    await _run_system_bootstrap()
    await _run_plugin_startup()
    await _run_scheduler_startup()
    logger.info("Platform startup sequence complete")

    try:
        yield
    finally:
        logger.info("Platform shutdown sequence begin")
        await _run_scheduler_shutdown()
        await _run_plugin_shutdown()
        logger.info("Platform shutdown sequence complete")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        debug=settings.app_debug,
        version="0.1.0",
        description="AurasenseWeb reusable backend with pluggable business modules",
        lifespan=_app_lifespan,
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
