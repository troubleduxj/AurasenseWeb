"""add notification channel configs and delivery logs

Revision ID: 20260504_000014
Revises: 20260502_000013
Create Date: 2026-05-04 16:20:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260504_000014"
down_revision = "20260502_000013"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "platform_notification_channel_configs",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("channel_type", sa.String(length=32), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("config_json", sa.JSON(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(
        "ix_platform_notification_channel_configs_code",
        "platform_notification_channel_configs",
        ["code"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_channel_configs_channel_type",
        "platform_notification_channel_configs",
        ["channel_type"],
        unique=False,
    )

    op.create_table(
        "platform_notification_delivery_logs",
        sa.Column("notification_id", sa.Uuid(), nullable=True),
        sa.Column("channel_config_id", sa.Uuid(), nullable=True),
        sa.Column("channel_type", sa.String(length=32), nullable=False),
        sa.Column("recipient", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"),
        sa.Column("title", sa.String(length=255), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("meta", sa.JSON(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["channel_config_id"], ["platform_notification_channel_configs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["notification_id"], ["platform_notifications.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_platform_notification_delivery_logs_notification_id",
        "platform_notification_delivery_logs",
        ["notification_id"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_delivery_logs_channel_config_id",
        "platform_notification_delivery_logs",
        ["channel_config_id"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_delivery_logs_channel_type",
        "platform_notification_delivery_logs",
        ["channel_type"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_delivery_logs_recipient",
        "platform_notification_delivery_logs",
        ["recipient"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_delivery_logs_status",
        "platform_notification_delivery_logs",
        ["status"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notification_delivery_status",
        "platform_notification_delivery_logs",
        ["status", "channel_type"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_platform_notification_delivery_status", table_name="platform_notification_delivery_logs")
    op.drop_index("ix_platform_notification_delivery_logs_status", table_name="platform_notification_delivery_logs")
    op.drop_index("ix_platform_notification_delivery_logs_recipient", table_name="platform_notification_delivery_logs")
    op.drop_index("ix_platform_notification_delivery_logs_channel_type", table_name="platform_notification_delivery_logs")
    op.drop_index("ix_platform_notification_delivery_logs_channel_config_id", table_name="platform_notification_delivery_logs")
    op.drop_index("ix_platform_notification_delivery_logs_notification_id", table_name="platform_notification_delivery_logs")
    op.drop_table("platform_notification_delivery_logs")

    op.drop_index("ix_platform_notification_channel_configs_channel_type", table_name="platform_notification_channel_configs")
    op.drop_index("ix_platform_notification_channel_configs_code", table_name="platform_notification_channel_configs")
    op.drop_table("platform_notification_channel_configs")
