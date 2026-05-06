from __future__ import annotations

from datetime import datetime

from sqlalchemy import and_, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.admin_import_batch import AdminImportBatch, AdminImportBatchEvent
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
                SystemConfigEntry.category.ilike(pattern),
                SystemConfigEntry.description.ilike(pattern),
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


async def get_admin_import_batch_by_task_id(
    session: AsyncSession,
    task_id: str,
) -> AdminImportBatch | None:
    statement = select(AdminImportBatch).where(AdminImportBatch.task_id == task_id)
    return await session.scalar(statement)


async def list_admin_import_batch_events(
    session: AsyncSession,
    *,
    batch_id: str,
    limit: int = 100,
) -> list[AdminImportBatchEvent]:
    statement = (
        select(AdminImportBatchEvent)
        .where(AdminImportBatchEvent.batch_id == batch_id)
        .order_by(AdminImportBatchEvent.created_at.asc())
        .limit(limit)
    )
    return list((await session.scalars(statement)).all())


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
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[SystemAuditLog], int]:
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

    count_statement = select(func.count()).select_from(statement.subquery())
    total = int((await session.scalar(count_statement)) or 0)

    offset = max(0, (page - 1) * page_size)
    statement = statement.order_by(SystemAuditLog.created_at.desc()).offset(offset).limit(page_size)
    return list((await session.scalars(statement)).all()), total


async def add_audit_log(session: AsyncSession, entity: SystemAuditLog) -> SystemAuditLog:
    session.add(entity)
    await session.flush()
    return entity


async def list_admin_import_batches(
    session: AsyncSession,
    *,
    resource: str | None = None,
    status: str | None = None,
    dry_run: bool | None = None,
    actor: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AdminImportBatch], int]:
    statement = select(AdminImportBatch)

    if resource:
        statement = statement.where(AdminImportBatch.resource == resource)
    if status:
        statement = statement.where(AdminImportBatch.status == status)
    if dry_run is not None:
        statement = statement.where(AdminImportBatch.dry_run == dry_run)
    if actor:
        statement = statement.where(AdminImportBatch.actor_username.ilike(f"%{actor}%"))
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                AdminImportBatch.batch_id.ilike(pattern),
                AdminImportBatch.task_id.ilike(pattern),
                AdminImportBatch.resource.ilike(pattern),
                AdminImportBatch.path.ilike(pattern),
                AdminImportBatch.message.ilike(pattern),
            )
        )

    count_statement = select(func.count()).select_from(statement.subquery())
    total = int((await session.scalar(count_statement)) or 0)

    offset = max(0, (page - 1) * page_size)
    statement = statement.order_by(AdminImportBatch.created_at.desc()).offset(offset).limit(page_size)
    return list((await session.scalars(statement)).all()), total


async def get_admin_import_batch_by_batch_id(
    session: AsyncSession,
    batch_id: str,
) -> AdminImportBatch | None:
    statement = select(AdminImportBatch).where(AdminImportBatch.batch_id == batch_id)
    return await session.scalar(statement)


async def get_admin_import_batch_by_idempotency_key(
    session: AsyncSession,
    *,
    path: str,
    idempotency_key: str,
) -> AdminImportBatch | None:
    statement = (
        select(AdminImportBatch)
        .where(
            AdminImportBatch.path == path,
            AdminImportBatch.idempotency_key == idempotency_key,
        )
        .order_by(AdminImportBatch.created_at.desc())
        .limit(1)
    )
    return await session.scalar(statement)


async def acquire_admin_import_batch_lock(
    session: AsyncSession,
    *,
    batch_id: str,
    worker_id: str,
    locked_at: datetime,
) -> AdminImportBatch | None:
    statement = (
        update(AdminImportBatch)
        .where(
            AdminImportBatch.batch_id == batch_id,
            AdminImportBatch.status == "queued",
            AdminImportBatch.locked_by.is_(None),
        )
        .values(
            status="processing",
            can_cancel=True,
            can_retry=False,
            locked_by=worker_id,
            locked_at=locked_at,
            heartbeat_at=locked_at,
            started_at=func.coalesce(AdminImportBatch.started_at, locked_at),
            execution_attempt=AdminImportBatch.execution_attempt + 1,
        )
        .returning(AdminImportBatch)
    )
    return (await session.execute(statement)).scalar_one_or_none()


async def list_stale_admin_import_batches(
    session: AsyncSession,
    *,
    queued_before: datetime,
    processing_before: datetime,
    cancelling_before: datetime,
    limit: int = 100,
) -> list[AdminImportBatch]:
    statement = (
        select(AdminImportBatch)
        .where(
            or_(
                and_(AdminImportBatch.status == "queued", AdminImportBatch.created_at <= queued_before),
                and_(
                    AdminImportBatch.status == "processing",
                    or_(
                        AdminImportBatch.heartbeat_at.is_(None),
                        AdminImportBatch.heartbeat_at <= processing_before,
                    ),
                ),
                and_(
                    AdminImportBatch.status == "cancelling",
                    AdminImportBatch.cancel_requested_at.is_not(None),
                    AdminImportBatch.cancel_requested_at <= cancelling_before,
                ),
            )
        )
        .order_by(AdminImportBatch.created_at.asc())
        .limit(limit)
    )
    return list((await session.scalars(statement)).all())


async def list_recent_failed_admin_import_batches(
    session: AsyncSession,
    *,
    limit: int = 5,
) -> list[AdminImportBatch]:
    statement = (
        select(AdminImportBatch)
        .where(AdminImportBatch.status.in_(["failed", "completed_with_errors", "cancelled"]))
        .order_by(AdminImportBatch.created_at.desc())
        .limit(limit)
    )
    return list((await session.scalars(statement)).all())


async def list_admin_import_batches_for_metrics(
    session: AsyncSession,
    *,
    limit: int = 1000,
) -> list[AdminImportBatch]:
    statement = select(AdminImportBatch).order_by(AdminImportBatch.created_at.desc()).limit(limit)
    return list((await session.scalars(statement)).all())
