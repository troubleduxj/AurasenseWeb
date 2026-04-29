from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.menu import SystemMenu
from app.models.system.relations import SystemRoleMenu, SystemUserRole
from app.models.system.role import SystemRole
from app.models.system.user import SystemUser


async def list_roles_for_user(session: AsyncSession, user_id: UUID) -> list[SystemRole]:
    statement = (
        select(SystemRole)
        .join(SystemUserRole, SystemUserRole.role_id == SystemRole.id)
        .where(SystemUserRole.user_id == user_id, SystemRole.enabled.is_(True))
        .order_by(SystemRole.name.asc())
    )
    return list((await session.scalars(statement)).unique().all())


async def list_accessible_menus(session: AsyncSession, user: SystemUser) -> list[SystemMenu]:
    if user.is_superuser:
        statement = select(SystemMenu).where(SystemMenu.is_enabled.is_(True)).order_by(
            SystemMenu.sort.asc(),
            SystemMenu.title.asc(),
        )
        return list((await session.scalars(statement)).unique().all())

    statement = (
        select(SystemMenu)
        .join(SystemRoleMenu, SystemRoleMenu.menu_id == SystemMenu.id)
        .join(SystemUserRole, SystemUserRole.role_id == SystemRoleMenu.role_id)
        .where(SystemUserRole.user_id == user.id, SystemMenu.is_enabled.is_(True))
        .order_by(SystemMenu.sort.asc(), SystemMenu.title.asc())
        .distinct()
    )
    return list((await session.scalars(statement)).unique().all())
