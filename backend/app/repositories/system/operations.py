from __future__ import annotations

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.audit_log import SystemAuditLog
from app.models.system.config_entry import SystemConfigEntry


async def list_config_entries(
    session: AsyncSession,
    *,
    category: str | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemConfigEntry]:
    statement = select(SystemConfigEntry)

    if category:
        statement = statement.where(SystemConfigEntry.category == category)
    if enabled is not None:
        statement = statement.where(SystemConfigEntry.enabled == enabled)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                SystemConfigEntry.key.ilike(pattern),
                SystemConfigEntry.name.ilike(pattern),
                SystemConfigEntry.description.ilike(pattern),
                SystemConfigEntry.value.ilike(pattern),
            ),
        )

    statement = statement.order_by(
        SystemConfigEntry.category.asc(),
        SystemConfigEntry.sort.asc(),
        SystemConfigEntry.key.asc(),
    )
    return list((await session.scalars(statement)).all())


async def get_config_entry(session: AsyncSession, entry_id) -> SystemConfigEntry | None:
    return await session.get(SystemConfigEntry, entry_id)


async def get_config_by_key(session: AsyncSession, key: str) -> SystemConfigEntry | None:
    statement = select(SystemConfigEntry).where(SystemConfigEntry.key == key)
    return await session.scalar(statement)


async def add_config_entry(session: AsyncSession, entity: SystemConfigEntry) -> SystemConfigEntry:
    session.add(entity)
    await session.flush()
    return entity


async def list_audit_logs(
    session: AsyncSession,
    *,
    module: str | None = None,
    action: str | None = None,
    status: str | None = None,
    actor: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    keyword: str | None = None,
    limit: int = 200,
) -> list[SystemAuditLog]:
    statement = select(SystemAuditLog)

    if module:
        statement = statement.where(SystemAuditLog.module == module)
    if action:
        statement = statement.where(SystemAuditLog.action == action)
    if status:
        statement = statement.where(SystemAuditLog.status == status)
    if actor:
        statement = statement.where(SystemAuditLog.actor_username.ilike(f"%{actor}%"))
    if target_type:
        statement = statement.where(SystemAuditLog.target_type == target_type)
    if target_id:
        statement = statement.where(SystemAuditLog.target_id == target_id)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                SystemAuditLog.message.ilike(pattern),
                SystemAuditLog.target_name.ilike(pattern),
                SystemAuditLog.target_id.ilike(pattern),
                SystemAuditLog.action.ilike(pattern),
                SystemAuditLog.module.ilike(pattern),
            ),
        )

    statement = statement.order_by(SystemAuditLog.created_at.desc()).limit(limit)
    return list((await session.scalars(statement)).all())


async def add_audit_log(session: AsyncSession, entity: SystemAuditLog) -> SystemAuditLog:
    session.add(entity)
    await session.flush()
    return entity
