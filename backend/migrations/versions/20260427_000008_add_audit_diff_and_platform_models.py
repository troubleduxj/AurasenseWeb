"""add audit diff and platform models

Revision ID: 20260427_000008
Revises: 20260421_000007
Create Date: 2026-04-27 12:59:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260427_000008"
down_revision = "20260421_000007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add missing columns to system_audit_logs
    op.add_column(
        "system_audit_logs", sa.Column("user_agent", sa.Text(), nullable=True)
    )
    op.add_column(
        "system_audit_logs", sa.Column("session_id", sa.Uuid(), nullable=True)
    )
    op.add_column(
        "system_audit_logs", sa.Column("before_value", sa.JSON(), nullable=True)
    )
    op.add_column(
        "system_audit_logs", sa.Column("after_value", sa.JSON(), nullable=True)
    )
    op.add_column("system_audit_logs", sa.Column("diff", sa.JSON(), nullable=True))
    op.create_index(
        op.f("ix_system_audit_logs_session_id"),
        "system_audit_logs",
        ["session_id"],
        unique=False,
    )

    # Platform notification templates
    op.create_table(
        "platform_notification_templates",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("channels", sa.JSON(), nullable=False),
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
        sa.UniqueConstraint("code"),
    )

    # Platform notifications
    op.create_table(
        "platform_notifications",
        sa.Column("template_code", sa.String(length=64), nullable=False),
        sa.Column("recipient_user_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column(
            "priority", sa.String(length=16), nullable=False, server_default="normal"
        ),
        sa.Column(
            "status", sa.String(length=16), nullable=False, server_default="pending"
        ),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("variables", sa.JSON(), nullable=False),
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
        sa.ForeignKeyConstraint(
            ["recipient_user_id"], ["system_users.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_platform_notifications_recipient_user_id"),
        "platform_notifications",
        ["recipient_user_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_notifications_status"),
        "platform_notifications",
        ["status"],
        unique=False,
    )

    # Platform webhook subscriptions
    op.create_table(
        "platform_webhook_subscriptions",
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("url", sa.String(length=512), nullable=False),
        sa.Column("events", sa.JSON(), nullable=False),
        sa.Column("secret", sa.String(length=256), nullable=False),
        sa.Column(
            "active", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("last_status", sa.String(length=16), nullable=True),
        sa.Column("last_response", sa.Text(), nullable=True),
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

    # Platform API keys
    op.create_table(
        "platform_api_keys",
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("key_hash", sa.String(length=128), nullable=False),
        sa.Column("key_prefix", sa.String(length=16), nullable=False),
        sa.Column("owner_id", sa.Uuid(), nullable=False),
        sa.Column("scopes", sa.JSON(), nullable=False),
        sa.Column("rate_limit", sa.String(length=64), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "active", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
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
        op.f("ix_platform_api_keys_key_prefix"),
        "platform_api_keys",
        ["key_prefix"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_api_keys_owner_id"),
        "platform_api_keys",
        ["owner_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_platform_api_keys_owner_id"), table_name="platform_api_keys")
    op.drop_index(
        op.f("ix_platform_api_keys_key_prefix"), table_name="platform_api_keys"
    )
    op.drop_table("platform_api_keys")
    op.drop_table("platform_webhook_subscriptions")
    op.drop_index(
        op.f("ix_platform_notifications_status"), table_name="platform_notifications"
    )
    op.drop_index(
        op.f("ix_platform_notifications_recipient_user_id"),
        table_name="platform_notifications",
    )
    op.drop_table("platform_notifications")
    op.drop_table("platform_notification_templates")
    op.drop_index(
        op.f("ix_system_audit_logs_session_id"), table_name="system_audit_logs"
    )
    op.drop_column("system_audit_logs", "diff")
    op.drop_column("system_audit_logs", "after_value")
    op.drop_column("system_audit_logs", "before_value")
    op.drop_column("system_audit_logs", "session_id")
    op.drop_column("system_audit_logs", "user_agent")
