"""System services."""

from app.services.system.access import build_current_user_access
from app.services.system.auth import authenticate_user, build_current_user_read
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.management import (
    create_system_menu,
    create_system_role,
    create_system_user,
    list_system_menus,
    list_system_roles,
    list_system_users,
    update_system_menu,
    update_system_role,
    update_system_user,
)
from app.services.system.seed import ensure_bootstrap_admin, ensure_system_foundation

__all__ = [
    "authenticate_user",
    "build_current_user_access",
    "build_current_user_read",
    "create_system_menu",
    "create_system_role",
    "create_system_user",
    "ensure_bootstrap_admin",
    "ensure_system_foundation",
    "list_system_menus",
    "list_system_roles",
    "list_system_users",
    "SystemConflictError",
    "SystemNotFoundError",
    "update_system_menu",
    "update_system_role",
    "update_system_user",
]
