"""add admin import batch progress fields

Revision ID: 20260505_000016
Revises: 20260505_000015
Create Date: 2026-05-05 21:20:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260505_000016"
down_revision = "20260505_000015"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "admin_import_batches",
        sa.Column("processed", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "admin_import_batches",
        sa.Column("progress", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "admin_import_batches",
        sa.Column("can_cancel", sa.Boolean(), nullable=False, server_default="false"),
    )
    op.add_column(
        "admin_import_batches",
        sa.Column("can_retry", sa.Boolean(), nullable=False, server_default="false"),
    )

    op.execute(
        """
        UPDATE admin_import_batches
        SET processed = total,
            progress = CASE WHEN total > 0 THEN 100 ELSE 100 END,
            can_cancel = false,
            can_retry = status IN ('failed', 'completed_with_errors')
        """
    )


def downgrade() -> None:
    op.drop_column("admin_import_batches", "can_retry")
    op.drop_column("admin_import_batches", "can_cancel")
    op.drop_column("admin_import_batches", "progress")
    op.drop_column("admin_import_batches", "processed")
