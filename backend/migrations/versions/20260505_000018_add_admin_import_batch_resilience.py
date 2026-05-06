"""add admin import batch resilience fields

Revision ID: 20260505_000018
Revises: 20260505_000017
Create Date: 2026-05-05 23:20:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260505_000018"
down_revision = "20260505_000017"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("admin_import_batches", sa.Column("idempotency_key", sa.String(length=128), nullable=True))
    op.add_column(
        "admin_import_batches",
        sa.Column("execution_attempt", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "admin_import_batches",
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column("admin_import_batches", sa.Column("locked_by", sa.String(length=128), nullable=True))
    op.add_column("admin_import_batches", sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("admin_import_batches", sa.Column("heartbeat_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("admin_import_batches", sa.Column("recovery_action", sa.String(length=32), nullable=True))
    op.add_column("admin_import_batches", sa.Column("last_recovered_at", sa.DateTime(timezone=True), nullable=True))

    op.create_index("ix_admin_import_batches_idempotency_key", "admin_import_batches", ["idempotency_key"], unique=False)
    op.create_index("ix_admin_import_batches_locked_by", "admin_import_batches", ["locked_by"], unique=False)
    op.create_index("ix_admin_import_batches_heartbeat_at", "admin_import_batches", ["heartbeat_at"], unique=False)
    op.create_index("ix_admin_import_batches_recovery_action", "admin_import_batches", ["recovery_action"], unique=False)
    op.create_index(
        "uq_admin_import_batches_path_idempotency_key",
        "admin_import_batches",
        ["path", "idempotency_key"],
        unique=True,
        postgresql_where=sa.text("idempotency_key IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("uq_admin_import_batches_path_idempotency_key", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_recovery_action", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_heartbeat_at", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_locked_by", table_name="admin_import_batches")
    op.drop_index("ix_admin_import_batches_idempotency_key", table_name="admin_import_batches")
    op.drop_column("admin_import_batches", "last_recovered_at")
    op.drop_column("admin_import_batches", "recovery_action")
    op.drop_column("admin_import_batches", "heartbeat_at")
    op.drop_column("admin_import_batches", "locked_at")
    op.drop_column("admin_import_batches", "locked_by")
    op.drop_column("admin_import_batches", "max_attempts")
    op.drop_column("admin_import_batches", "execution_attempt")
    op.drop_column("admin_import_batches", "idempotency_key")
