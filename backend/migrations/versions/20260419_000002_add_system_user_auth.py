"""add system user auth

Revision ID: 20260419_000002
Revises: 20260418_000001
Create Date: 2026-04-19 13:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260419_000002"
down_revision = "20260418_000001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_users",
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("display_name", sa.String(length=128), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_superuser", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.UniqueConstraint("username"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_system_users_username"), "system_users", ["username"], unique=False)
    op.create_index(op.f("ix_system_users_email"), "system_users", ["email"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_system_users_email"), table_name="system_users")
    op.drop_index(op.f("ix_system_users_username"), table_name="system_users")
    op.drop_table("system_users")
