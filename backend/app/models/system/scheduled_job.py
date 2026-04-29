"""Scheduled job model for persistent cron/interval task definitions."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformScheduledJob(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A persistent scheduled job definition."""

    __tablename__ = "platform_scheduled_jobs"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    task_name: Mapped[str] = mapped_column(String(128), nullable=False)
    trigger_type: Mapped[str] = mapped_column(
        String(16), nullable=False, default="cron"
    )  # "cron" or "interval"
    trigger_config: Mapped[dict[str, object]] = mapped_column(
        JSON, nullable=False, default=dict
    )
    # e.g. cron:  {"hour": 2, "minute": 0}
    # e.g. interval: {"minutes": 5}
    args: Mapped[list[object]] = mapped_column(JSON, nullable=False, default=list)
    kwargs: Mapped[dict[str, object]] = mapped_column(
        JSON, nullable=False, default=dict
    )
    enabled: Mapped[bool] = mapped_column(default=True, nullable=False)
    last_run_at: Mapped[datetime | None] = mapped_column(nullable=True)
    last_status: Mapped[str | None] = mapped_column(String(16), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    next_run_at: Mapped[datetime | None] = mapped_column(nullable=True)
    run_count: Mapped[int] = mapped_column(default=0, nullable=False)
    max_runs: Mapped[int | None] = mapped_column(nullable=True)
