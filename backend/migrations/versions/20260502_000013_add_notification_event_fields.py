"""add notification event fields

Revision ID: 20260502_000013
Revises: 20260502_000012
Create Date: 2026-05-02 20:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260502_000013"
down_revision = "20260502_000012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "platform_notifications",
        sa.Column("category", sa.String(length=32), nullable=True, server_default="notification"),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("source_type", sa.String(length=32), nullable=True, server_default="system_notification"),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("target_route", sa.Text(), nullable=True),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("target_id", sa.String(length=128), nullable=True),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("target_label", sa.String(length=255), nullable=True),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("handled_state", sa.String(length=16), nullable=True, server_default="pending"),
    )
    op.add_column(
        "platform_notifications",
        sa.Column("handled_at", sa.DateTime(timezone=True), nullable=True),
    )

    op.execute(
        "UPDATE platform_notifications "
        "SET category = 'notification', source_type = 'system_notification', handled_state = 'pending' "
        "WHERE category IS NULL OR source_type IS NULL OR handled_state IS NULL"
    )

    op.alter_column("platform_notifications", "category", nullable=False)
    op.alter_column("platform_notifications", "source_type", nullable=False)
    op.alter_column("platform_notifications", "handled_state", nullable=False)

    op.create_index(
        "ix_platform_notifications_category",
        "platform_notifications",
        ["category"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notifications_source_type",
        "platform_notifications",
        ["source_type"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notifications_target_id",
        "platform_notifications",
        ["target_id"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notifications_handled_state",
        "platform_notifications",
        ["handled_state"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_platform_notifications_handled_state", table_name="platform_notifications")
    op.drop_index("ix_platform_notifications_target_id", table_name="platform_notifications")
    op.drop_index("ix_platform_notifications_source_type", table_name="platform_notifications")
    op.drop_index("ix_platform_notifications_category", table_name="platform_notifications")

    op.drop_column("platform_notifications", "handled_at")
    op.drop_column("platform_notifications", "handled_state")
    op.drop_column("platform_notifications", "target_label")
    op.drop_column("platform_notifications", "target_id")
    op.drop_column("platform_notifications", "target_route")
    op.drop_column("platform_notifications", "source_type")
    op.drop_column("platform_notifications", "category")
