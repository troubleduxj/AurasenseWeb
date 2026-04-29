"""Plugin management endpoints.

Provides read-only information about loaded plugins for the admin dashboard.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.core.security import require_permission
from app.models.system.plugin_state import PlatformPluginState
from app.platform.plugin_registry import registry

router = APIRouter(prefix="/system/plugins", tags=["System: Plugins"])


@router.get("", dependencies=[Depends(require_permission("system:plugin:view"))])
async def list_plugins() -> list[dict[str, Any]]:
    """Return metadata for all discovered plugins including DB state."""
    from sqlalchemy.exc import ProgrammingError

    states: dict[str, PlatformPluginState] = {}
    try:
        async with AsyncSessionLocal() as session:
            result = await session.execute(select(PlatformPluginState))
            states = {s.name: s for s in result.scalars().all()}
    except ProgrammingError:
        # Table may not exist yet (no migration); gracefully degrade
        pass

    items: list[dict[str, Any]] = []
    for p in registry.plugins:
        state = states.get(p.name)
        items.append(
            {
                "name": p.name,
                "version": p.version,
                "description": p.description,
                "dependencies": p.dependencies,
                "migration_branch": getattr(p, "migration_branch", None),
                "enabled": state.enabled if state else True,
                "migration_version": state.migration_version if state else None,
            }
        )
    return items


@router.get("/routes", dependencies=[Depends(require_permission("system:plugin:view"))])
async def list_plugin_routes() -> list[dict[str, Any]]:
    """Return page-level route metadata for all loaded plugins.

    The response is consumed by the frontend to build dynamic plugin routes
    without hard-coding them in the core shell.
    """
    result: list[dict[str, Any]] = []
    for p in registry.plugins:
        pages = p.register_pages()
        if pages:
            result.append(
                {
                    "plugin": p.name,
                    "root_path": f"/{p.name}",
                    "pages": pages,
                }
            )
    return result


@router.post(
    "/{plugin_name}/enable",
    dependencies=[Depends(require_permission("system:plugin:manage"))],
)
async def enable_plugin(plugin_name: str) -> dict[str, Any]:
    """Enable a plugin in the database (requires restart to take effect)."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(PlatformPluginState).where(PlatformPluginState.name == plugin_name)
        )
        state = result.scalar_one_or_none()
        if state is None:
            return {"error": f"Plugin '{plugin_name}' not found in state table"}
        state.enabled = True
        await session.commit()
    return {"name": plugin_name, "enabled": True, "note": "Restart required"}


@router.post(
    "/{plugin_name}/disable",
    dependencies=[Depends(require_permission("system:plugin:manage"))],
)
async def disable_plugin(plugin_name: str) -> dict[str, Any]:
    """Disable a plugin in the database (requires restart to take effect)."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(PlatformPluginState).where(PlatformPluginState.name == plugin_name)
        )
        state = result.scalar_one_or_none()
        if state is None:
            return {"error": f"Plugin '{plugin_name}' not found in state table"}
        state.enabled = False
        await session.commit()
    return {"name": plugin_name, "enabled": False, "note": "Restart required"}


@router.post(
    "/{plugin_name}/migrate",
    dependencies=[Depends(require_permission("system:plugin:manage"))],
)
async def run_plugin_migration(plugin_name: str) -> dict[str, Any]:
    """Run the migrate hook for a single plugin."""
    plugin = registry.get(plugin_name)
    if plugin is None:
        return {"error": f"Plugin '{plugin_name}' is not loaded"}

    async with AsyncSessionLocal() as session:
        try:
            await plugin.migrate(session)
            result = await session.execute(
                select(PlatformPluginState).where(
                    PlatformPluginState.name == plugin_name
                )
            )
            state = result.scalar_one_or_none()
            if state is not None:
                state.migration_version = plugin.version
            await session.commit()
            return {"name": plugin_name, "result": "ok"}
        except Exception as exc:  # noqa: BLE001
            return {"name": plugin_name, "error": f"{type(exc).__name__}: {exc}"}
