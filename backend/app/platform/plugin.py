"""Plugin protocol definition.

A ``Plugin`` is a self-contained unit that can register its own:
* API routes
* SQLAlchemy models
* Permission codes
* Menu items
* Configuration namespace

The platform core (``platform/``) knows nothing about individual plugins.
Plugins are discovered at startup and mounted dynamically.
"""

from __future__ import annotations

import os
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fastapi import APIRouter


class Plugin(ABC):
    """Abstract base class for all platform plugins.

    Attributes:
        name: Unique plugin identifier (e.g. ``"monitor"``).
        version: Semantic version string.
        description: Short human-readable description.
        dependencies: List of plugin names that must be loaded before this one.
        config_prefix: Environment variable prefix for plugin-specific settings.
            Defaults to ``PLUGIN_{NAME.upper()}_``.
        migration_branch: Optional Alembic branch label for plugin migrations.
            When set, plugin models should use a separate migration branch.
    """

    name: str = ""
    version: str = "0.1.0"
    description: str = ""
    dependencies: list[str] = []
    config_prefix: str = ""
    migration_branch: str | None = None

    # -------------------------------------------------------------------
    # Configuration helpers
    # -------------------------------------------------------------------

    def __init__(self) -> None:
        if not self.config_prefix and self.name:
            self.config_prefix = f"PLUGIN_{self.name.upper()}_"

    def get_config(self, key: str, default: Any = None) -> Any:
        """Read a plugin-specific environment variable.

        The lookup key is ``{config_prefix}{key.upper()}``.
        Example: ``PLUGIN_MONITOR_API_URL`` for a plugin named ``monitor``.
        """
        env_key = f"{self.config_prefix}{key.upper()}"
        return os.getenv(env_key, default)

    # -------------------------------------------------------------------
    # Lifecycle hooks
    # -------------------------------------------------------------------

    @abstractmethod
    def register_routes(self, router: "APIRouter") -> None:
        """Register all API endpoints under the given router.

        The router already carries the global API prefix (e.g. ``/api/v1``).
        Plugins should define their own sub-prefixes via ``APIRouter(prefix=...)``
        and then include them on ``router``.
        """

    def register_models(self) -> list[type[Any]]:
        """Return a list of SQLAlchemy model classes provided by this plugin.

        These models are used by Alembic auto-generation and by the
        ``create_all`` / ``drop_all`` helpers in test fixtures.
        """
        return []

    def register_permissions(self) -> list[str]:
        """Return the permission codes introduced by this plugin.

        The platform will ensure these codes exist in the database
        during startup (creating any that are missing).
        """
        return []

    def register_menus(self) -> list[dict[str, Any]]:
        """Return menu items contributed by this plugin.

        Each dict must contain at minimum:

        * ``title`` (str)
        * ``path`` (str | None)
        * ``icon`` (str | None)
        * ``sort`` (int)
        * ``permission_code`` (str | None)
        * ``children`` (list[dict] | None)

        The platform will merge these into the system menu tree.
        """
        return []

    def register_pages(self) -> list[dict[str, Any]]:
        """Return page metadata for frontend dynamic routing.

        Each dict may contain:

        * ``path`` (str) – relative path under plugin root
        * ``name`` (str) – route name
        * ``title_key`` (str) – i18n key for page title
        * ``nav_title_key`` (str) – i18n key for nav label
        * ``nav_description_key`` (str) – i18n key for nav tooltip
        * ``page_code`` (str) – short code for breadcrumb/telemetry
        * ``permission_code`` (str) – required permission
        * ``section_title_key`` (str) – section i18n key
        * ``section_description_key`` (str) – section description key
        * ``section_path`` (str) – landing path of the section
        * ``nav_icon`` (str | None) – icon identifier
        """
        return []

    def register_admin_configs(self) -> list[Any]:
        """Return ``AdminConfig`` instances for auto-CRUD generation.

        Each config describes a SQLAlchemy model that should receive
        automatically generated list/detail/create/update/delete endpoints.
        The platform will mount these under ``/api/v1/auto/{model_path}``.

        Example::

            from app.platform.admin import AdminConfig

            def register_admin_configs(self):
                return [
                    AdminConfig(
                        model=MyModel,
                        list_fields=["id", "name", "status"],
                        search_fields=["name"],
                    ),
                ]
        """
        return []

    async def seed_data(self, session: Any) -> None:
        """Optional hook to seed plugin-specific baseline data.

        Called during application startup after the system foundation
        has been established.  Plugins that need default rows in the
        database (menus, config, dictionaries) should implement this.
        """

    # -------------------------------------------------------------------
    # Migration hooks (P2-03)
    # -------------------------------------------------------------------

    async def migrate(self, session: Any) -> None:
        """Apply plugin-specific data migrations.

        Called once during startup after all models have been created.
        Plugins that need schema or data upgrades should implement this.
        """

    async def rollback(self, session: Any) -> None:
        """Rollback the last applied plugin-specific migration.

        Called manually via the admin API.  Should reverse the changes
        made by the most recent ``migrate`` call.
        """

    # -------------------------------------------------------------------
    # Lifecycle hooks
    # -------------------------------------------------------------------

    async def on_startup(self) -> None:
        """Optional async hook called after all plugins have been registered."""

    async def on_shutdown(self) -> None:
        """Optional async hook called during application shutdown."""

    async def on_enable(self) -> None:
        """Optional async hook called when the plugin is enabled at runtime."""

    async def on_disable(self) -> None:
        """Optional async hook called when the plugin is disabled at runtime."""
