"""add platform plugin states table

Revision ID: 20260502_000012
Revises: 20260428_000011
Create Date: 2026-05-02 16:12:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260502_000012"
down_revision = "20260428_000011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "platform_plugin_states",
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("version", sa.String(length=32), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")
        ),
        sa.Column("migration_version", sa.String(length=32), nullable=True),
        sa.Column("migration_branch", sa.String(length=64), nullable=True),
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
        sa.UniqueConstraint("name"),
    )
    op.create_index(
        op.f("ix_platform_plugin_states_name"),
        "platform_plugin_states",
        ["name"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_platform_plugin_states_name"),
        table_name="platform_plugin_states",
    )
    op.drop_table("platform_plugin_states")
