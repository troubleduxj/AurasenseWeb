"""add system dictionary

Revision ID: 20260420_000006
Revises: 20260419_000005
Create Date: 2026-04-20 14:15:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260420_000006"
down_revision = "20260419_000005"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_dict_types",
        sa.Column("code", sa.String(length=128), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False, server_default="general"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_system_dict_types_category"), "system_dict_types", ["category"], unique=False)
    op.create_index(op.f("ix_system_dict_types_code"), "system_dict_types", ["code"], unique=False)

    op.create_table(
        "system_dict_data",
        sa.Column("dict_type_id", sa.Uuid(), nullable=False),
        sa.Column("label", sa.String(length=128), nullable=False),
        sa.Column("value", sa.String(length=128), nullable=False),
        sa.Column("color", sa.String(length=32), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["dict_type_id"], ["system_dict_types.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("dict_type_id", "value", name="uq_system_dict_data_type_value"),
    )
    op.create_index(op.f("ix_system_dict_data_dict_type_id"), "system_dict_data", ["dict_type_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_system_dict_data_dict_type_id"), table_name="system_dict_data")
    op.drop_table("system_dict_data")
    op.drop_index(op.f("ix_system_dict_types_code"), table_name="system_dict_types")
    op.drop_index(op.f("ix_system_dict_types_category"), table_name="system_dict_types")
    op.drop_table("system_dict_types")
