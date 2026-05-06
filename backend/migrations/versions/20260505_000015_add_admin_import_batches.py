"""add admin import batch summaries

Revision ID: 20260505_000015
Revises: 20260504_000014
Create Date: 2026-05-05 19:40:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260505_000015"
down_revision = "20260504_000014"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admin_import_batches",
        sa.Column("batch_id", sa.String(length=64), nullable=False),
        sa.Column("task_id", sa.String(length=64), nullable=True),
        sa.Column("resource", sa.String(length=128), nullable=False),
        sa.Column("path", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("dry_run", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("total", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("valid", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("actor_username", sa.String(length=64), nullable=True),
        sa.Column("error_summary", sa.JSON(), nullable=False),
        sa.Column("report_snapshot", sa.JSON(), nullable=False),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["system_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("batch_id"),
    )
    op.create_index("ix_admin_import_batches_batch_id", "admin_import_batches", ["batch_id"], unique=False)
    op.create_index("ix_admin_import_batches_task_id", "admin_import_batches", ["task_id"], unique=False)
    op.create_index("ix_admin_import_batches_resource", "admin_import_batches", ["resource"], unique=False)
    op.create_index("ix_admin_import_batches_path", "admin_import_batches", ["path"], unique=False)
    op.create_index("ix_admin_import_batches_status", "admin_import_batches", ["status"], unique=False)
    op.create_index("ix_admin_import_batches_dry_run", "admin_import_batches", ["dry_run"], unique=False)
    op.create_index("ix_admin_import_batches_actor_user_id", "admin_import_batches", ["actor_user_id"], unique=False)
    op.create_index("ix_admin_import_batches_actor_username", "admin_import_batches", ["actor_username"], unique=False)
    op.create_index(
        "ix_admin_import_batches_resource_created_at",
        "admin_import_batches",
        ["resource", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_admin_import_batches_resource_created_at", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_actor_username", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_actor_user_id", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_dry_run", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_status", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_path", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_resource", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_task_id", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_batch_id", table_name="admin_import_batches")
    op.drop_table("admin_import_batches")
