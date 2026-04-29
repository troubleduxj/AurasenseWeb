"""System repositories."""

from app.repositories.system.access import list_accessible_menus, list_roles_for_user
from app.repositories.system.auth import get_user_by_id, get_user_by_username
from app.repositories.system.departments import add_department, get_department, get_department_by_code, list_departments
from app.repositories.system.management import (
    add_menu,
    add_role,
    add_user,
    get_menu,
    get_menu_by_code,
    get_role,
    get_role_by_code,
    get_user,
    list_menus,
    list_role_menu_links,
    list_roles,
    list_user_role_links,
    list_users,
    replace_role_menus,
    replace_user_roles,
)

__all__ = [
    "add_menu",
    "add_department",
    "add_role",
    "add_user",
    "get_department",
    "get_department_by_code",
    "get_menu",
    "get_menu_by_code",
    "get_role",
    "get_role_by_code",
    "get_user",
    "get_user_by_id",
    "get_user_by_username",
    "list_accessible_menus",
    "list_departments",
    "list_menus",
    "list_role_menu_links",
    "list_roles_for_user",
    "list_roles",
    "list_user_role_links",
    "list_users",
    "replace_role_menus",
    "replace_user_roles",
]
