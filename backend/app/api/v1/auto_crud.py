"""Auto-CRUD endpoints for plugin-registered admin models.

Mounts standard REST endpoints for every ``AdminConfig`` returned by
``Plugin.register_admin_configs()``.  Paths are derived from the model
name in kebab-case under ``/api/v1/auto``.

Example generated routes::

    GET    /api/v1/auto/device-type
    GET    /api/v1/auto/device-type/{obj_id}
    POST   /api/v1/auto/device-type
    PUT    /api/v1/auto/device-type/{obj_id}
    DELETE /api/v1/auto/device-type/{obj_id}
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.platform.admin.auto_crud import generate_crud_router
from app.platform.admin.registry import AdminConfig
from app.platform.plugin_registry import registry


def build_auto_crud_router() -> APIRouter:
    """Create a router containing all auto-CRUD endpoints from plugins."""
    auto_router = APIRouter(prefix="/auto", tags=["Auto CRUD"])
    configs: list[AdminConfig[Any]] = registry.collect_admin_configs()
    for config in configs:
        crud_router = generate_crud_router(config)
        auto_router.include_router(crud_router)

    @auto_router.get("/registry")
    async def list_auto_crud_registry() -> list[dict[str, Any]]:
        """Return metadata for all auto-registered CRUD resources.

        Useful for admin dashboards and front-end code generators.
        """
        result: list[dict[str, Any]] = []
        for cfg in registry.collect_admin_configs():
            result.append(cfg.to_dict())
        return result

    return auto_router
