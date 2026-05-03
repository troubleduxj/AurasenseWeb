from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.menu import SystemMenu
from app.models.system.relations import SystemRoleMenu, SystemUserRole
from app.models.system.role import SystemRole
from app.models.system.user import SystemUser


async def list_users(session: AsyncSession) -> list[SystemUser]:
    statement = select(SystemUser).order_by(SystemUser.username.asc())
    return list((await session.scalars(statement)).all())


async def get_user(session: AsyncSession, user_id: UUID) -> SystemUser | None:
    return await session.get(SystemUser, user_id)


async def get_user_by_username(session: AsyncSession, username: str) -> SystemUser | None:
    statement = select(SystemUser).where(SystemUser.username == username)
    return await session.scalar(statement)


async def get_user_by_email(session: AsyncSession, email: str) -> SystemUser | None:
    statement = select(SystemUser).where(SystemUser.email == email)
    return await session.scalar(statement)


async def add_user(session: AsyncSession, entity: SystemUser) -> SystemUser:
    session.add(entity)
    await session.flush()
    return entity


async def delete_user(session: AsyncSession, entity: SystemUser) -> None:
    await session.delete(entity)
    await session.flush()


async def list_roles(session: AsyncSession) -> list[SystemRole]:
    statement = select(SystemRole).order_by(SystemRole.name.asc())
    return list((await session.scalars(statement)).all())


async def get_role(session: AsyncSession, role_id: UUID) -> SystemRole | None:
    return await session.get(SystemRole, role_id)


async def get_role_by_code(session: AsyncSession, code: str) -> SystemRole | None:
    statement = select(SystemRole).where(SystemRole.code == code)
    return await session.scalar(statement)


async def add_role(session: AsyncSession, entity: SystemRole) -> SystemRole:
    session.add(entity)
    await session.flush()
    return entity


async def delete_role(session: AsyncSession, entity: SystemRole) -> None:
    await session.delete(entity)
    await session.flush()


async def list_menus(session: AsyncSession) -> list[SystemMenu]:
    statement = select(SystemMenu).order_by(SystemMenu.sort.asc(), SystemMenu.title.asc())
    return list((await session.scalars(statement)).all())


async def get_menu(session: AsyncSession, menu_id: UUID) -> SystemMenu | None:
    return await session.get(SystemMenu, menu_id)


async def get_menu_by_code(session: AsyncSession, code: str) -> SystemMenu | None:
    statement = select(SystemMenu).where(SystemMenu.code == code)
    return await session.scalar(statement)


async def add_menu(session: AsyncSession, entity: SystemMenu) -> SystemMenu:
    session.add(entity)
    await session.flush()
    return entity


async def delete_menu(session: AsyncSession, entity: SystemMenu) -> None:
    await session.delete(entity)
    await session.flush()


async def list_user_role_links(session: AsyncSession) -> list[SystemUserRole]:
    statement = select(SystemUserRole)
    return list((await session.scalars(statement)).all())


async def list_role_menu_links(session: AsyncSession) -> list[SystemRoleMenu]:
    statement = select(SystemRoleMenu)
    return list((await session.scalars(statement)).all())


async def count_users_by_role(session: AsyncSession, role_id: UUID) -> int:
    statement = select(SystemUserRole).where(SystemUserRole.role_id == role_id)
    return len(list((await session.scalars(statement)).all()))


async def count_child_menus(session: AsyncSession, menu_id: UUID) -> int:
    statement = select(SystemMenu).where(SystemMenu.parent_id == menu_id)
    return len(list((await session.scalars(statement)).all()))


async def replace_user_roles(session: AsyncSession, user_id: UUID, role_ids: list[UUID]) -> None:
    await session.execute(delete(SystemUserRole).where(SystemUserRole.user_id == user_id))
    for role_id in role_ids:
        session.add(SystemUserRole(user_id=user_id, role_id=role_id))
    await session.flush()


async def replace_role_menus(session: AsyncSession, role_id: UUID, menu_ids: list[UUID]) -> None:
    await session.execute(delete(SystemRoleMenu).where(SystemRoleMenu.role_id == role_id))
    for menu_id in menu_ids:
        session.add(SystemRoleMenu(role_id=role_id, menu_id=menu_id))
    await session.flush()
