"""Automatic CRUD endpoint generation for registered admin models.

Generates standard REST endpoints from SQLAlchemy models:
    GET    /          -> list (with pagination, filter, sort, search)
    GET    /{id}      -> detail
    POST   /          -> create
    PUT    /{id}      -> update
    DELETE /{id}      -> delete
"""

import csv
import hashlib
import io
import json
from datetime import date, datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Generic, Optional, TypeVar
from uuid import UUID, uuid4

from fastapi import APIRouter, Body, Depends, File, HTTPException, Query, Request, Response, UploadFile, status
from pydantic import BaseModel, ConfigDict, Field, ValidationError, create_model
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, InstrumentedAttribute

from app.core.db import get_db_session
from app.core.config import settings
from app.core.security import require_permission
from app.platform.providers import get_storage
from app.platform.tasks import task_queue
from app.platform.admin.registry import AdminConfig

ModelT = TypeVar("ModelT", bound=DeclarativeBase)


class AutoCrudListResponse(BaseModel):
    """Standard paginated list response for auto CRUD resources."""

    items: list[dict[str, Any]]
    total: int
    page: int
    page_size: int


class AutoCrudImportPayload(BaseModel):
    """Payload accepted by the generic import endpoint."""

    items: list[dict[str, Any]]


class AutoCrudImportFieldError(BaseModel):
    """Field-level validation error for a single imported row."""

    field: str | None = None
    message: str
    type: str | None = None


class AutoCrudImportError(BaseModel):
    """Row-level import error with optional field-level details."""

    index: int
    message: str
    fields: list[AutoCrudImportFieldError] = Field(default_factory=list)
    row_number: int | None = None
    sheet_name: str | None = None


class AutoCrudImportResponse(BaseModel):
    """Result summary for resource imports."""

    batch_id: str
    task_id: str | None = None
    status: str
    total: int
    processed: int = 0
    progress: int = 0
    created: int
    failed: int
    can_cancel: bool = False
    can_retry: bool = False
    errors: list[AutoCrudImportError]
    dry_run: bool = False
    valid: int = 0


class AutoCrudImportJobResponse(BaseModel):
    """Response returned when an import job is queued for async execution."""

    batch_id: str
    task_id: str | None = None
    status: str
    total: int = 0
    processed: int = 0
    progress: int = 0
    can_cancel: bool = True
    can_retry: bool = False
    dry_run: bool = False
    mode: str = "commit"


class AutoCrudBulkDeletePayload(BaseModel):
    """Payload for generic bulk delete."""

    ids: list[UUID]


class AutoCrudBulkActionResponse(BaseModel):
    """Standard response for generic bulk resource actions."""

    action: str
    total: int
    succeeded: int
    failed: int
    task_id: str | None = None
    items: list[dict[str, Any]]


def _sqla_type_to_python(attr: InstrumentedAttribute[Any]) -> type:
    """Map common SQLAlchemy column types to Python types."""
    from sqlalchemy import Boolean, Date, DateTime, Float, Integer, JSON, String, Uuid
    from sqlalchemy import Enum as SQLEnum

    column_type = attr.type
    if isinstance(column_type, Uuid):
        return UUID
    if isinstance(column_type, String):
        return str
    if isinstance(column_type, Integer):
        return int
    if isinstance(column_type, Float):
        return float
    if isinstance(column_type, Boolean):
        return bool
    if isinstance(column_type, DateTime):
        return datetime
    if isinstance(column_type, Date):
        return date
    if isinstance(column_type, JSON):
        return dict[str, Any]
    if isinstance(column_type, SQLEnum):
        enum_class = getattr(column_type, "enum_class", None)
        if enum_class is not None:
            return enum_class
        return str
    return str


