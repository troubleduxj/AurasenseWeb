"""Plugin discovery, dependency resolution and mounting.

The registry scans ``app/plugins/`` for importable modules, validates that
each exports a ``Plugin`` subclass, topologically sorts them by dependency,
and then mounts routes / models / permissions / menus.
"""

from __future__ import annotations

import importlib
import logging
import pkgutil
from importlib.metadata import entry_points as _entry_points
from typing import TYPE_CHECKING, Any

from app.core.config import settings
from app.core.exceptions import InternalServerError
from app.platform.plugin import Plugin

if TYPE_CHECKING:
    from fastapi import APIRouter
    from sqlalchemy.ext.asyncio import AsyncSession


class PluginRegistry:
    """Holds discovered plugins and orchestrates their lifecycle."""

    def __init__(self) -> None:
        self._plugins: list[Plugin] = []
        self._by_name: dict[str, Plugin] = {}

    # -------------------------------------------------------------------
    # Discovery
    # -------------------------------------------------------------------

    def discover(self, package_name: str = "app.plugins") -> list[Plugin]:
        """Scan local package and entry-points for ``Plugin`` instances.

        A valid plugin module must define ``plugin = SomePlugin()`` at module
        level (local source) **or** expose an entry point in the
        ``monitor_platform.plugins`` group (pip-installed).
        """
        plugins: list[Plugin] = []

        # 1. Local source discovery (legacy)
        try:
            package = importlib.import_module(package_name)
            prefix = package.__name__ + "."
            for _, module_name, is_pkg in pkgutil.iter_modules(
                getattr(package, "__path__", []), prefix
            ):
                target = module_name if is_pkg else module_name
                try:
                    module = importlib.import_module(target)
                except Exception as exc:
                    # Log but do not crash – a broken plugin should not kill the app.
                    import logging

                    logging.getLogger("platform.plugins").warning(
                        "Failed to import plugin module %s: %s", module_name, exc
                    )
                    continue

                plugin_instance = getattr(module, "plugin", None)
                if isinstance(plugin_instance, Plugin):
                    plugins.append(plugin_instance)
        except ImportError:
            pass

        # 2. Entry-point discovery (pip-installed plugins)
        try:
            eps = _entry_points(group="monitor_platform.plugins")
            for ep in eps:
                if any(p.name == ep.name for p in plugins):
                    continue  # Local source wins
                try:
                    cls = ep.load()
                    if isinstance(cls, type) and issubclass(cls, Plugin):
                        plugins.append(cls())
                except Exception as exc:
                    import logging

                    logging.getLogger("platform.plugins").warning(
                        "Failed to load entry-point plugin %s: %s", ep.name, exc
                    )
        except Exception as exc:
            import logging

            logging.getLogger("platform.plugins").warning(
                "Failed to scan entry points: %s", exc
            )

        return plugins

    def load(self, plugin_names: list[str] | None = None) -> None:
        """Discover plugins, optionally filter by name, then resolve dependencies.

        If ``plugin_names`` is ``None`` all discovered plugins are loaded.
        If it is a list, only plugins whose ``name`` appears in the list are
        kept (missing names are silently ignored).

        Database-aware filtering (enabled/disabled) is performed by
        :meth:`sync_with_db` which should be called after ``load``.
        """
        discovered = self.discover()

        if plugin_names is not None:
            discovered = [p for p in discovered if p.name in plugin_names]

        self._plugins = _topological_sort(discovered)
        self._by_name = {p.name: p for p in self._plugins}

        missing = set()
        for p in self._plugins:
            for dep in p.dependencies:
                if dep not in self._by_name:
                    missing.add(dep)
        if missing:
            raise InternalServerError(f"Plugin dependencies missing: {sorted(missing)}")

    async def sync_with_db(self, session: "AsyncSession") -> None:
        """Synchronise discovered plugins with the ``PlatformPluginState`` table.

        * Creates missing rows for newly-discovered plugins.
        * Removes plugins whose ``enabled`` flag is ``False`` from the active set.

        If the table does not exist yet (e.g. before Alembic migration) the
        call is skipped with a warning so that startup is not blocked.
        """
        from app.models.system.plugin_state import PlatformPluginState
        from sqlalchemy import select
        from sqlalchemy.exc import ProgrammingError

        try:
            result = await session.execute(
                select(PlatformPluginState).where(
                    PlatformPluginState.name.in_([p.name for p in self._plugins])
                )
            )
            existing = {s.name: s for s in result.scalars().all()}
        except ProgrammingError as exc:
            if "platform_plugin_states" in str(exc):
                logging.getLogger("platform.plugins").warning(
                    "PlatformPluginState table not found; skipping sync_with_db. "
                    "Run 'alembic upgrade head' to create it."
                )
                return
            raise

        to_remove: list[str] = []
        for plugin in self._plugins:
            state = existing.get(plugin.name)
            if state is None:
                # Auto-register newly discovered plugin
                state = PlatformPluginState(
                    name=plugin.name,
                    version=plugin.version,
                    description=plugin.description,
                    enabled=True,
                    migration_branch=getattr(plugin, "migration_branch", None),
                )
                session.add(state)
                await session.flush()
                logging.getLogger("platform.plugins").info(
                    "Auto-registered plugin %s v%s", plugin.name, plugin.version
                )
            else:
                # Update metadata if plugin code changed
                if state.version != plugin.version:
                    state.version = plugin.version
                if state.description != plugin.description:
                    state.description = plugin.description
                if not state.enabled:
                    to_remove.append(plugin.name)

        if to_remove:
            self._plugins = [p for p in self._plugins if p.name not in to_remove]
            self._by_name = {p.name: p for p in self._plugins}
            logging.getLogger("platform.plugins").info(
                "Disabled plugins removed from active set: %s", sorted(to_remove)
            )

        await session.commit()

    async def run_migrations(self, session: "AsyncSession") -> dict[str, str]:
        """Call ``migrate()`` on every loaded plugin.

        Returns a mapping of plugin name -> migration result ("ok" or error text).
        """
        results: dict[str, str] = {}
        from app.models.system.plugin_state import PlatformPluginState
        from sqlalchemy import select

        for plugin in self._plugins:
            try:
                await plugin.migrate(session)
                # Update migration version in state table
                result = await session.execute(
                    select(PlatformPluginState).where(
                        PlatformPluginState.name == plugin.name
                    )
                )
                state = result.scalar_one_or_none()
                if state is not None:
                    state.migration_version = plugin.version
                results[plugin.name] = "ok"
            except Exception as exc:  # noqa: BLE001
                results[plugin.name] = f"{type(exc).__name__}: {exc}"
                logging.getLogger("platform.plugins").warning(
                    "Migration failed for plugin %s: %s", plugin.name, exc
                )
        await session.commit()
        return results

    # -------------------------------------------------------------------
    # Accessors
    # -------------------------------------------------------------------

    @property
    def plugins(self) -> list[Plugin]:
        return list(self._plugins)

    def get(self, name: str) -> Plugin | None:
        return self._by_name.get(name)

    # -------------------------------------------------------------------
    # Mounting helpers
    # -------------------------------------------------------------------

    def mount_routes(self, router: "APIRouter") -> None:
        for plugin in self._plugins:
            plugin.register_routes(router)

    def collect_models(self) -> list[type]:
        models: list[type] = []
        for plugin in self._plugins:
            models.extend(plugin.register_models())
        return models

    def collect_permissions(self) -> list[str]:
        perms: list[str] = []
        for plugin in self._plugins:
            perms.extend(plugin.register_permissions())
        return perms

    def collect_menus(self) -> list[dict]:
        menus: list[dict] = []
        for plugin in self._plugins:
            menus.extend(plugin.register_menus())
        return menus

    def collect_admin_configs(self) -> list[Any]:
        configs: list[Any] = []
        for plugin in self._plugins:
            configs.extend(plugin.register_admin_configs())
        return configs

    async def seed_data(self, session: Any) -> None:
        """Call ``seed_data`` on every loaded plugin."""
        for plugin in self._plugins:
            await plugin.seed_data(session)

    async def startup(self) -> None:
        for plugin in self._plugins:
            await plugin.on_startup()

    async def shutdown(self) -> None:
        for plugin in reversed(self._plugins):
            await plugin.on_shutdown()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _topological_sort(plugins: list[Plugin]) -> list[Plugin]:
    """Kahn's algorithm for topological sorting by plugin dependencies."""
    by_name = {p.name: p for p in plugins}
    in_degree: dict[str, int] = {p.name: 0 for p in plugins}
    dependents: dict[str, list[str]] = {p.name: [] for p in plugins}

    for p in plugins:
        for dep in p.dependencies:
            if dep in by_name:
                in_degree[p.name] += 1
                dependents[dep].append(p.name)

    queue = [name for name, deg in in_degree.items() if deg == 0]
    result: list[Plugin] = []

    while queue:
        name = queue.pop(0)
        result.append(by_name[name])
        for dependent in dependents[name]:
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                queue.append(dependent)

    if len(result) != len(plugins):
        raise InternalServerError("Circular plugin dependency detected")

    return result


# Singleton used by the application
registry = PluginRegistry()
