from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.models.system.menu import SystemMenu
from app.models.system.role import SystemRole
from app.models.system.user import SystemUser
from app.repositories.system import management as management_repository
from app.schemas.system.management import (
    SystemMenuCreate,
    SystemMenuRead,
    SystemMenuUpdate,
    SystemRoleCreate,
    SystemRoleOptionRead,
    SystemRoleRead,
    SystemRoleUpdate,
    SystemUserCreate,
    SystemUserRead,
    SystemUserUpdate,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.operations import record_audit_log


def _build_user_reads(
    users: list[SystemUser],
    roles: list[SystemRole],
    user_role_links: list[object],
) -> list[SystemUserRead]:
    role_map = {role.id: role for role in roles}
    role_ids_by_user: dict[UUID, list[UUID]] = {}
    for link in user_role_links:
        role_ids_by_user.setdefault(link.user_id, []).append(link.role_id)

    return [
        SystemUserRead(
            id=user.id,
            username=user.username,
            display_name=user.display_name,
            email=user.email,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            role_ids=role_ids_by_user.get(user.id, []),
            roles=[
                SystemRoleOptionRead.model_validate(role_map[role_id])
                for role_id in role_ids_by_user.get(user.id, [])
                if role_id in role_map
            ],
        )
        for user in users
    ]


def _build_role_reads(roles: list[SystemRole], role_menu_links: list[object]) -> list[SystemRoleRead]:
    menu_ids_by_role: dict[UUID, list[UUID]] = {}
    for link in role_menu_links:
        menu_ids_by_role.setdefault(link.role_id, []).append(link.menu_id)

    return [
        SystemRoleRead(
            id=role.id,
            code=role.code,
            name=role.name,
            description=role.description,
            enabled=role.enabled,
            is_system=role.is_system,
            menu_ids=menu_ids_by_role.get(role.id, []),
        )
        for role in roles
    ]


def _build_menu_reads(menus: list[SystemMenu]) -> list[SystemMenuRead]:
    title_map = {menu.id: menu.title for menu in menus}
    return [
        SystemMenuRead(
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
            is_visible=menu.is_visible,
            is_enabled=menu.is_enabled,
            parent_title=title_map.get(menu.parent_id) if menu.parent_id else None,
        )
        for menu in menus
    ]


async def list_system_users(session: AsyncSession) -> list[SystemUserRead]:
    users = await management_repository.list_users(session)
    roles = await management_repository.list_roles(session)
    user_role_links = await management_repository.list_user_role_links(session)
    return _build_user_reads(users, roles, user_role_links)


async def create_system_user(
    session: AsyncSession,
    payload: SystemUserCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemUserRead:
    if await management_repository.get_user_by_username(session, payload.username):
        raise SystemConflictError(f"Username '{payload.username}' already exists")
    if payload.email and await management_repository.get_user_by_email(session, payload.email):
        raise SystemConflictError(f"Email '{payload.email}' already exists")

    roles = await _resolve_roles(session, payload.role_ids)
    entity = SystemUser(
        username=payload.username,
        display_name=payload.display_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        is_active=payload.is_active,
        is_superuser=payload.is_superuser,
    )
    await management_repository.add_user(session, entity)
    await management_repository.replace_user_roles(session, entity.id, [role.id for role in roles])
    await record_audit_log(
        session,
        actor=actor,
        module="system.user",
        action="create",
        target_type="system_user",
        target_id=str(entity.id),
        target_name=entity.username,
        message=f"Created system user '{entity.username}'.",
        detail={"role_ids": [str(role.id) for role in roles], "is_superuser": entity.is_superuser},
    )
    await session.commit()
    return await get_system_user_read(session, entity.id)


async def update_system_user(
    session: AsyncSession,
    user_id: UUID,
    payload: SystemUserUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemUserRead:
    entity = await management_repository.get_user(session, user_id)
    if entity is None:
        raise SystemNotFoundError("User not found")

    if payload.display_name is not None:
        entity.display_name = payload.display_name
    if payload.email is not None:
        if payload.email and payload.email != entity.email:
            duplicate = await management_repository.get_user_by_email(session, payload.email)
            if duplicate and duplicate.id != entity.id:
                raise SystemConflictError(f"Email '{payload.email}' already exists")
        entity.email = payload.email
    if payload.password:
        entity.password_hash = hash_password(payload.password)
    if payload.is_active is not None:
        entity.is_active = payload.is_active
    if payload.is_superuser is not None:
        entity.is_superuser = payload.is_superuser
    if payload.role_ids is not None:
        roles = await _resolve_roles(session, payload.role_ids)
        await management_repository.replace_user_roles(session, entity.id, [role.id for role in roles])

    await record_audit_log(
        session,
        actor=actor,
        module="system.user",
        action="update",
        target_type="system_user",
        target_id=str(entity.id),
        target_name=entity.username,
        message=f"Updated system user '{entity.username}'.",
        detail={"updated_fields": sorted(payload.model_dump(exclude_unset=True).keys())},
    )
    await session.commit()
    return await get_system_user_read(session, user_id)


async def get_system_user_read(session: AsyncSession, user_id: UUID) -> SystemUserRead:
    for user in await list_system_users(session):
        if user.id == user_id:
            return user
    raise SystemNotFoundError("User not found")


async def delete_system_user(
    session: AsyncSession,
    user_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await management_repository.get_user(session, user_id)
    if entity is None:
        raise SystemNotFoundError("User not found")
    if actor is not None and actor.id == user_id:
        raise SystemConflictError("Current user cannot be deleted")

    username = entity.username
    await management_repository.delete_user(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.user",
        action="delete",
        target_type="system_user",
        target_id=str(user_id),
        target_name=username,
        message=f"Deleted system user '{username}'.",
        detail={},
    )
    await session.commit()


async def list_system_roles(session: AsyncSession) -> list[SystemRoleRead]:
    roles = await management_repository.list_roles(session)
    role_menu_links = await management_repository.list_role_menu_links(session)
    return _build_role_reads(roles, role_menu_links)


async def create_system_role(
    session: AsyncSession,
    payload: SystemRoleCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemRoleRead:
    if await management_repository.get_role_by_code(session, payload.code):
        raise SystemConflictError(f"Role code '{payload.code}' already exists")

    menus = await _resolve_menus(session, payload.menu_ids)
    entity = SystemRole(
        code=payload.code,
        name=payload.name,
        description=payload.description,
        enabled=payload.enabled,
        is_system=payload.is_system,
    )
    await management_repository.add_role(session, entity)
    await management_repository.replace_role_menus(session, entity.id, [menu.id for menu in menus])
    await record_audit_log(
        session,
        actor=actor,
        module="system.role",
        action="create",
        target_type="system_role",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Created system role '{entity.code}'.",
        detail={"menu_ids": [str(menu.id) for menu in menus], "enabled": entity.enabled},
    )
    await session.commit()
    return await get_system_role_read(session, entity.id)


async def update_system_role(
    session: AsyncSession,
    role_id: UUID,
    payload: SystemRoleUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemRoleRead:
    entity = await management_repository.get_role(session, role_id)
    if entity is None:
        raise SystemNotFoundError("Role not found")

    if payload.name is not None:
        entity.name = payload.name
    if payload.description is not None:
        entity.description = payload.description
    if payload.enabled is not None:
        entity.enabled = payload.enabled
    if payload.is_system is not None:
        entity.is_system = payload.is_system
    if payload.menu_ids is not None:
        menus = await _resolve_menus(session, payload.menu_ids)
        await management_repository.replace_role_menus(session, entity.id, [menu.id for menu in menus])

    await record_audit_log(
        session,
        actor=actor,
        module="system.role",
        action="update",
        target_type="system_role",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Updated system role '{entity.code}'.",
        detail={"updated_fields": sorted(payload.model_dump(exclude_unset=True).keys())},
    )
    await session.commit()
    return await get_system_role_read(session, role_id)


async def get_system_role_read(session: AsyncSession, role_id: UUID) -> SystemRoleRead:
    for role in await list_system_roles(session):
        if role.id == role_id:
            return role
    raise SystemNotFoundError("Role not found")


async def delete_system_role(
    session: AsyncSession,
    role_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await management_repository.get_role(session, role_id)
    if entity is None:
        raise SystemNotFoundError("Role not found")
    if entity.is_system:
        raise SystemConflictError("System role cannot be deleted")
    linked_user_count = await management_repository.count_users_by_role(session, role_id)
    if linked_user_count > 0:
        raise SystemConflictError("Role is assigned to users and cannot be deleted")

    role_code = entity.code
    await management_repository.delete_role(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.role",
        action="delete",
        target_type="system_role",
        target_id=str(role_id),
        target_name=role_code,
        message=f"Deleted system role '{role_code}'.",
        detail={},
    )
    await session.commit()


async def list_system_menus(session: AsyncSession) -> list[SystemMenuRead]:
    menus = await management_repository.list_menus(session)
    return _build_menu_reads(menus)


async def create_system_menu(
    session: AsyncSession,
    payload: SystemMenuCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemMenuRead:
    if await management_repository.get_menu_by_code(session, payload.code):
        raise SystemConflictError(f"Menu code '{payload.code}' already exists")

    if payload.parent_id is not None and await management_repository.get_menu(session, payload.parent_id) is None:
        raise SystemNotFoundError("Parent menu not found")

    entity = SystemMenu(**payload.model_dump())
    await management_repository.add_menu(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.menu",
        action="create",
        target_type="system_menu",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Created system menu '{entity.code}'.",
        detail={"path": entity.path, "menu_type": entity.menu_type},
    )
    await session.commit()
    return await get_system_menu_read(session, entity.id)


async def update_system_menu(
    session: AsyncSession,
    menu_id: UUID,
    payload: SystemMenuUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemMenuRead:
    entity = await management_repository.get_menu(session, menu_id)
    if entity is None:
        raise SystemNotFoundError("Menu not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "parent_id" in update_data:
        parent_id = update_data["parent_id"]
        if parent_id == menu_id:
            raise SystemConflictError("Menu cannot be its own parent")
        if parent_id is not None and await management_repository.get_menu(session, parent_id) is None:
            raise SystemNotFoundError("Parent menu not found")

    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.menu",
        action="update",
        target_type="system_menu",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Updated system menu '{entity.code}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    return await get_system_menu_read(session, menu_id)


async def get_system_menu_read(session: AsyncSession, menu_id: UUID) -> SystemMenuRead:
    for menu in await list_system_menus(session):
        if menu.id == menu_id:
            return menu
    raise SystemNotFoundError("Menu not found")


async def delete_system_menu(
    session: AsyncSession,
    menu_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await management_repository.get_menu(session, menu_id)
    if entity is None:
        raise SystemNotFoundError("Menu not found")
    child_count = await management_repository.count_child_menus(session, menu_id)
    if child_count > 0:
        raise SystemConflictError("Menu with child nodes cannot be deleted")

    menu_code = entity.code
    await management_repository.delete_menu(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.menu",
        action="delete",
        target_type="system_menu",
        target_id=str(menu_id),
        target_name=menu_code,
        message=f"Deleted system menu '{menu_code}'.",
        detail={},
    )
    await session.commit()


async def _resolve_roles(session: AsyncSession, role_ids: list[UUID]) -> list[SystemRole]:
    roles: list[SystemRole] = []
    for role_id in role_ids:
        role = await management_repository.get_role(session, role_id)
        if role is None:
            raise SystemNotFoundError("Role not found")
        roles.append(role)
    return roles


async def _resolve_menus(session: AsyncSession, menu_ids: list[UUID]) -> list[SystemMenu]:
    menus: list[SystemMenu] = []
    for menu_id in menu_ids:
        menu = await management_repository.get_menu(session, menu_id)
        if menu is None:
            raise SystemNotFoundError("Menu not found")
        menus.append(menu)
    return menus