def _serialize_value(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if isinstance(value, (datetime, date, UUID)):
        return str(value)
    return value


def _normalize_import_payload(payload: Any) -> AutoCrudImportPayload:
    if isinstance(payload, list):
        return AutoCrudImportPayload(items=payload)
    if isinstance(payload, dict):
        return AutoCrudImportPayload.model_validate(payload)
    raise HTTPException(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        detail="Import payload must be a JSON array or an object with an 'items' array.",
    )


def _json_default(value: Any) -> str:
    serialized = _serialize_value(value)
    if isinstance(serialized, (str, int, float, bool)) or serialized is None:
        return serialized  # type: ignore[return-value]
    return str(serialized)


def _target_name(data: dict[str, Any]) -> str | None:
    for key in ("name", "title", "code", "username", "label", "id"):
        value = data.get(key)
        if value not in (None, ""):
            return str(value)
    return None


def _mask_sensitive_value(value: Any) -> str:
    if value in (None, ""):
        return ""
    return "******"


def _extract_request_ip(request: Request) -> str | None:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.split(",", maxsplit=1)[0].strip()
    return request.client.host if request.client else None


def _format_import_validation_error(index: int, exc: ValidationError) -> AutoCrudImportError:
    field_errors: list[AutoCrudImportFieldError] = []
    for error in exc.errors():
        loc = error.get("loc", ())
        field = ".".join(str(part) for part in loc) if loc else None
        message = str(error.get("msg") or "Invalid value")
        field_errors.append(
            AutoCrudImportFieldError(
                field=field,
                message=message,
                type=str(error.get("type")) if error.get("type") else None,
            )
        )

    summary = "; ".join(
        f"{field_error.field}: {field_error.message}"
        if field_error.field
        else field_error.message
        for field_error in field_errors[:3]
    )
    return AutoCrudImportError(
        index=index,
        message=summary or "Validation error",
        fields=field_errors,
    )


def _format_import_runtime_error(index: int, exc: Exception) -> AutoCrudImportError:
    return AutoCrudImportError(
        index=index,
        message=f"{type(exc).__name__}: {exc}",
    )


def _import_item_row_number(item: dict[str, Any], fallback_index: int) -> int:
    row_number = item.get("__row_number")
    return row_number if isinstance(row_number, int) else fallback_index + 1


def _import_item_sheet_name(item: dict[str, Any]) -> str | None:
    sheet_name = item.get("__source_sheet")
    return str(sheet_name) if sheet_name not in (None, "") else None


def _sanitize_import_item(item: dict[str, Any]) -> dict[str, Any]:
    return {
        key: value
        for key, value in item.items()
        if key not in {"__row_number", "__source_sheet"}
    }


def _attach_import_item_metadata(
    error: AutoCrudImportError,
    item: dict[str, Any],
    fallback_index: int,
) -> AutoCrudImportError:
    error.row_number = _import_item_row_number(item, fallback_index)
    error.sheet_name = _import_item_sheet_name(item)
    return error


def _resolve_import_status(*, dry_run: bool, failed: int) -> str:
    if failed > 0:
        return "failed" if dry_run else "completed_with_errors"
    return "validated" if dry_run else "completed"


def _can_retry_import_status(status: str) -> bool:
    return status in {"failed", "completed_with_errors", "cancelled"}


def _validate_import_job_file(file: UploadFile) -> str:
    filename = file.filename or "import.json"
    extension = Path(filename).suffix.lower().lstrip(".")
    allowed = {
        item.strip().lower()
        for item in settings.admin_import_allowed_extensions.split(",")
        if item.strip()
    }
    if extension not in allowed:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported import file extension '{extension}'.",
        )
    return extension


def _normalize_import_json_bytes(data: bytes) -> list[dict[str, Any]]:
    try:
        payload = json.loads(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid JSON import file: {exc}",
        ) from exc
    return _normalize_import_payload(payload).items


def _normalize_import_csv_bytes(data: bytes) -> list[dict[str, Any]]:
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid CSV import file encoding: {exc}",
        ) from exc
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or not any(field and field.strip() for field in reader.fieldnames):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="CSV import file must include a header row.")
    normalized_headers = [field.strip() if field else "" for field in reader.fieldnames]
    if "" in normalized_headers:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="CSV import file contains an empty header.")
    if len(set(normalized_headers)) != len(normalized_headers):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="CSV import file contains duplicate headers.")

    items: list[dict[str, Any]] = []
    for row_number, row in enumerate(reader, start=2):
        normalized = {
            (key.strip() if key else ""): value
            for key, value in row.items()
            if key is not None
        }
        if not any(value not in (None, "") for value in normalized.values()):
            continue
        normalized["__row_number"] = row_number
        items.append(normalized)
    return items


def _normalize_import_xlsx_bytes(data: bytes) -> list[dict[str, Any]]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:  # pragma: no cover - dependency is installed in the workspace.
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="XLSX import parser is not available.") from exc

    try:
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Invalid XLSX import file: {exc}") from exc

    sheet = workbook.worksheets[0] if workbook.worksheets else None
    if sheet is None:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="XLSX import file does not contain a worksheet.")

    rows = sheet.iter_rows(values_only=True)
    header_values = next(rows, None)
    if not header_values:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="XLSX import file must include a header row.")
    headers = [str(value).strip() if value is not None else "" for value in header_values]
    while headers and headers[-1] == "":
        headers.pop()
    if not headers:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="XLSX import file must include a header row.")
    if "" in headers:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="XLSX import file contains an empty header.")
    if len(set(headers)) != len(headers):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="XLSX import file contains duplicate headers.")

    items: list[dict[str, Any]] = []
    for row_number, values in enumerate(rows, start=2):
        values = values[: len(headers)]
        if not any(value not in (None, "") for value in values):
            continue
        item = {headers[index]: values[index] if index < len(values) else None for index in range(len(headers))}
        item["__row_number"] = row_number
        item["__source_sheet"] = sheet.title
        items.append(item)
    workbook.close()
    return items


def _normalize_import_file_bytes(data: bytes, filename: str | None) -> list[dict[str, Any]]:
    extension = Path(filename or "import.json").suffix.lower().lstrip(".")
    if extension == "csv":
        return _normalize_import_csv_bytes(data)
    if extension == "xlsx":
        return _normalize_import_xlsx_bytes(data)
    return _normalize_import_json_bytes(data)


