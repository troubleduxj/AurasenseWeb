"""add system role menu backbone

Revision ID: 20260419_000003
Revises: 20260419_000002
Create Date: 2026-04-19 16:45:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260419_000003"
down_revision = "20260419_000002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_roles",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.text("false")),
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
    op.create_index(op.f("ix_system_roles_code"), "system_roles", ["code"], unique=False)

    op.create_table(
        "system_menus",
        sa.Column("parent_id", sa.Uuid(), nullable=True),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=128), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=True),
        sa.Column("route_name", sa.String(length=128), nullable=True),
        sa.Column("component", sa.String(length=255), nullable=True),
        sa.Column("redirect", sa.String(length=255), nullable=True),
        sa.Column("icon", sa.String(length=64), nullable=True),
        sa.Column("permission_code", sa.String(length=128), nullable=True),
        sa.Column("menu_type", sa.String(length=32), nullable=False, server_default="page"),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_visible", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("description", sa.Text(), nullable=True),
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
        sa.ForeignKeyConstraint(["parent_id"], ["system_menus.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_system_menus_code"), "system_menus", ["code"], unique=False)
    op.create_index(op.f("ix_system_menus_parent_id"), "system_menus", ["parent_id"], unique=False)

    op.create_table(
        "system_user_roles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("role_id", sa.Uuid(), nullable=False),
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
        sa.ForeignKeyConstraint(["role_id"], ["system_roles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["system_users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("user_id", "role_id"),
    )
    op.create_index("ix_system_user_roles_role_id", "system_user_roles", ["role_id"], unique=False)

    op.create_table(
        "system_role_menus",
        sa.Column("role_id", sa.Uuid(), nullable=False),
        sa.Column("menu_id", sa.Uuid(), nullable=False),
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
        sa.ForeignKeyConstraint(["menu_id"], ["system_menus.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["system_roles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("role_id", "menu_id"),
    )
    op.create_index("ix_system_role_menus_menu_id", "system_role_menus", ["menu_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_system_role_menus_menu_id", table_name="system_role_menus")
    op.drop_table("system_role_menus")
    op.drop_index("ix_system_user_roles_role_id", table_name="system_user_roles")
    op.drop_table("system_user_roles")
    op.drop_index(op.f("ix_system_menus_parent_id"), table_name="system_menus")
    op.drop_index(op.f("ix_system_menus_code"), table_name="system_menus")
    op.drop_table("system_menus")
    op.drop_index(op.f("ix_system_roles_code"), table_name="system_roles")
    op.drop_table("system_roles")
