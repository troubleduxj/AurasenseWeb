from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.menu import SystemMenu
from app.models.system.user import SystemUser
from app.repositories.system.access import list_accessible_menus, list_roles_for_user
from app.schemas.system.access import CurrentUserAccessRead, SystemMenuNodeRead, SystemRoleSummaryRead


def _build_menu_tree(menus: list[SystemMenu]) -> list[SystemMenuNodeRead]:
    visible_menus = sorted(
        [menu for menu in menus if menu.is_visible and menu.menu_type != "button"],
        key=lambda item: (str(item.parent_id or ""), item.sort, item.title),
    )

    nodes = {
        menu.id: SystemMenuNodeRead(
            id=menu.id,
            parent_id=menu.parent_id,
            code=menu.code,
            title=menu.title,
            description=menu.description,
            path=menu.path,
            route_name=menu.route_name,
            component=menu.component,
            redirect=menu.redirect,
            icon=menu.icon,
            permission_code=menu.permission_code,
            menu_type=menu.menu_type,
            sort=menu.sort,
        )
        for menu in visible_menus
    }

    roots: list[SystemMenuNodeRead] = []
    for menu in visible_menus:
        node = nodes[menu.id]
        if menu.parent_id and menu.parent_id in nodes:
            nodes[menu.parent_id].children.append(node)
        else:
            roots.append(node)

    return roots


async def build_current_user_access(
    session: AsyncSession,
    user: SystemUser,
) -> CurrentUserAccessRead:
    roles = await list_roles_for_user(session, user.id)
    menus = await list_accessible_menus(session, user)
    permissions = sorted(
        {
            menu.permission_code
            for menu in menus
            if menu.permission_code and menu.is_enabled
        },
    )

    return CurrentUserAccessRead(
        roles=[SystemRoleSummaryRead.model_validate(role) for role in roles],
        permissions=permissions,
        menus=_build_menu_tree(menus),
    )