async def _load_import_batch_items(batch_id: str) -> list[dict[str, Any]]:
    from app.core.db import AsyncSessionLocal
    from app.services.system.operations import get_admin_import_batch_entity

    async with AsyncSessionLocal() as session:
        batch = await get_admin_import_batch_entity(session, batch_id)
        source_path = batch.source_artifact_path
        source_filename = batch.source_filename
    if not source_path:
        raise RuntimeError("Import batch source artifact is missing")
    data = await get_storage().download(source_path)
    return _normalize_import_file_bytes(data, source_filename)


async def _persist_import_batch_reports(
    *,
    batch_id: str,
    resource_path: str,
    status: str,
    total: int,
    valid: int,
    created: int,
    failed: int,
    errors: list[AutoCrudImportError],
) -> dict[str, str]:
    storage = get_storage()
    report = {
        "batch": {
            "batch_id": batch_id,
            "resource": resource_path,
            "status": status,
            "total": total,
            "valid": valid,
            "created": created,
            "failed": failed,
            "progress": 100,
        },
        "errors": [error.model_dump(mode="json") for error in errors],
    }
    json_bytes = json.dumps(report, ensure_ascii=False, indent=2).encode("utf-8")
    csv_buffer = io.StringIO()
    writer = csv.DictWriter(csv_buffer, fieldnames=["row_number", "sheet_name", "message", "field_errors", "batch_id", "resource", "status"])
    writer.writeheader()
    for error in errors:
        writer.writerow(
            {
                "row_number": error.row_number or error.index + 1,
                "sheet_name": error.sheet_name or "",
                "message": error.message,
                "field_errors": "; ".join(
                    f"{field.field or 'row'}: {field.message}" for field in error.fields
                ),
                "batch_id": batch_id,
                "resource": resource_path,
                "status": status,
            }
        )
    if not errors:
        writer.writerow(
            {
                "row_number": "",
                "sheet_name": "",
                "message": "No errors",
                "field_errors": "",
                "batch_id": batch_id,
                "resource": resource_path,
                "status": status,
            }
        )
    json_path = f"admin-imports/{resource_path}/{batch_id}/report.json"
    csv_path = f"admin-imports/{resource_path}/{batch_id}/report.csv"
    await _upload_bytes(storage, json_path, json_bytes, "application/json")
    await _upload_bytes(storage, csv_path, csv_buffer.getvalue().encode("utf-8"), "text/csv")
    return {"json": json_path, "csv": csv_path}


async def _upload_bytes(storage: Any, path: str, data: bytes, content_type: str) -> None:
    file = UploadFile(filename=Path(path).name, file=io.BytesIO(data))
    await storage.upload(file, filename=path)


@task_queue.register("admin.resource.bulk_action.completed")
async def _record_completed_bulk_action(result: dict[str, Any]) -> dict[str, Any]:
    """Persist a completed generic bulk-action result in the task queue view."""
    return result


@task_queue.register("admin.resource.import.completed")
async def _record_completed_import(result: dict[str, Any]) -> dict[str, Any]:
    """Persist a completed generic import summary in the task queue view."""
    return result


