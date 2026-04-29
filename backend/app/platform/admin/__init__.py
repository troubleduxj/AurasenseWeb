"""Admin platform module – model registration and auto-CRUD support."""

from .auto_crud import generate_crud_router, GenericCrudService
from .permission_registry import (
    get_all_plugin_permissions,
    PermissionDefinition,
    PermissionRegistry,
)
from .registry import AdminConfig, AdminRegistry, register_admin

__all__ = [
    "AdminConfig",
    "AdminRegistry",
    "generate_crud_router",
    "GenericCrudService",
    "get_all_plugin_permissions",
    "PermissionDefinition",
    "PermissionRegistry",
    "register_admin",
]
