from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemConfigBase(SchemaBase):
    key: str
    name: str
    category: str = "general"
    value: str
    value_type: str = "string"
    description: str | None = None
    sort: int = 0
    enabled: bool = True
    is_system: bool = False
    is_secret: bool = False


class SystemConfigCreate(SystemConfigBase):
    pass


class SystemConfigUpdate(SchemaBase):
    name: str | None = None
    category: str | None = None
    value: str | None = None
    value_type: str | None = None
    description: str | None = None
    sort: int | None = None
    enabled: bool | None = None
    is_system: bool | None = None
    is_secret: bool | None = None


class SystemConfigRead(SystemConfigBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


class SystemAuditLogRead(SchemaBase):
    id: UUID
    actor_user_id: UUID | None = None
    actor_username: str | None = None
    module: str
    action: str
    target_type: str | None = None
    target_id: str | None = None
    target_name: str | None = None
    status: str
    ip_address: str | None = None
    message: str | None = None
    detail: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime


class SystemAuditLogListResponse(SchemaBase):
    items: list[SystemAuditLogRead]
    total: int
    page: int
    page_size: int


class AdminImportBatchRead(SchemaBase):
    id: UUID
    batch_id: str
    task_id: str | None = None
    resource: str
    path: str
    status: str
    mode: str = "commit"
    dry_run: bool
    total: int
    processed: int
    progress: int
    valid: int
    created: int
    failed: int
    can_cancel: bool
    can_retry: bool
    actor_user_id: UUID | None = None
    actor_username: str | None = None
    error_summary: list[dict[str, Any]] = Field(default_factory=list)
    report_snapshot: dict[str, Any] = Field(default_factory=dict)
    message: str | None = None
    source_type: str | None = None
    source_artifact_path: str | None = None
    source_filename: str | None = None
    source_size: int = 0
    source_hash: str | None = None
    idempotency_key: str | None = None
    report_artifact_path: str | None = None
    csv_report_artifact_path: str | None = None
    retry_of_batch_id: str | None = None
    execution_attempt: int = 0
    max_attempts: int = 1
    locked_by: str | None = None
    locked_at: datetime | None = None
    heartbeat_at: datetime | None = None
    recovery_action: str | None = None
    last_recovered_at: datetime | None = None
    cancel_requested_at: datetime | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    expires_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class AdminImportBatchListResponse(SchemaBase):
    items: list[AdminImportBatchRead]
    total: int
    page: int
    page_size: int


class AdminImportBatchEventRead(SchemaBase):
    id: UUID
    batch_id: str
    event_type: str
    message: str | None = None
    detail: dict[str, Any] = Field(default_factory=dict)
    actor_user_id: UUID | None = None
    actor_username: str | None = None
    created_at: datetime
    updated_at: datetime


class AdminImportBatchMetricsRecentFailure(SchemaBase):
    batch_id: str
    resource: str
    status: str
    message: str | None = None
    created_at: datetime


class AdminImportBatchMetricsRead(SchemaBase):
    total: int = 0
    queued: int = 0
    processing: int = 0
    cancelling: int = 0
    cancelled: int = 0
    validated: int = 0
    failed: int = 0
    completed: int = 0
    completed_with_errors: int = 0
    retryable: int = 0
    stale_processing: int = 0
    failure_rate: float = 0
    average_duration_seconds: float = 0
    p95_duration_seconds: float = 0
    recent_failures: list[AdminImportBatchMetricsRecentFailure] = Field(default_factory=list)


class AdminImportBatchRecoverResponse(SchemaBase):
    scanned: int = 0
    recovered: int = 0
    failed: int = 0
    requeued: int = 0
    cancelled: int = 0