@task_queue.register("admin.resource.import.execute")
async def _execute_admin_resource_import_job(batch_id: str, resource_path: str) -> dict[str, Any]:
    """Execute a queued generic admin import batch."""
    from app.core.db import AsyncSessionLocal
    from app.platform.admin.registry import admin_registry
    from app.services.system.operations import (
        acquire_admin_import_batch_for_execution,
        get_admin_import_batch_entity,
        heartbeat_admin_import_batch,
        update_admin_import_batch_state,
    )

    worker_id = f"import-worker:{uuid4().hex}"
    config = next((item for item in admin_registry.all() if item.get_path() == resource_path), None)
    if config is None:
        async with AsyncSessionLocal() as session:
            await update_admin_import_batch_state(
                session,
                batch_id,
                status="failed",
                can_cancel=False,
                can_retry=True,
                message=f"Admin resource '{resource_path}' is not registered.",
                finished_at=datetime.now(timezone.utc),
                clear_lock=True,
                event_type="failed",
            )
            await session.commit()
        return {"batch_id": batch_id, "status": "failed"}

    CreateSchema, _, _ = generate_schemas(config)
    service = GenericCrudService(config)

    async with AsyncSessionLocal() as session:
        locked_batch = await acquire_admin_import_batch_for_execution(
            session,
            batch_id,
            worker_id=worker_id,
        )
        if locked_batch is None:
            batch = await get_admin_import_batch_entity(session, batch_id)
            return {"batch_id": batch_id, "status": batch.status, "locked": bool(batch.locked_by)}
        await session.commit()

    try:
        items = await _load_import_batch_items(batch_id)
    except Exception as exc:  # noqa: BLE001 - source parsing errors must close the async batch.
        async with AsyncSessionLocal() as session:
            await update_admin_import_batch_state(
                session,
                batch_id,
                status="failed",
                can_cancel=False,
                can_retry=True,
                failed=1,
                errors=[
                    AutoCrudImportError(index=0, row_number=1, message=f"{type(exc).__name__}: {exc}").model_dump(
                        mode="json"
                    )
                ],
                message=f"Import source could not be loaded: {exc}",
                finished_at=datetime.now(timezone.utc),
                clear_lock=True,
                event_type="failed",
                event_detail={"worker_id": worker_id, "stage": "load_source"},
            )
            await session.commit()
        return {"batch_id": batch_id, "status": "failed"}

    dry_run = False
    async with AsyncSessionLocal() as session:
        batch = await get_admin_import_batch_entity(session, batch_id)
        dry_run = batch.dry_run
        batch.total = len(items)
        await session.commit()

    chunk_size = max(1, settings.admin_import_chunk_size)
    valid = 0
    created = 0
    errors: list[AutoCrudImportError] = []
    cancelled = False

    for start in range(0, len(items), chunk_size):
        chunk = items[start : start + chunk_size]
        async with AsyncSessionLocal() as session:
            batch = await get_admin_import_batch_entity(session, batch_id)
            if batch.status == "cancelling" or batch.cancel_requested_at is not None:
                cancelled = True
                await update_admin_import_batch_state(
                    session,
                    batch_id,
                    status="cancelled",
                    processed=start,
                    progress=None,
                    can_cancel=False,
                    can_retry=True,
                    finished_at=datetime.now(timezone.utc),
                    clear_lock=True,
                    message="Admin import batch cancelled.",
                    event_type="cancelled",
                )
                await session.commit()
                break

            for offset, item in enumerate(chunk):
                index = start + offset
                source_item = _sanitize_import_item(item)
                try:
                    validated = CreateSchema.model_validate(source_item)
                    data = validated.model_dump(exclude_unset=True)
                    async with session.begin_nested():
                        await service.create(session, data)
                        if dry_run:
                            raise RuntimeError("__admin_import_dry_run__")
                    valid += 1
                    if not dry_run:
                        created += 1
                except RuntimeError as exc:
                    if str(exc) == "__admin_import_dry_run__":
                        valid += 1
                        continue
                    errors.append(_attach_import_item_metadata(_format_import_runtime_error(index, exc), item, index))
                except ValidationError as exc:
                    errors.append(_attach_import_item_metadata(_format_import_validation_error(index, exc), item, index))
                except Exception as exc:  # noqa: BLE001
                    errors.append(_attach_import_item_metadata(_format_import_runtime_error(index, exc), item, index))

            processed = min(start + len(chunk), len(items))
            await heartbeat_admin_import_batch(session, batch_id, worker_id=worker_id)
            await update_admin_import_batch_state(
                session,
                batch_id,
                processed=processed,
                valid=valid,
                created=created,
                failed=len(errors),
                errors=[error.model_dump(mode="json") for error in errors],
                event_type="progress",
                event_detail={"chunk_start": start, "chunk_size": len(chunk), "worker_id": worker_id},
            )
            await session.commit()

    if cancelled:
        return {"batch_id": batch_id, "status": "cancelled"}

    final_status = _resolve_import_status(dry_run=dry_run, failed=len(errors))
    report_paths = await _persist_import_batch_reports(
        batch_id=batch_id,
        resource_path=resource_path,
        status=final_status,
        total=len(items),
        valid=valid,
        created=created,
        failed=len(errors),
        errors=errors,
    )
    async with AsyncSessionLocal() as session:
        await update_admin_import_batch_state(
            session,
            batch_id,
            status=final_status,
            processed=len(items),
            progress=100,
            valid=valid,
            created=created,
            failed=len(errors),
            errors=[error.model_dump(mode="json") for error in errors],
            can_cancel=False,
            can_retry=_can_retry_import_status(final_status),
            report_artifact_path=report_paths["json"],
            csv_report_artifact_path=report_paths["csv"],
            finished_at=datetime.now(timezone.utc),
            clear_lock=True,
            message=f"{config.label} async import {final_status}.",
            event_type="completed" if final_status in {"validated", "completed"} else "failed",
            event_detail={"dry_run": dry_run, "worker_id": worker_id},
        )
        await session.commit()
    return {"batch_id": batch_id, "status": final_status}


def generate_schemas(
    config: AdminConfig[ModelT],
) -> tuple[type[BaseModel], type[BaseModel], type[BaseModel]]:
    """Generate Pydantic Create/Update/Read schemas from a SQLAlchemy model."""
    model = config.model
    fields = config.get_all_field_names()

    create_fields: dict[str, Any] = {}
    update_fields: dict[str, Any] = {}
    read_fields: dict[str, Any] = {}

    for col_name in fields:
        attr = getattr(model, col_name, None)
        if attr is None or not hasattr(attr, "type"):
            continue

        py_type = _sqla_type_to_python(attr)
        nullable = attr.nullable if hasattr(attr, "nullable") else True
        default_arg = (
            attr.default.arg if hasattr(attr, "default") and attr.default else None
        )
        has_default = default_arg is not None
        default = None if callable(default_arg) else default_arg
        is_pk = attr.primary_key if hasattr(attr, "primary_key") else False

        read_fields[col_name] = (py_type, ...)

        if is_pk:
            continue

        if nullable or has_default:
            create_fields[col_name] = (Optional[py_type], default)
        else:
            create_fields[col_name] = (py_type, ...)

        update_fields[col_name] = (Optional[py_type], None)

    model_name = model.__name__
    CreateSchema = create_model(f"{model_name}AutoCreate", **create_fields)
    UpdateSchema = create_model(f"{model_name}AutoUpdate", **update_fields)
    ReadSchema = create_model(
        f"{model_name}AutoRead",
        __config__=ConfigDict(from_attributes=True),
        **read_fields,
    )

    return CreateSchema, UpdateSchema, ReadSchema


