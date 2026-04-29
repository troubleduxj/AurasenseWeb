"""Permission registry for automatic permission code registration.

This module provides automatic synchronization of permission codes from
registered AdminConfig instances to the database.

Example:
    # Permissions are auto-registered when admin configs are created
    registry = PermissionRegistry()
    registry.collect_from_admin_registry()
    await registry.sync_to_db(session)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.menu import SystemMenu
from app.platform.admin.registry import AdminRegistry

if TYPE_CHECKING:
    from app.platform.admin.registry import AdminConfig


@dataclass
class PermissionDefinition:
    """Definition of a permission code to be registered."""

    code: str
    name: str
    description: str
    domain: str
    resource: str
    action: str


@dataclass
class PermissionRegistry:
    """Registry for collecting and synchronizing permission codes.

    This registry collects permission codes from all registered AdminConfig
    instances and provides methods to sync them to the database.
    """

    _permissions: dict[str, PermissionDefinition] = field(default_factory=dict)

    def collect_from_admin_registry(
        self, admin_registry: AdminRegistry | None = None
    ) -> list[PermissionDefinition]:
        """Collect all permission codes from registered admin configs.

        Args:
            admin_registry: Optional AdminRegistry instance. Uses singleton if None.

        Returns:
            List of permission definitions collected.
        """
        registry = admin_registry or AdminRegistry()
        configs = list(registry.all())

        permissions: list[PermissionDefinition] = []

        for config in configs:
            perms = self._extract_permissions(config)
            permissions.extend(perms)

        # Store in internal dict for deduplication
        for perm in permissions:
            self._permissions[perm.code] = perm

        return permissions

    def _extract_permissions(self, config: AdminConfig) -> list[PermissionDefinition]:
        """Extract permission definitions from a single AdminConfig."""
        permission_codes = config.get_permission_codes()
        model_name = config.model.__name__

        # Derive domain from model module
        module_parts = config.model.__module__.split(".")
        domain = "system"
        for part in module_parts:
            if part in ("monitor", "system"):
                domain = part
                break

        # Convert model name to readable name
        readable_name = self._to_readable_name(model_name)

        permissions: list[PermissionDefinition] = []

        action_names = {
            "view": "查看",
            "create": "创建",
            "update": "更新",
            "delete": "删除",
        }

        for action, code in permission_codes.items():
            perm = PermissionDefinition(
                code=code,
                name=f"{readable_name}-{action_names.get(action, action)}",
                description=f"{action_names.get(action, action)} {readable_name} 的权限",
                domain=domain,
                resource=model_name,
                action=action,
            )
            permissions.append(perm)

        return permissions

    @staticmethod
    def _to_readable_name(name: str) -> str:
        """Convert CamelCase to readable Chinese name."""
        # Common model name mappings
        mappings = {
            "Device": "设备",
            "DeviceField": "设备字段",
            "DeviceType": "设备类型",
            "Datasource": "数据源",
            "AlarmRule": "告警规则",
            "AlarmRecord": "告警记录",
            "SystemUser": "系统用户",
            "SystemRole": "系统角色",
            "SystemMenu": "系统菜单",
            "SystemDepartment": "系统部门",
            "SystemConfig": "系统配置",
            "SystemAuditLog": "审计日志",
            "SystemSession": "会话管理",
            "SystemDictType": "字典类型",
            "SystemDictData": "字典数据",
        }

        # Remove common prefixes/suffixes
        clean_name = name.replace("System", "").replace("Monitor", "")

        if clean_name in mappings:
            return mappings[clean_name]

        # Fallback: convert CamelCase to space-separated
        result = []
        for i, char in enumerate(clean_name):
            if char.isupper() and i > 0:
                result.append(" ")
            result.append(char)
        return "".join(result)

    def get_permissions(self) -> list[PermissionDefinition]:
        """Get all collected permission definitions."""
        return list(self._permissions.values())

    def get_permission_codes(self) -> list[str]:
        """Get all permission code strings."""
        return list(self._permissions.keys())

    async def sync_to_db(
        self,
        session: AsyncSession,
        parent_menu_id: UUID | None = None,
    ) -> dict[str, UUID]:
        """Synchronize collected permissions to database as menu items.

        Each permission code is registered as a 'button' type menu item
        so it can be assigned to roles.

        Args:
            session: Database session
            parent_menu_id: Optional parent menu ID for grouping

        Returns:
            Mapping of permission codes to their menu IDs
        """
        result: dict[str, UUID] = {}

        for code, perm in self._permissions.items():
            # Check if permission already exists
            existing = await session.execute(
                select(SystemMenu).where(SystemMenu.permission_code == perm.code)
            )
            menu = existing.scalar_one_or_none()

            if menu is None:
                # Create new menu entry for this permission
                menu = SystemMenu(
                    id=uuid4(),
                    parent_id=parent_menu_id,
                    code=perm.code.replace(":", "_"),
                    title=perm.name,
                    path=None,
                    route_name=None,
                    component=None,
                    redirect=None,
                    icon=None,
                    permission_code=perm.code,
                    menu_type="button",
                    sort=0,
                    is_visible=False,
                    is_enabled=True,
                    description=perm.description,
                )
                session.add(menu)
                await session.flush()

            result[code] = menu.id

        await session.commit()
        return result

    async def get_or_create_permission_menu(
        self,
        session: AsyncSession,
        domain: str,
        title: str,
        sort: int = 100,
    ) -> SystemMenu:
        """Get or create a parent menu for grouping permissions.

        Args:
            session: Database session
            domain: Domain name (e.g., 'monitor', 'system')
            title: Menu title
            sort: Sort order

        Returns:
            The parent menu entity
        """
        code = f"{domain}_permissions"

        result = await session.execute(
            select(SystemMenu).where(SystemMenu.code == code)
        )
        menu = result.scalar_one_or_none()

        if menu is None:
            menu = SystemMenu(
                id=uuid4(),
                parent_id=None,
                code=code,
                title=title,
                path=None,
                route_name=None,
                component=None,
                redirect=None,
                icon="shield",
                permission_code=None,
                menu_type="directory",
                sort=sort,
                is_visible=False,
                is_enabled=True,
                description=f"{title} 权限分组",
            )
            session.add(menu)
            await session.flush()

        return menu


def get_all_plugin_permissions(
    admin_registry: AdminRegistry | None = None,
) -> list[str]:
    """Convenience function to get all permission codes from plugins.

    This function is used by PluginRegistry to collect permissions.

    Args:
        admin_registry: Optional AdminRegistry instance

    Returns:
        List of all permission code strings
    """
    registry = PermissionRegistry()
    registry.collect_from_admin_registry(admin_registry)
    return registry.get_permission_codes()
