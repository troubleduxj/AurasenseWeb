"""add system config and audit log

Revision ID: 20260419_000004
Revises: 20260419_000003
Create Date: 2026-04-19 20:15:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260419_000004"
down_revision = "20260419_000003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_config_entries",
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("value_type", sa.String(length=32), nullable=False, server_default="string"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_secret", sa.Boolean(), nullable=False, server_default=sa.text("false")),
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
        sa.UniqueConstraint("key"),
    )
    op.create_index(op.f("ix_system_config_entries_category"), "system_config_entries", ["category"], unique=False)
    op.create_index(op.f("ix_system_config_entries_key"), "system_config_entries", ["key"], unique=False)

    op.create_table(
        "system_audit_logs",
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("actor_username", sa.String(length=64), nullable=True),
        sa.Column("module", sa.String(length=64), nullable=False),
        sa.Column("action", sa.String(length=64), nullable=False),
        sa.Column("target_type", sa.String(length=64), nullable=True),
        sa.Column("target_id", sa.String(length=128), nullable=True),
        sa.Column("target_name", sa.String(length=255), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="success"),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("detail", sa.JSON(), nullable=False),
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
        sa.ForeignKeyConstraint(["actor_user_id"], ["system_users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_system_audit_logs_actor_user_id"), "system_audit_logs", ["actor_user_id"], unique=False)
    op.create_index(op.f("ix_system_audit_logs_actor_username"), "system_audit_logs", ["actor_username"], unique=False)
    op.create_index(op.f("ix_system_audit_logs_module"), "system_audit_logs", ["module"], unique=False)
    op.create_index(op.f("ix_system_audit_logs_status"), "system_audit_logs", ["status"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_system_audit_logs_status"), table_name="system_audit_logs")
    op.drop_index(op.f("ix_system_audit_logs_module"), table_name="system_audit_logs")
    op.drop_index(op.f("ix_system_audit_logs_actor_username"), table_name="system_audit_logs")
    op.drop_index(op.f("ix_system_audit_logs_actor_user_id"), table_name="system_audit_logs")
    op.drop_table("system_audit_logs")
    op.drop_index(op.f("ix_system_config_entries_key"), table_name="system_config_entries")
    op.drop_index(op.f("ix_system_config_entries_category"), table_name="system_config_entries")
    op.drop_table("system_config_entries")