class GenericCrudService(Generic[ModelT]):
    """Generic async CRUD operations for any SQLAlchemy model."""

    def __init__(self, config: AdminConfig[ModelT]) -> None:
        self.config = config
        self.model = config.model

    async def list_all(
        self,
        session: AsyncSession,
        *,
        page: int,
        page_size: int,
        search_query: str | None,
        sort: str | None,
        filters: dict[str, Any],
    ) -> AutoCrudListResponse:
        """List records with pagination, search, sort and filters."""
        statement = select(self.model)
        statement = self._apply_filters(statement, filters)
        statement = self._apply_search(statement, search_query)

        count_statement = select(func.count()).select_from(statement.subquery())
        total = int((await session.execute(count_statement)).scalar_one())

        statement = self._apply_sort(statement, sort)
        statement = statement.offset((page - 1) * page_size).limit(page_size)

        result = await session.execute(statement)
        items = [self.serialize_instance(instance) for instance in result.scalars().all()]
        return AutoCrudListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )

    async def list_for_export(
        self,
        session: AsyncSession,
        *,
        search_query: str | None,
        sort: str | None,
        filters: dict[str, Any],
        limit: int = 5000,
    ) -> list[dict[str, Any]]:
        """List matching records without pagination for bounded exports."""
        statement = select(self.model)
        statement = self._apply_filters(statement, filters)
        statement = self._apply_search(statement, search_query)
        statement = self._apply_sort(statement, sort)
        statement = statement.limit(limit)

        result = await session.execute(statement)
        return [self.serialize_instance(instance) for instance in result.scalars().all()]

    async def get(self, session: AsyncSession, obj_id: UUID) -> ModelT | None:
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)  # type: ignore[arg-type]
        )
        return result.scalar_one_or_none()

    async def create(self, session: AsyncSession, data: dict[str, Any]) -> ModelT:
        instance = self.model(**data)
        session.add(instance)
        await session.flush()
        await session.refresh(instance)
        return instance

    async def update(
        self, session: AsyncSession, obj_id: UUID, data: dict[str, Any]
    ) -> ModelT | None:
        instance = await self.get(session, obj_id)
        if instance is None:
            return None
        for key, value in data.items():
            if value is not None:
                setattr(instance, key, value)
        await session.flush()
        await session.refresh(instance)
        return instance

    async def delete(self, session: AsyncSession, obj_id: UUID) -> bool:
        instance = await self.get(session, obj_id)
        if instance is None:
            return False
        await session.delete(instance)
        await session.flush()
        return True

    def serialize_instance(self, instance: ModelT) -> dict[str, Any]:
        data: dict[str, Any] = {}
        for field_name in self.config.get_all_field_names():
            if not hasattr(instance, field_name):
                continue
            value = getattr(instance, field_name)
            if self._should_mask_instance_field(instance, field_name):
                data[field_name] = _mask_sensitive_value(value)
                continue
            data[field_name] = _serialize_value(value)
        return data

    def _should_mask_instance_field(self, instance: ModelT, field_name: str) -> bool:
        if self.config.is_sensitive_field(field_name):
            return True
        return (
            self.model.__name__ == "SystemConfigEntry"
            and field_name == "value"
            and bool(getattr(instance, "is_secret", False))
        )

    def _apply_search(self, statement: Any, search_query: str | None) -> Any:
        if not search_query or not self.config.search_fields:
            return statement

        search_clauses = []
        for field_name in self.config.search_fields:
            attr = getattr(self.model, field_name, None)
            if attr is None or not hasattr(attr, "ilike"):
                continue
            search_clauses.append(attr.ilike(f"%{search_query}%"))

        if search_clauses:
            statement = statement.where(or_(*search_clauses))
        return statement

    def _apply_filters(self, statement: Any, filters: dict[str, Any]) -> Any:
        for field_name, raw_value in filters.items():
            if field_name not in self.config.filter_fields:
                continue
            attr = getattr(self.model, field_name, None)
            if attr is None:
                continue
            value = self._coerce_filter_value(attr, raw_value)
            statement = statement.where(attr == value)
        return statement

    def _apply_sort(self, statement: Any, sort: str | None) -> Any:
        resolved_sort = sort or self.config.default_sort
        if not resolved_sort:
            return statement

        desc = resolved_sort.startswith("-")
        field_name = resolved_sort[1:] if desc else resolved_sort
        if self.config.sort_fields and field_name not in self.config.sort_fields:
            return statement

        attr = getattr(self.model, field_name, None)
        if attr is None:
            return statement
        return statement.order_by(attr.desc() if desc else attr.asc())

    def _coerce_filter_value(self, attr: Any, raw_value: Any) -> Any:
        py_type = _sqla_type_to_python(attr)
        if py_type is bool and isinstance(raw_value, str):
            return raw_value.lower() in {"1", "true", "yes", "on"}
        if py_type is int and isinstance(raw_value, str):
            return int(raw_value)
        if py_type is float and isinstance(raw_value, str):
            return float(raw_value)
        if py_type is UUID and isinstance(raw_value, str):
            return UUID(raw_value)
        if isinstance(py_type, type) and issubclass(py_type, Enum):
            return py_type(raw_value)
        return raw_value


