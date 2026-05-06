"""extend admin import batches for async operations

Revision ID: 20260505_000017
Revises: 20260505_000016
Create Date: 2026-05-05 22:10:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260505_000017"
down_revision = "20260505_000016"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "admin_import_batches",
        sa.Column("mode", sa.String(length=32), nullable=False, server_default="commit"),
    )
    op.add_column("admin_import_batches", sa.Column("source_type", sa.String(length=32), nullable=True))
    op.add_column("admin_import_batches", sa.Column("source_artifact_path", sa.String(length=512), nullable=True))
    op.add_column("admin_import_batches", sa.Column("source_filename", sa.String(length=255), nullable=True))
    op.add_column(
        "admin_import_batches",
        sa.Column("source_size", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("admin_import_batches", sa.Column("source_hash", sa.String(length=128), nullable=True))
    op.add_column("admin_import_batches", sa.Column("report_artifact_path", sa.String(length=512), nullable=True))
    op.add_column("admin_import_batches", sa.Column("csv_report_artifact_path", sa.String(length=512), nullable=True))
    op.add_column("admin_import_batches", sa.Column("retry_of_batch_id", sa.String(length=64), nullable=True))
    op.add_column(
        "admin_import_batches",
        sa.Column("cancel_requested_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column("admin_import_batches", sa.Column("started_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("admin_import_batches", sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("admin_import_batches", sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_admin_import_batches_mode", "admin_import_batches", ["mode"], unique=False)
    op.create_index("ix_admin_import_batches_source_type", "admin_import_batches", ["source_type"], unique=False)
    op.create_index("ix_admin_import_batches_source_hash", "admin_import_batches", ["source_hash"], unique=False)
    op.create_index(
        "ix_admin_import_batches_retry_of_batch_id",
        "admin_import_batches",
        ["retry_of_batch_id"],
        unique=False,
    )
    op.create_index("ix_admin_import_batches_expires_at", "admin_import_batches", ["expires_at"], unique=False)

    op.execute("UPDATE admin_import_batches SET mode = CASE WHEN dry_run THEN 'dry_run' ELSE 'commit' END")

    op.create_table(
        "admin_import_batch_events",
        sa.Column("batch_id", sa.String(length=64), nullable=False),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("detail", sa.JSON(), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("actor_username", sa.String(length=64), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["system_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_admin_import_batch_events_batch_id", "admin_import_batch_events", ["batch_id"], unique=False)
    op.create_index("ix_admin_import_batch_events_event_type", "admin_import_batch_events", ["event_type"], unique=False)
    op.create_index(
        "ix_admin_import_batch_events_actor_user_id",
        "admin_import_batch_events",
        ["actor_user_id"],
        unique=False,
    )
    op.create_index(
        "ix_admin_import_batch_events_actor_username",
        "admin_import_batch_events",
        ["actor_username"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_admin_import_batch_events_actor_username", table_name="admin_import_batch_events")
    op.drop_index("ix_admin_import_batch_events_actor_user_id", table_name="admin_import_batch_events")
    op.drop_index("ix_admin_import_batch_events_event_type", table_name="admin_import_batch_events")
    op.drop_index("ix_admin_import_batch_events_batch_id", table_name="admin_import_batch_events")
    op.drop_table("admin_import_batch_events")
    op.drop_index("ix_admin_import_batches_expires_at", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_retry_of_batch_id", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_source_hash", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_source_type", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_mode", table_name="admin_import_batches")
    op.drop_column("admin_import_batches", "expires_at")
    op.drop_column("admin_import_batches", "finished_at")
    op.drop_column("admin_import_batches", "started_at")
    op.drop_column("admin_import_batches", "cancel_requested_at")
    op.drop_column("admin_import_batches", "retry_of_batch_id")
    op.drop_column("admin_import_batches", "csv_report_artifact_path")
    op.drop_column("admin_import_batches", "report_artifact_path")
    op.drop_column("admin_import_batches", "source_hash")
    op.drop_column("admin_import_batches", "source_size")
    op.drop_column("admin_import_batches", "source_filename")
    op.drop_column("admin_import_batches", "source_artifact_path")
    op.drop_column("admin_import_batches", "source_type")
    op.drop_column("admin_import_batches", "mode")
