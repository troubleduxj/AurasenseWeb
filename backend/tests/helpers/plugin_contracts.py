"""Reusable plugin contract assertions for framework-level extension checks."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from app.platform.plugin import Plugin


def assert_plugin_contract(
    plugin: Plugin,
    *,
    require_menu_page_alignment: bool = False,
) -> None:
    """Validate the minimum route/menu/page contract for a platform plugin."""
    permissions = plugin.register_permissions()
    permission_codes = set(permissions)
    menus = plugin.register_menus()
    pages = plugin.register_pages()

    assert plugin.name, "Plugin name must not be empty"
    assert plugin.version, f"Plugin {plugin.name} must declare a version"

    for permission in permissions:
        assert isinstance(permission, str) and permission.strip(), (
            f"Plugin {plugin.name} contains an invalid permission code"
        )
        assert ":" in permission, (
            f"Plugin {plugin.name} permission should use namespaced code: {permission}"
        )

    page_menus = collect_page_menus(menus)
    page_route_names = {str(menu.get("route_name")) for menu in page_menus if menu.get("route_name")}
    page_permission_codes = {
        str(menu.get("permission_code")) for menu in page_menus if menu.get("permission_code")
    }

    validate_plugin_menus(plugin.name, menus, permission_codes)
    validate_plugin_pages(
        plugin.name,
        pages,
        permission_codes,
        page_route_names=page_route_names,
        page_permission_codes=page_permission_codes,
        require_menu_page_alignment=require_menu_page_alignment,
    )


def collect_page_menus(menus: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Flatten page menus so page metadata can be compared with menu metadata."""
    result: list[dict[str, Any]] = []
    for menu in menus:
        if menu.get("menu_type") == "page":
            result.append(menu)
        children = menu.get("children") or []
        if children:
            result.extend(collect_page_menus(children))
    return result


def validate_plugin_menus(
    plugin_name: str,
    menus: list[dict[str, Any]],
    permission_codes: set[str],
) -> None:
    for menu in menus:
        assert menu.get("code"), f"Plugin {plugin_name} menu must define code"
        assert menu.get("title"), f"Plugin {plugin_name} menu must define title"
        assert menu.get("menu_type") in {"directory", "page", "button"}, (
            f"Plugin {plugin_name} menu has unsupported menu_type: {menu.get('menu_type')}"
        )

        permission_code = menu.get("permission_code")
        if permission_code:
            assert permission_code in permission_codes, (
                f"Plugin {plugin_name} menu permission {permission_code} "
                "is not declared in register_permissions()"
            )

        if menu.get("menu_type") in {"directory", "page"}:
            path = menu.get("path")
            assert isinstance(path, str) and path.startswith("/"), (
                f"Plugin {plugin_name} menu path must be absolute: {path}"
            )
            route_name = menu.get("route_name")
            assert isinstance(route_name, str) and route_name.strip(), (
                f"Plugin {plugin_name} menu route_name must not be empty"
            )

        children = menu.get("children") or []
        assert isinstance(children, list), (
            f"Plugin {plugin_name} menu children must be a list when provided"
        )
        validate_plugin_menus(plugin_name, children, permission_codes)


def validate_plugin_pages(
    plugin_name: str,
    pages: list[dict[str, Any]],
    permission_codes: set[str],
    *,
    page_route_names: set[str],
    page_permission_codes: set[str],
    require_menu_page_alignment: bool,
) -> None:
    seen_names: set[str] = set()

    for page in pages:
        for field in (
            "path",
            "name",
            "title_key",
            "nav_title_key",
            "nav_description_key",
            "page_code",
            "permission_code",
            "section_title_key",
            "section_description_key",
            "section_path",
        ):
            assert page.get(field), f"Plugin {plugin_name} page missing field: {field}"

        assert page["permission_code"] in permission_codes, (
            f"Plugin {plugin_name} page permission {page['permission_code']} "
            "is not declared in register_permissions()"
        )
        assert page["name"] not in seen_names, (
            f"Plugin {plugin_name} page name must be unique: {page['name']}"
        )
        seen_names.add(page["name"])

        if require_menu_page_alignment:
            assert page["name"] in page_route_names, (
                f"Plugin {plugin_name} page {page['name']} is missing a matching page menu route_name"
            )
            assert page["permission_code"] in page_permission_codes, (
                f"Plugin {plugin_name} page permission {page['permission_code']} "
                "is missing from page-type menus"
            )
        assert not str(page["path"]).startswith("/"), (
            f"Plugin {plugin_name} page path should be relative: {page['path']}"
        )
        assert str(page["section_path"]).startswith("/"), (
            f"Plugin {plugin_name} section_path should be absolute: {page['section_path']}"
        )
        assert len(str(page["page_code"])) >= 2, (
            f"Plugin {plugin_name} page_code is too short: {page['page_code']}"
        )
