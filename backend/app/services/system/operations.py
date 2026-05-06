from __future__ import annotations

import csv
import io
import json
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.platform.providers import get_storage
from app.models.system.admin_import_batch import AdminImportBatch, AdminImportBatchEvent
from app.models.system.audit_log import SystemAuditLog
from app.models.system.config_entry import SystemConfigEntry
from app.models.system.user import SystemUser
from app.repositories.system import operations as operations_repository
from app.schemas.system.operations import (
    AdminImportBatchMetricsRead,
    AdminImportBatchMetricsRecentFailure,
    AdminImportBatchRecoverResponse,
    AdminImportBatchListResponse,
    AdminImportBatchEventRead,
    AdminImportBatchRead,
    SystemAuditLogListResponse,
    SystemAuditLogRead,
    SystemConfigCreate,
    SystemConfigRead,
    SystemConfigUpdate,
)
from app.schemas.system.public import (
    PublicBrandingRead,
    PublicSsoProviderRead,
    PublicThemeBrandRead,
    PublicThemeRead,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError

ALLOWED_CONFIG_VALUE_TYPES = {"string", "number", "boolean", "json"}
MASKED_SECRET_VALUE = "******"


async def list_system_configs(
    session: AsyncSession,
    *,
    category: str | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemConfigRead]:
    rows = await operations_repository.list_config_entries(
        session,
        category=category,
        enabled=enabled,
        keyword=keyword,
    )
    return [SystemConfigRead.model_validate(row) for row in rows]


async def get_public_branding(session: AsyncSession) -> PublicBrandingRead:
    branding_entry = await operations_repository.get_config_by_key(session, "branding.settings")
    branding_payload: dict[str, Any] = {}
    if branding_entry and branding_entry.enabled and branding_entry.value.strip():
        try:
            parsed = json.loads(branding_entry.value)
            if isinstance(parsed, dict):
                branding_payload = parsed
        except json.JSONDecodeError:
            branding_payload = {}

    legacy_entry = await operations_repository.get_config_by_key(session, "system.title")
    legacy_title = (
        legacy_entry.value.strip()
        if legacy_entry and legacy_entry.enabled and legacy_entry.value.strip()
        else ""
    )
    system_title = str(branding_payload.get("system_title") or legacy_title or "AurasenseWeb").strip()
    system_subtitle = branding_payload.get("system_subtitle")
    logo_text = branding_payload.get("logo_text")

    return PublicBrandingRead(
        system_title=system_title,
        system_subtitle=str(system_subtitle).strip() if isinstance(system_subtitle, str) and system_subtitle.strip() else None,
        logo_text=str(logo_text).strip() if isinstance(logo_text, str) and logo_text.strip() else None,
    )


async def get_public_theme(session: AsyncSession) -> PublicThemeRead:
    theme_entry = await operations_repository.get_config_by_key(session, "theme.settings")
    theme_payload: dict[str, Any] = {}
    if theme_entry and theme_entry.enabled and theme_entry.value.strip():
        try:
            parsed = json.loads(theme_entry.value)
            if isinstance(parsed, dict):
                theme_payload = parsed
        except json.JSONDecodeError:
            theme_payload = {}

    mode = theme_payload.get("mode")
    normalized_mode = mode if mode in {"light", "dark", "auto"} else "auto"

    preset = theme_payload.get("preset")
    normalized_preset = str(preset).strip() if isinstance(preset, str) and str(preset).strip() else "industrial-blue"

    brand_payload = theme_payload.get("brand")
    brand_map = brand_payload if isinstance(brand_payload, dict) else {}
    legacy_hue = theme_payload.get("primary_hue")
    hue_value = brand_map.get("hue", legacy_hue)
    hue = int(hue_value) if isinstance(hue_value, (int, float)) and int(hue_value) > 0 else 215

    saturation_value = brand_map.get("saturation")
    saturation = (
        float(saturation_value)
        if isinstance(saturation_value, (int, float)) and 0 <= float(saturation_value) <= 1
        else 0.85
    )

    allow_user_override = theme_payload.get("allow_user_override")

    return PublicThemeRead(
        mode=normalized_mode,
        preset=normalized_preset,
        brand=PublicThemeBrandRead(hue=hue, saturation=saturation),
        allow_user_override=bool(allow_user_override) if isinstance(allow_user_override, bool) else True,
    )


async def get_public_sso_provider(session: AsyncSession) -> PublicSsoProviderRead:
    sso_entry = await operations_repository.get_config_by_key(session, "auth.sso.settings")
    sso_payload: dict[str, Any] = {}
    if sso_entry and sso_entry.enabled and sso_entry.value.strip():
        try:
            parsed = json.loads(sso_entry.value)
            if isinstance(parsed, dict):
                sso_payload = parsed
        except json.JSONDecodeError:
            sso_payload = {}

    enabled = sso_payload.get("enabled")
    provider = sso_payload.get("provider")
    display_name = sso_payload.get("display_name")

    return PublicSsoProviderRead(
        enabled=bool(enabled) if isinstance(enabled, bool) else settings.sso_enabled,
        provider=str(provider).strip() if isinstance(provider, str) and provider.strip() else settings.sso_provider,
        display_name=(
            str(display_name).strip()
            if isinstance(display_name, str) and display_name.strip()
            else settings.sso_display_name
        ),
        start_path="/api/v1/auth/sso/start",
    )


async def create_system_config(
    session: AsyncSession,
    payload: SystemConfigCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemConfigRead:
    if await operations_repository.get_config_by_key(session, payload.key):
        raise SystemConflictError(f"Config key '{payload.key}' already exists")

    normalized_value = _normalize_config_value(payload.value_type, payload.value)
    entity = SystemConfigEntry(
        key=payload.key,
        name=payload.name,
        category=payload.category,
        value=normalized_value,
        value_type=payload.value_type,
        description=payload.description,
        sort=payload.sort,
        enabled=payload.enabled,
        is_system=payload.is_system,
        is_secret=payload.is_secret,
    )
    await operations_repository.add_config_entry(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.config",
        action="create",
        target_type="system_config",
        target_id=str(entity.id),
        target_name=entity.key,
        message=f"Created system config '{entity.key}'.",
        detail={
            "category": entity.category,
            "value_type": entity.value_type,
            "enabled": entity.enabled,
            "is_secret": entity.is_secret,
        },
    )
    await session.commit()
    await session.refresh(entity)
    return SystemConfigRead.model_validate(entity)


async def update_system_config(
    session: AsyncSession,
    entry_id: UUID,
    payload: SystemConfigUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemConfigRead:
    entity = await operations_repository.get_config_entry(session, entry_id)
    if entity is None:
        raise SystemNotFoundError("System config not found")

    update_data = payload.model_dump(exclude_unset=True)
    next_value_type = update_data.get("value_type", entity.value_type)
    if (
        "value" in update_data
        and entity.is_secret
        and update_data["value"] == MASKED_SECRET_VALUE
    ):
        update_data.pop("value")
        if "value_type" in update_data and next_value_type != entity.value_type:
            update_data["value"] = _normalize_config_value(next_value_type, entity.value)
    elif "value" in update_data:
        update_data["value"] = _normalize_config_value(next_value_type, update_data["value"])
    elif "value_type" in update_data:
        update_data["value"] = _normalize_config_value(next_value_type, entity.value)

    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.config",
        action="update",
        target_type="system_config",
        target_id=str(entity.id),
        target_name=entity.key,
        message=f"Updated system config '{entity.key}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    await session.refresh(entity)
    return SystemConfigRead.model_validate(entity)


async def list_system_audit_logs(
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
) -> SystemAuditLogListResponse:
    normalized_page = max(1, page)
    normalized_page_size = max(1, min(page_size, 100))

    rows, total = await operations_repository.list_audit_logs(
        session,
        module=module,
        action=action,
        status=status,
        actor=actor,
        target_type=target_type,
        target_id=target_id,
        keyword=keyword,
        page=normalized_page,
        page_size=normalized_page_size,
    )
    return SystemAuditLogListResponse(
        items=[SystemAuditLogRead.model_validate(row) for row in rows],
        total=total,
        page=normalized_page,
        page_size=normalized_page_size,
    )


async def record_audit_log(
    session: AsyncSession,
    *,
    module: str,
    action: str,
    status: str = "success",
    actor: SystemUser | None = None,
    actor_username: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    target_name: str | None = None,
    ip_address: str | None = None,
    message: str | None = None,
    detail: dict[str, Any] | None = None,
) -> SystemAuditLog:
    entity = SystemAuditLog(
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else actor_username,
        module=module,
        action=action,
        target_type=target_type,
        target_id=target_id,
        target_name=target_name,
        status=status,
        ip_address=ip_address,
        message=message,
        detail=detail or {},
    )
    return await operations_repository.add_audit_log(session, entity)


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
) -> AdminImportBatchListResponse:
    normalized_page = max(1, page)
    normalized_page_size = max(1, min(page_size, 100))

    rows, total = await operations_repository.list_admin_import_batches(
        session,
        resource=resource,
        status=status,
        dry_run=dry_run,
        actor=actor,
        keyword=keyword,
        page=normalized_page,
        page_size=normalized_page_size,
    )
    return AdminImportBatchListResponse(
        items=[AdminImportBatchRead.model_validate(row) for row in rows],
        total=total,
        page=normalized_page,
        page_size=normalized_page_size,
    )


async def get_admin_import_batch_by_idempotency_key(
    session: AsyncSession,
    *,
    path: str,
    idempotency_key: str,
) -> AdminImportBatchRead | None:
    entity = await operations_repository.get_admin_import_batch_by_idempotency_key(
        session,
        path=path,
        idempotency_key=idempotency_key,
    )
    return AdminImportBatchRead.model_validate(entity) if entity else None


async def get_admin_import_batch(
    session: AsyncSession,
    batch_id: str,
) -> AdminImportBatchRead:
    entity = await operations_repository.get_admin_import_batch_by_batch_id(session, batch_id)
    if entity is None:
        raise SystemNotFoundError("Admin import batch not found")
    return AdminImportBatchRead.model_validate(entity)


async def get_admin_import_batch_entity(
    session: AsyncSession,
    batch_id: str,
) -> AdminImportBatch:
    entity = await operations_repository.get_admin_import_batch_by_batch_id(session, batch_id)
    if entity is None:
        raise SystemNotFoundError("Admin import batch not found")
    return entity


async def list_admin_import_batch_events(
    session: AsyncSession,
    batch_id: str,
) -> list[AdminImportBatchEventRead]:
    rows = await operations_repository.list_admin_import_batch_events(session, batch_id=batch_id)
    return [AdminImportBatchEventRead.model_validate(row) for row in rows]


async def acquire_admin_import_batch_for_execution(
    session: AsyncSession,
    batch_id: str,
    *,
    worker_id: str,
) -> AdminImportBatch | None:
    now = datetime.now(timezone.utc)
    entity = await operations_repository.acquire_admin_import_batch_lock(
        session,
        batch_id=batch_id,
        worker_id=worker_id,
        locked_at=now,
    )
    if entity is None:
        return None
    await record_admin_import_batch_event(
        session,
        batch_id=batch_id,
        event_type="started",
        message=f"Admin import batch locked by {worker_id}.",
        detail={
            "status": "processing",
            "worker_id": worker_id,
            "execution_attempt": entity.execution_attempt,
        },
    )
    return entity


async def heartbeat_admin_import_batch(
    session: AsyncSession,
    batch_id: str,
    *,
    worker_id: str,
) -> AdminImportBatch:
    entity = await get_admin_import_batch_entity(session, batch_id)
    if entity.locked_by and entity.locked_by != worker_id:
        raise SystemConflictError("Admin import batch is locked by another worker")
    entity.heartbeat_at = datetime.now(timezone.utc)
    await session.flush()
    return entity


async def build_admin_import_batch_report(
    session: AsyncSession,
    batch_id: str,
    *,
    format: str,
) -> tuple[str, str]:
    batch = await get_admin_import_batch(session, batch_id)
    if format == "json":
        if batch.report_artifact_path:
            return (await get_storage().download(batch.report_artifact_path)).decode("utf-8"), "application/json; charset=utf-8"
        return json.dumps(
            {
                "batch": batch.model_dump(mode="json"),
                "errors": batch.error_summary,
                "report_snapshot": batch.report_snapshot,
            },
            ensure_ascii=False,
            indent=2,
        ), "application/json; charset=utf-8"

    if format == "csv":
        if batch.csv_report_artifact_path:
            return (await get_storage().download(batch.csv_report_artifact_path)).decode("utf-8"), "text/csv; charset=utf-8"
        buffer = io.StringIO()
        writer = csv.DictWriter(
            buffer,
            fieldnames=[
                "row_number",
                "sheet_name",
                "message",
                "field_errors",
                "batch_id",
                "resource",
                "status",
                "processed",
                "progress",
                "can_cancel",
                "can_retry",
            ],
        )
        writer.writeheader()
        for error in batch.error_summary:
            index = error.get("index")
            fields = error.get("fields", [])
            row_number = error.get("row_number")
            writer.writerow(
                {
                    "row_number": row_number if isinstance(row_number, int) else int(index) + 1 if isinstance(index, int) else "",
                    "sheet_name": error.get("sheet_name") or "",
                    "message": error.get("message") or "",
                    "field_errors": _format_import_batch_field_errors(fields if isinstance(fields, list) else []),
                    "batch_id": batch.batch_id,
                    "resource": batch.resource,
                    "status": batch.status,
                    "processed": batch.processed,
                    "progress": batch.progress,
                    "can_cancel": batch.can_cancel,
                    "can_retry": batch.can_retry,
                }
            )
        if not batch.error_summary:
            writer.writerow(
                {
                    "row_number": "",
                    "sheet_name": "",
                    "message": "No errors",
                    "field_errors": "",
                    "batch_id": batch.batch_id,
                    "resource": batch.resource,
                    "status": batch.status,
                    "processed": batch.processed,
                    "progress": batch.progress,
                    "can_cancel": batch.can_cancel,
                    "can_retry": batch.can_retry,
                }
            )
        return buffer.getvalue(), "text/csv; charset=utf-8"

    raise SystemConflictError("Unsupported report format")


async def download_admin_import_batch_source(
    session: AsyncSession,
    batch_id: str,
) -> tuple[bytes, str, str]:
    batch = await get_admin_import_batch(session, batch_id)
    if not batch.source_artifact_path:
        raise SystemNotFoundError("Admin import batch source file not found")
    content = await get_storage().download(batch.source_artifact_path)
    filename = batch.source_filename or f"{batch.batch_id}-source.json"
    return content, filename, "application/octet-stream"


async def cancel_admin_import_batch(
    session: AsyncSession,
    batch_id: str,
    *,
    actor: SystemUser | None = None,
) -> AdminImportBatchRead:
    entity = await get_admin_import_batch_entity(session, batch_id)
    if entity.status == "queued":
        await update_admin_import_batch_state(
            session,
            batch_id,
            status="cancelled",
            can_cancel=False,
            can_retry=True,
            cancel_requested_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
            message="Admin import batch cancelled before execution.",
            event_type="cancelled",
            actor=actor,
        )
    elif entity.status == "processing":
        await update_admin_import_batch_state(
            session,
            batch_id,
            status="cancelling",
            can_cancel=False,
            can_retry=False,
            cancel_requested_at=datetime.now(timezone.utc),
            message="Admin import batch cancellation requested.",
            event_type="cancel_requested",
            actor=actor,
        )
    else:
        raise SystemConflictError("Admin import batch cannot be cancelled in its current status")
    await session.commit()
    return await get_admin_import_batch(session, batch_id)


async def retry_admin_import_batch(
    session: AsyncSession,
    batch_id: str,
    *,
    actor: SystemUser | None = None,
) -> AdminImportBatchRead:
    source = await get_admin_import_batch_entity(session, batch_id)
    if not source.can_retry or source.status not in {"failed", "completed_with_errors", "cancelled"}:
        raise SystemConflictError("Admin import batch cannot be retried in its current status")
    if not source.source_artifact_path:
        raise SystemConflictError("Admin import batch source file is not available for retry")

    from app.platform.tasks import task_queue

    next_batch_id = f"{batch_id[:16]}r{datetime.now(timezone.utc).strftime('%H%M%S%f')}"[:64]
    retry_entity = await record_admin_import_batch(
        session,
        batch_id=next_batch_id,
        task_id=None,
        resource=source.resource,
        path=source.path,
        status="queued",
        dry_run=source.dry_run,
        total=source.total,
        processed=0,
        progress=0,
        valid=0,
        created=0,
        failed=0,
        can_cancel=True,
        can_retry=False,
        errors=[],
        actor=actor,
        message=f"Retry of import batch {batch_id} queued.",
        mode=source.mode,
        source_type="stored_artifact",
        source_artifact_path=source.source_artifact_path,
        source_filename=source.source_filename,
        source_size=source.source_size,
        source_hash=source.source_hash,
        idempotency_key=None,
        retry_of_batch_id=batch_id,
        max_attempts=source.max_attempts,
        expires_at=build_admin_import_batch_expires_at(source=True, report=True),
    )
    task_id = await task_queue.delay("admin.resource.import.execute", next_batch_id, source.path)
    await update_admin_import_batch_state(
        session,
        next_batch_id,
        task_id=task_id,
        event_type="queued",
        event_detail={"retry_of_batch_id": batch_id, "task_id": task_id},
        actor=actor,
    )
    response_time = datetime.now(timezone.utc)
    response = AdminImportBatchRead(
        id=retry_entity.id,
        batch_id=next_batch_id,
        task_id=task_id,
        resource=source.resource,
        path=source.path,
        status="queued",
        mode=source.mode,
        dry_run=source.dry_run,
        total=source.total,
        processed=0,
        progress=0,
        valid=0,
        created=0,
        failed=0,
        can_cancel=True,
        can_retry=False,
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else None,
        error_summary=[],
        report_snapshot=retry_entity.report_snapshot,
        message=f"Retry of import batch {batch_id} queued.",
        source_type="stored_artifact",
        source_artifact_path=source.source_artifact_path,
        source_filename=source.source_filename,
        source_size=source.source_size,
        source_hash=source.source_hash,
        idempotency_key=None,
        report_artifact_path=None,
        csv_report_artifact_path=None,
        retry_of_batch_id=batch_id,
        execution_attempt=0,
        max_attempts=source.max_attempts,
        locked_by=None,
        locked_at=None,
        heartbeat_at=None,
        recovery_action=None,
        last_recovered_at=None,
        cancel_requested_at=None,
        started_at=None,
        finished_at=None,
        expires_at=retry_entity.expires_at,
        created_at=response_time,
        updated_at=response_time,
    )
    await session.commit()
    return response


async def recover_stale_admin_import_batches(session: AsyncSession) -> AdminImportBatchRecoverResponse:
    from app.platform.tasks import task_queue

    now = datetime.now(timezone.utc)
    queued_before = now - timedelta(minutes=max(1, settings.admin_import_queued_timeout_minutes))
    processing_before = now - timedelta(minutes=max(1, settings.admin_import_heartbeat_timeout_minutes))
    cancelling_before = now - timedelta(minutes=max(1, settings.admin_import_cancelling_timeout_minutes))
    rows = await operations_repository.list_stale_admin_import_batches(
        session,
        queued_before=queued_before,
        processing_before=processing_before,
        cancelling_before=cancelling_before,
    )
    response = AdminImportBatchRecoverResponse(scanned=len(rows))

    for row in rows:
        if row.status == "cancelling":
            row.status = "cancelled"
            row.can_cancel = False
            row.can_retry = True
            row.finished_at = now
            row.recovery_action = "cancelled"
            row.last_recovered_at = now
            row.locked_by = None
            row.locked_at = None
            row.heartbeat_at = None
            response.cancelled += 1
            await record_admin_import_batch_event(
                session,
                batch_id=row.batch_id,
                event_type="recovered",
                message="Stale cancelling import batch recovered as cancelled.",
                detail={"recovery_action": "cancelled"},
            )
            continue

        can_requeue = row.execution_attempt < row.max_attempts and row.source_artifact_path
        if can_requeue:
            task_id = await task_queue.delay("admin.resource.import.execute", row.batch_id, row.path)
            row.status = "queued"
            row.task_id = task_id
            row.can_cancel = True
            row.can_retry = False
            row.recovery_action = "requeue"
            row.last_recovered_at = now
            row.locked_by = None
            row.locked_at = None
            row.heartbeat_at = None
            response.requeued += 1
            await record_admin_import_batch_event(
                session,
                batch_id=row.batch_id,
                event_type="recovered",
                message="Stale import batch recovered and requeued.",
                detail={"recovery_action": "requeue", "task_id": task_id},
            )
        else:
            row.status = "failed"
            row.can_cancel = False
            row.can_retry = bool(row.source_artifact_path)
            row.finished_at = now
            row.recovery_action = "fail"
            row.last_recovered_at = now
            row.locked_by = None
            row.locked_at = None
            row.heartbeat_at = None
            row.message = "Import batch failed because worker heartbeat timed out."
            response.failed += 1
            await record_admin_import_batch_event(
                session,
                batch_id=row.batch_id,
                event_type="recovered",
                message=row.message,
                detail={"recovery_action": "fail"},
            )

    response.recovered = response.requeued + response.failed + response.cancelled
    await session.commit()
    return response


async def get_admin_import_batch_metrics(session: AsyncSession) -> AdminImportBatchMetricsRead:
    rows = await operations_repository.list_admin_import_batches_for_metrics(session)
    recent_failures = await operations_repository.list_recent_failed_admin_import_batches(session)
    counts: dict[str, int] = {}
    durations: list[float] = []
    stale_processing = 0
    processing_cutoff = datetime.now(timezone.utc) - timedelta(
        minutes=max(1, settings.admin_import_heartbeat_timeout_minutes)
    )

    for row in rows:
        counts[row.status] = counts.get(row.status, 0) + 1
        if row.started_at and row.finished_at:
            started_at = row.started_at if row.started_at.tzinfo else row.started_at.replace(tzinfo=timezone.utc)
            finished_at = row.finished_at if row.finished_at.tzinfo else row.finished_at.replace(tzinfo=timezone.utc)
            durations.append(max(0, (finished_at - started_at).total_seconds()))
        if row.status == "processing":
            heartbeat_at = row.heartbeat_at
            if heartbeat_at is None:
                stale_processing += 1
            else:
                if heartbeat_at.tzinfo is None:
                    heartbeat_at = heartbeat_at.replace(tzinfo=timezone.utc)
                if heartbeat_at <= processing_cutoff:
                    stale_processing += 1

    total = len(rows)
    failed_total = counts.get("failed", 0) + counts.get("completed_with_errors", 0) + counts.get("cancelled", 0)
    sorted_durations = sorted(durations)
    p95 = 0.0
    if sorted_durations:
        index = min(len(sorted_durations) - 1, int(round((len(sorted_durations) - 1) * 0.95)))
        p95 = sorted_durations[index]

    return AdminImportBatchMetricsRead(
        total=total,
        queued=counts.get("queued", 0),
        processing=counts.get("processing", 0),
        cancelling=counts.get("cancelling", 0),
        cancelled=counts.get("cancelled", 0),
        validated=counts.get("validated", 0),
        failed=counts.get("failed", 0),
        completed=counts.get("completed", 0),
        completed_with_errors=counts.get("completed_with_errors", 0),
        retryable=sum(1 for row in rows if row.can_retry),
        stale_processing=stale_processing,
        failure_rate=round(failed_total / total, 4) if total else 0,
        average_duration_seconds=round(sum(durations) / len(durations), 2) if durations else 0,
        p95_duration_seconds=round(p95, 2),
        recent_failures=[
            AdminImportBatchMetricsRecentFailure(
                batch_id=row.batch_id,
                resource=row.resource,
                status=row.status,
                message=row.message or _extract_first_import_error_message(row.error_summary),
                created_at=row.created_at,
            )
            for row in recent_failures
        ],
    )


async def cleanup_expired_admin_import_batch_files(session: AsyncSession) -> int:
    rows, _ = await operations_repository.list_admin_import_batches(session, page=1, page_size=100)
    now = datetime.now(timezone.utc)
    removed = 0
    storage = get_storage()
    for row in rows:
        expires_at = row.expires_at
        if expires_at is None:
            continue
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at > now:
            continue
        for path_attr in ("source_artifact_path", "report_artifact_path", "csv_report_artifact_path"):
            path = getattr(row, path_attr)
            if path:
                await storage.delete(path)
                setattr(row, path_attr, None)
                removed += 1
        await record_admin_import_batch_event(
            session,
            batch_id=row.batch_id,
            event_type="cleanup",
            message="Expired import batch artifacts cleaned.",
            detail={"removed": removed},
        )
    await session.commit()
    return removed


def _format_import_batch_field_errors(fields: list[dict[str, Any]]) -> str:
    return "; ".join(
        f"{field.get('field') or 'row'}: {field.get('message') or 'Import error'}"
        + (f" ({field.get('type')})" if field.get("type") else "")
        for field in fields
    )


async def record_admin_import_batch(
    session: AsyncSession,
    *,
    batch_id: str,
    task_id: str | None,
    resource: str,
    path: str,
    status: str,
    dry_run: bool,
    total: int,
    processed: int | None = None,
    progress: int | None = None,
    valid: int,
    created: int,
    failed: int,
    can_cancel: bool = False,
    can_retry: bool | None = None,
    errors: list[dict[str, Any]],
    actor: SystemUser | None = None,
    message: str | None = None,
    mode: str | None = None,
    source_type: str | None = None,
    source_artifact_path: str | None = None,
    source_filename: str | None = None,
    source_size: int = 0,
    source_hash: str | None = None,
    idempotency_key: str | None = None,
    report_artifact_path: str | None = None,
    csv_report_artifact_path: str | None = None,
    retry_of_batch_id: str | None = None,
    execution_attempt: int = 0,
    max_attempts: int | None = None,
    locked_by: str | None = None,
    locked_at: datetime | None = None,
    heartbeat_at: datetime | None = None,
    recovery_action: str | None = None,
    last_recovered_at: datetime | None = None,
    cancel_requested_at: datetime | None = None,
    started_at: datetime | None = None,
    finished_at: datetime | None = None,
    expires_at: datetime | None = None,
) -> AdminImportBatch:
    normalized_total = max(0, total)
    normalized_processed = _normalize_import_batch_processed(normalized_total, processed)
    normalized_progress = _normalize_import_batch_progress(normalized_total, normalized_processed, progress)
    normalized_can_retry = status in {"failed", "completed_with_errors"} if can_retry is None else can_retry
    error_summary = _build_import_error_summary(errors)
    entity = AdminImportBatch(
        batch_id=batch_id,
        task_id=task_id,
        resource=resource,
        path=path,
        status=status,
        mode=mode or ("dry_run" if dry_run else "commit"),
        dry_run=dry_run,
        total=normalized_total,
        processed=normalized_processed,
        progress=normalized_progress,
        valid=valid,
        created=created,
        failed=failed,
        can_cancel=can_cancel,
        can_retry=normalized_can_retry,
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else None,
        error_summary=error_summary,
        report_snapshot={
            "total": normalized_total,
            "processed": normalized_processed,
            "progress": normalized_progress,
            "valid": valid,
            "created": created,
            "failed": failed,
            "can_cancel": can_cancel,
            "can_retry": normalized_can_retry,
            "error_count": len(errors),
        },
        message=message,
        source_type=source_type,
        source_artifact_path=source_artifact_path,
        source_filename=source_filename,
        source_size=max(0, source_size),
        source_hash=source_hash,
        idempotency_key=idempotency_key,
        report_artifact_path=report_artifact_path,
        csv_report_artifact_path=csv_report_artifact_path,
        retry_of_batch_id=retry_of_batch_id,
        execution_attempt=max(0, execution_attempt),
        max_attempts=max(1, max_attempts or settings.admin_import_max_attempts),
        locked_by=locked_by,
        locked_at=locked_at,
        heartbeat_at=heartbeat_at,
        recovery_action=recovery_action,
        last_recovered_at=last_recovered_at,
        cancel_requested_at=cancel_requested_at,
        started_at=started_at,
        finished_at=finished_at,
        expires_at=expires_at,
    )
    session.add(entity)
    await session.flush()
    await record_admin_import_batch_event(
        session,
        batch_id=batch_id,
        event_type="created",
        message=message or f"Admin import batch {batch_id} created.",
        detail={"status": status, "mode": entity.mode, "total": normalized_total},
        actor=actor,
    )
    return entity


async def record_admin_import_batch_event(
    session: AsyncSession,
    *,
    batch_id: str,
    event_type: str,
    message: str | None = None,
    detail: dict[str, Any] | None = None,
    actor: SystemUser | None = None,
    actor_username: str | None = None,
) -> AdminImportBatchEvent:
    entity = AdminImportBatchEvent(
        batch_id=batch_id,
        event_type=event_type,
        message=message,
        detail=detail or {},
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else actor_username,
    )
    session.add(entity)
    await session.flush()
    return entity


async def update_admin_import_batch_state(
    session: AsyncSession,
    batch_id: str,
    *,
    status: str | None = None,
    processed: int | None = None,
    progress: int | None = None,
    valid: int | None = None,
    created: int | None = None,
    failed: int | None = None,
    errors: list[dict[str, Any]] | None = None,
    message: str | None = None,
    can_cancel: bool | None = None,
    can_retry: bool | None = None,
    task_id: str | None = None,
    report_artifact_path: str | None = None,
    csv_report_artifact_path: str | None = None,
    locked_by: str | None = None,
    locked_at: datetime | None = None,
    heartbeat_at: datetime | None = None,
    recovery_action: str | None = None,
    last_recovered_at: datetime | None = None,
    clear_lock: bool = False,
    started_at: datetime | None = None,
    finished_at: datetime | None = None,
    cancel_requested_at: datetime | None = None,
    event_type: str | None = None,
    event_detail: dict[str, Any] | None = None,
    actor: SystemUser | None = None,
) -> AdminImportBatch:
    entity = await get_admin_import_batch_entity(session, batch_id)
    if status is not None:
        entity.status = status
    if task_id is not None:
        entity.task_id = task_id
    if processed is not None:
        entity.processed = _normalize_import_batch_processed(entity.total, processed)
    if progress is not None:
        entity.progress = _normalize_import_batch_progress(entity.total, entity.processed, progress)
    elif processed is not None:
        entity.progress = _normalize_import_batch_progress(entity.total, entity.processed, None)
    if valid is not None:
        entity.valid = max(0, valid)
    if created is not None:
        entity.created = max(0, created)
    if failed is not None:
        entity.failed = max(0, failed)
    if errors is not None:
        entity.error_summary = _build_import_error_summary(errors)
        entity.report_snapshot = {
            **(entity.report_snapshot or {}),
            "total": entity.total,
            "processed": entity.processed,
            "progress": entity.progress,
            "valid": entity.valid,
            "created": entity.created,
            "failed": entity.failed,
            "can_cancel": entity.can_cancel,
            "can_retry": entity.can_retry,
            "error_count": len(errors),
        }
    if message is not None:
        entity.message = message
    if can_cancel is not None:
        entity.can_cancel = can_cancel
    if can_retry is not None:
        entity.can_retry = can_retry
    if report_artifact_path is not None:
        entity.report_artifact_path = report_artifact_path
    if csv_report_artifact_path is not None:
        entity.csv_report_artifact_path = csv_report_artifact_path
    if clear_lock:
        entity.locked_by = None
        entity.locked_at = None
        entity.heartbeat_at = None
    if locked_by is not None:
        entity.locked_by = locked_by
    if locked_at is not None:
        entity.locked_at = locked_at
    if heartbeat_at is not None:
        entity.heartbeat_at = heartbeat_at
    if recovery_action is not None:
        entity.recovery_action = recovery_action
    if last_recovered_at is not None:
        entity.last_recovered_at = last_recovered_at
    if started_at is not None:
        entity.started_at = started_at
    if finished_at is not None:
        entity.finished_at = finished_at
    if cancel_requested_at is not None:
        entity.cancel_requested_at = cancel_requested_at
    await session.flush()
    if event_type:
        await record_admin_import_batch_event(
            session,
            batch_id=batch_id,
            event_type=event_type,
            message=message,
            detail={
                "status": entity.status,
                "processed": entity.processed,
                "progress": entity.progress,
                **(event_detail or {}),
            },
            actor=actor,
        )
    return entity


def build_admin_import_batch_expires_at(*, source: bool = False, report: bool = True) -> datetime:
    retention_days = (
        settings.admin_import_source_retention_days
        if source and not report
        else settings.admin_import_report_retention_days
    )
    return datetime.now(timezone.utc) + timedelta(days=max(1, retention_days))


def _build_import_error_summary(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "index": error.get("index"),
            "row_number": error.get("row_number"),
            "sheet_name": error.get("sheet_name"),
            "message": error.get("message"),
            "fields": error.get("fields", [])[:5] if isinstance(error.get("fields"), list) else [],
        }
        for error in errors[:50]
    ]


def _extract_first_import_error_message(errors: list[dict[str, Any]]) -> str | None:
    first = errors[0] if errors else None
    if not isinstance(first, dict):
        return None
    message = first.get("message")
    return str(message) if message else None


def _normalize_import_batch_processed(total: int, processed: int | None) -> int:
    if processed is None:
        return total
    return max(0, min(processed, total))


def _normalize_import_batch_progress(total: int, processed: int, progress: int | None) -> int:
    if progress is not None:
        return max(0, min(progress, 100))
    if total <= 0:
        return 100
    return max(0, min(round((processed / total) * 100), 100))


def _normalize_config_value(value_type: str, value: str) -> str:
    normalized_type = value_type.strip().lower()
    if normalized_type not in ALLOWED_CONFIG_VALUE_TYPES:
        raise SystemConflictError(
            f"Unsupported config value type '{value_type}'. Allowed: {', '.join(sorted(ALLOWED_CONFIG_VALUE_TYPES))}",
        )

    trimmed = value.strip()
    if normalized_type == "string":
        return value
    if normalized_type == "number":
        try:
            float(trimmed)
        except ValueError as error:
            raise SystemConflictError("Config value must be a valid number") from error
        return trimmed
    if normalized_type == "boolean":
        lowered = trimmed.lower()
        if lowered not in {"true", "false"}:
            raise SystemConflictError("Boolean config values must be 'true' or 'false'")
        return lowered

    try:
        json.loads(trimmed)
    except json.JSONDecodeError as error:
        raise SystemConflictError("JSON config values must be valid JSON") from error
    return trimmed
