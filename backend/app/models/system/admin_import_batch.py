from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, JSON, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class AdminImportBatch(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persistent summary for a generic admin resource import."""

    __tablename__ = "admin_import_batches"

    batch_id: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    task_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    resource: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    path: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    mode: Mapped[str] = mapped_column(String(32), nullable=False, default="commit", server_default="commit", index=True)
    dry_run: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false", index=True)
    total: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    valid: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    created: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    can_cancel: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false")
    can_retry: Mapped[bool] = mapped_column(nullable=False, default=False, server_default="false")
    actor_user_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("system_users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    actor_username: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    error_summary: Mapped[list[dict[str, Any]]] = mapped_column(JSON, nullable=False, default=list)
    report_snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_type: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    source_artifact_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    source_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_size: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    source_hash: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    report_artifact_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    csv_report_artifact_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    retry_of_batch_id: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    execution_attempt: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    max_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=1, server_default="1")
    locked_by: Mapped[str | None] = mapped_column(String(128), nullable=True, index=True)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    recovery_action: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    last_recovered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancel_requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)


class AdminImportBatchEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Execution event for a generic admin resource import batch."""

    __tablename__ = "admin_import_batch_events"

    batch_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    detail: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    actor_user_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("system_users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    actor_username: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
