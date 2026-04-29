"""add platform scheduled jobs

Revision ID: 20260427_000009
Revises: 20260427_000008
Create Date: 2026-04-27 13:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260427_000009"
down_revision = "20260427_000008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "platform_scheduled_jobs",
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("task_name", sa.String(length=128), nullable=False),
        sa.Column(
            "trigger_type", sa.String(length=16), nullable=False, server_default="cron"
        ),
        sa.Column("trigger_config", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("args", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("kwargs", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column(
            "enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
        sa.Column("last_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_status", sa.String(length=16), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("next_run_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("run_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_runs", sa.Integer(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_platform_scheduled_jobs_task_name"),
        "platform_scheduled_jobs",
        ["task_name"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_scheduled_jobs_enabled"),
        "platform_scheduled_jobs",
        ["enabled"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_platform_scheduled_jobs_enabled"), table_name="platform_scheduled_jobs"
    )
    op.drop_index(
        op.f("ix_platform_scheduled_jobs_task_name"),
        table_name="platform_scheduled_jobs",
    )
    op.drop_table("platform_scheduled_jobs")
