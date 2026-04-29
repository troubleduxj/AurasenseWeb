"""add system departments

Revision ID: 20260419_000005
Revises: 20260419_000004
Create Date: 2026-04-19 21:55:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260419_000005"
down_revision = "20260419_000004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_departments",
        sa.Column("parent_id", sa.Uuid(), nullable=True),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("leader", sa.String(length=64), nullable=True),
        sa.Column("contact_phone", sa.String(length=32), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["parent_id"], ["system_departments.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_system_departments_code"), "system_departments", ["code"], unique=False)
    op.create_index(op.f("ix_system_departments_parent_id"), "system_departments", ["parent_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_system_departments_parent_id"), table_name="system_departments")
    op.drop_index(op.f("ix_system_departments_code"), table_name="system_departments")
    op.drop_table("system_departments")