async def _run_import_validation(
    *,
    session: AsyncSession,
    service: GenericCrudService[ModelT],
    schema: type[BaseModel],
    items: list[dict[str, Any]],
    dry_run: bool,
) -> tuple[int, list[AutoCrudImportError]]:
    succeeded = 0
    errors: list[AutoCrudImportError] = []
    for index, item in enumerate(items):
        source_item = _sanitize_import_item(item)
        try:
            validated = schema.model_validate(source_item)
            data = validated.model_dump(exclude_unset=True)
            async with session.begin_nested():
                await service.create(session, data)
                if dry_run:
                    raise RuntimeError("__admin_import_dry_run__")
            succeeded += 1
        except RuntimeError as exc:
            if str(exc) == "__admin_import_dry_run__":
                succeeded += 1
                continue
            errors.append(_attach_import_item_metadata(_format_import_runtime_error(index, exc), item, index))
        except ValidationError as exc:
            errors.append(_attach_import_item_metadata(_format_import_validation_error(index, exc), item, index))
        except Exception as exc:  # noqa: BLE001 - report per-row import failures.
            errors.append(_attach_import_item_metadata(_format_import_runtime_error(index, exc), item, index))
    return succeeded, errors


def generate_crud_router(config: AdminConfig[ModelT]) -> APIRouter:
    """Generate a FastAPI router with standard CRUD endpoints."""
    path_prefix = config.get_path()
    router = APIRouter(prefix=f"/{path_prefix}", tags=[path_prefix])

    CreateSchema, UpdateSchema, ReadSchema = generate_schemas(config)
    service = GenericCrudService(config)
    permission_codes = config.get_permission_codes()
    capabilities = config.get_capabilities()

    async def record_resource_audit(
        session: AsyncSession,
        *,
        request: Request,
        actor: Any,
        action: str,
        target_id: str | None = None,
        target_name: str | None = None,
        detail: dict[str, Any] | None = None,
    ) -> None:
        from app.services.system.operations import record_audit_log

        await record_audit_log(
            session,
            module=f"auto.{config.get_path()}",
            action=action,
            actor=actor,
            target_type=config.model.__name__,
            target_id=target_id,
            target_name=target_name,
            ip_address=_extract_request_ip(request),
            message=f"{config.label} resource {action}.",
            detail={
                "resource": config.get_resource_name(),
                "path": config.get_path(),
                **(detail or {}),
            },
        )

    @router.get("", response_model=AutoCrudListResponse)
    async def list_endpoint(
        request: Request,
        page: int = Query(1, ge=1),
        page_size: int = Query(config.page_size, ge=1, le=200),
        q: str | None = Query(None),
        sort: str | None = Query(None),
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["view"])),
    ) -> AutoCrudListResponse:
        filters = {
            field_name: request.query_params.get(field_name)
            for field_name in config.filter_fields
            if request.query_params.get(field_name) not in (None, "")
        }
        return await service.list_all(
            session,
            page=page,
            page_size=page_size,
            search_query=q,
            sort=sort,
            filters=filters,
        )

    if capabilities.exportable:

        @router.get("/export")
        async def export_endpoint(
            request: Request,
            format: str = Query("json", pattern="^(json|csv)$"),
            q: str | None = Query(None),
            sort: str | None = Query(None),
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["view"])),
        ) -> Response:
            filters = {
                field_name: request.query_params.get(field_name)
                for field_name in config.filter_fields
                if request.query_params.get(field_name) not in (None, "")
            }
            items = await service.list_for_export(
                session,
                search_query=q,
                sort=sort,
                filters=filters,
            )
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="export",
                detail={"format": format, "count": len(items), "filters": filters},
            )
            await session.commit()

            filename = f"{config.get_path()}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.{format}"
            headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
            if format == "csv":
                buffer = io.StringIO()
                fieldnames = config.get_all_field_names()
                writer = csv.DictWriter(buffer, fieldnames=fieldnames, extrasaction="ignore")
                writer.writeheader()
                for item in items:
                    writer.writerow({
                        field_name: json.dumps(value, ensure_ascii=False, default=_json_default)
                        if isinstance(value, (dict, list))
                        else value
                        for field_name, value in item.items()
                    })
                return Response(
                    content=buffer.getvalue(),
                    media_type="text/csv; charset=utf-8",
                    headers=headers,
                )

            return Response(
                content=json.dumps(items, ensure_ascii=False, default=_json_default),
                media_type="application/json",
                headers=headers,
            )

    if capabilities.create:

        @router.post("", response_model=ReadSchema, status_code=status.HTTP_201_CREATED)
        async def create_endpoint(
            request: Request,
            payload: CreateSchema,  # type: ignore[valid-type]
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["create"])),
        ) -> Any:
            data = payload.model_dump(exclude_unset=True)  # type: ignore[attr-defined]
            instance = await service.create(session, data)
            serialized = service.serialize_instance(instance)
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="create",
                target_id=str(serialized.get("id")) if serialized.get("id") else None,
                target_name=_target_name(serialized),
                detail={"fields": sorted(data.keys())},
            )
            await session.commit()
            await session.refresh(instance)
            return instance

    if capabilities.importable:

        @router.post("/import", response_model=AutoCrudImportResponse)
        async def import_endpoint(
            request: Request,
            raw_payload: Any = Body(...),
            dry_run: bool = Query(False),
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["create"])),
        ) -> AutoCrudImportResponse:
            payload = _normalize_import_payload(raw_payload)
            valid, errors = await _run_import_validation(
                session=session,
                service=service,
                schema=CreateSchema,
                items=payload.items,
                dry_run=dry_run,
            )

            batch_id = uuid4().hex
            import_status = _resolve_import_status(dry_run=dry_run, failed=len(errors))
            response = AutoCrudImportResponse(
                batch_id=batch_id,
                status=import_status,
                total=len(payload.items),
                processed=len(payload.items),
                progress=100,
                created=0 if dry_run else valid,
                failed=len(errors),
                can_retry=_can_retry_import_status(import_status),
                errors=errors,
                dry_run=dry_run,
                valid=valid,
            )
            task_id = await task_queue.delay(
                "admin.resource.import.completed",
                {
                    "resource": config.get_resource_name(),
                    "path": config.get_path(),
                    **response.model_dump(mode="json"),
                },
            )
            response.task_id = task_id
            from app.services.system.operations import record_admin_import_batch

            await record_admin_import_batch(
                session,
                batch_id=batch_id,
                task_id=task_id,
                resource=config.get_resource_name(),
                path=config.get_path(),
                status=response.status,
                dry_run=response.dry_run,
                total=response.total,
                processed=response.processed,
                progress=response.progress,
                valid=response.valid,
                created=response.created,
                failed=response.failed,
                can_cancel=response.can_cancel,
                can_retry=response.can_retry,
                errors=[error.model_dump(mode="json") for error in response.errors],
                actor=current_user,
                message=f"{config.label} import {'dry-run' if dry_run else 'commit'} {response.status}.",
            )

            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="import-dry-run" if dry_run else "import",
                detail={
                    "batch_id": batch_id,
                    "task_id": task_id,
                    "status": response.status,
                    "total": response.total,
                    "processed": response.processed,
                    "progress": response.progress,
                    "created": response.created,
                    "valid": response.valid,
                    "failed": response.failed,
                    "dry_run": response.dry_run,
                    "can_cancel": response.can_cancel,
                    "can_retry": response.can_retry,
                },
            )
            await session.commit()
            return response

        @router.post("/import-jobs", response_model=AutoCrudImportJobResponse, status_code=status.HTTP_202_ACCEPTED)
        async def import_job_endpoint(
            request: Request,
            file: UploadFile = File(...),
            dry_run: bool = Query(False),
            idempotency_key: str | None = Query(None, max_length=128),
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["create"])),
        ) -> AutoCrudImportJobResponse:
            if not settings.admin_import_async_enabled:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Async import is disabled.",
                )
            normalized_idempotency_key = idempotency_key.strip() if idempotency_key else None
            if normalized_idempotency_key:
                from app.services.system.operations import get_admin_import_batch_by_idempotency_key

                existing = await get_admin_import_batch_by_idempotency_key(
                    session,
                    path=config.get_path(),
                    idempotency_key=normalized_idempotency_key,
                )
                if existing:
                    if existing.status in {"queued", "processing", "validated", "completed"}:
                        return AutoCrudImportJobResponse(
                            batch_id=existing.batch_id,
                            task_id=existing.task_id,
                            status=existing.status,
                            total=existing.total,
                            processed=existing.processed,
                            progress=existing.progress,
                            can_cancel=existing.can_cancel,
                            can_retry=existing.can_retry,
                            dry_run=existing.dry_run,
                            mode=existing.mode,
                        )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail=(
                            "An import batch with the same idempotency_key already reached "
                            f"'{existing.status}'. Retry the existing batch instead."
                        ),
                    )

            extension = _validate_import_job_file(file)
            data = await file.read()
            max_size = max(1, settings.admin_import_max_file_size_mb) * 1024 * 1024
            if len(data) > max_size:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="Import file exceeds the configured size limit.",
                )
            items = _normalize_import_file_bytes(data, file.filename)
            batch_id = uuid4().hex
            source_path = f"admin-imports/{config.get_path()}/{batch_id}/source.{extension}"
            source_hash = hashlib.sha256(data).hexdigest()
            await _upload_bytes(get_storage(), source_path, data, file.content_type or "application/json")
            from app.services.system.operations import build_admin_import_batch_expires_at, record_admin_import_batch

            await record_admin_import_batch(
                session,
                batch_id=batch_id,
                task_id=None,
                resource=config.get_resource_name(),
                path=config.get_path(),
                status="queued",
                dry_run=dry_run,
                total=len(items),
                processed=0,
                progress=0,
                valid=0,
                created=0,
                failed=0,
                can_cancel=True,
                can_retry=False,
                errors=[],
                actor=current_user,
                message=f"{config.label} async import queued.",
                mode="dry_run" if dry_run else "commit",
                source_type="uploaded_file",
                source_artifact_path=source_path,
                source_filename=file.filename,
                source_size=len(data),
                source_hash=source_hash,
                idempotency_key=normalized_idempotency_key,
                max_attempts=settings.admin_import_max_attempts,
                expires_at=build_admin_import_batch_expires_at(source=True, report=True),
            )
            task_id = await task_queue.delay("admin.resource.import.execute", batch_id, config.get_path())
            from app.services.system.operations import update_admin_import_batch_state

            await update_admin_import_batch_state(
                session,
                batch_id,
                task_id=task_id,
                event_type="queued",
                event_detail={"task_id": task_id, "source_size": len(data)},
                actor=current_user,
            )
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="import-queued",
                detail={
                    "batch_id": batch_id,
                    "task_id": task_id,
                    "dry_run": dry_run,
                    "total": len(items),
                    "source_filename": file.filename,
                    "idempotency_key": normalized_idempotency_key,
                },
            )
            await session.commit()
            return AutoCrudImportJobResponse(
                batch_id=batch_id,
                task_id=task_id,
                status="queued",
                total=len(items),
                dry_run=dry_run,
                mode="dry_run" if dry_run else "commit",
            )

    @router.get("/{obj_id}", response_model=ReadSchema)
    async def detail_endpoint(
        obj_id: UUID,
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["view"])),
    ) -> Any:
        instance = await service.get(session, obj_id)
        if instance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
            )
        return instance

    if capabilities.update:

        @router.put("/{obj_id}", response_model=ReadSchema)
        async def update_endpoint(
            obj_id: UUID,
            request: Request,
            payload: UpdateSchema,  # type: ignore[valid-type]
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["update"])),
        ) -> Any:
            data = payload.model_dump(
                exclude_unset=True, exclude_none=True
            )  # type: ignore[attr-defined]
            instance = await service.update(session, obj_id, data)
            if instance is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
                )
            serialized = service.serialize_instance(instance)
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="update",
                target_id=str(obj_id),
                target_name=_target_name(serialized),
                detail={"fields": sorted(data.keys())},
            )
            await session.commit()
            await session.refresh(instance)
            return instance

    if capabilities.delete:

        @router.post("/bulk-delete", response_model=AutoCrudBulkActionResponse)
        async def bulk_delete_endpoint(
            request: Request,
            payload: AutoCrudBulkDeletePayload,
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["delete"])),
        ) -> AutoCrudBulkActionResponse:
            items: list[dict[str, Any]] = []
            succeeded = 0
            for obj_id in payload.ids:
                instance = await service.get(session, obj_id)
                if instance is None:
                    items.append(
                        {
                            "id": str(obj_id),
                            "status": "failed",
                            "message": "Not found",
                        }
                    )
                    continue
                serialized = service.serialize_instance(instance)
                await session.delete(instance)
                succeeded += 1
                items.append(
                    {
                        "id": str(obj_id),
                        "status": "success",
                        "name": _target_name(serialized),
                    }
                )

            await session.flush()
            response = AutoCrudBulkActionResponse(
                action="bulk-delete",
                total=len(payload.ids),
                succeeded=succeeded,
                failed=len(payload.ids) - succeeded,
                items=items,
            )
            task_id = await task_queue.delay(
                "admin.resource.bulk_action.completed",
                response.model_dump(mode="json"),
            )
            response.task_id = task_id
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="bulk-delete",
                detail={
                    "total": response.total,
                    "succeeded": response.succeeded,
                    "failed": response.failed,
                    "task_id": task_id,
                },
            )
            await session.commit()
            return response

        @router.delete("/{obj_id}", status_code=status.HTTP_204_NO_CONTENT)
        async def delete_endpoint(
            obj_id: UUID,
            request: Request,
            session: AsyncSession = Depends(get_db_session),
            current_user: Any = Depends(require_permission(permission_codes["delete"])),
        ) -> None:
            instance = await service.get(session, obj_id)
            if instance is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
                )
            serialized = service.serialize_instance(instance)
            await session.delete(instance)
            await session.flush()
            await record_resource_audit(
                session,
                request=request,
                actor=current_user,
                action="delete",
                target_id=str(obj_id),
                target_name=_target_name(serialized),
            )
            await session.commit()

    return router
