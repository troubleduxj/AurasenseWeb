"""add platform workflow models

Revision ID: 20260428_000010
Revises: 20260427_000009
Create Date: 2026-04-28 08:15:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260428_000010"
down_revision = "20260427_000009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "platform_workflow_definitions",
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("entity_type", sa.String(length=64), nullable=False, unique=True),
        sa.Column("default_state", sa.String(length=32), nullable=False),
        sa.Column("states", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("transitions", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")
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
        op.f("ix_platform_workflow_definitions_entity_type"),
        "platform_workflow_definitions",
        ["entity_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_workflow_definitions_enabled"),
        "platform_workflow_definitions",
        ["enabled"],
        unique=False,
    )

    op.create_table(
        "platform_workflow_instances",
        sa.Column("definition_id", sa.Uuid(), nullable=False),
        sa.Column("entity_type", sa.String(length=64), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("current_state", sa.String(length=32), nullable=False),
        sa.Column("context", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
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
        op.f("ix_platform_workflow_instances_entity_type"),
        "platform_workflow_instances",
        ["entity_type"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_workflow_instances_entity_id"),
        "platform_workflow_instances",
        ["entity_id"],
        unique=False,
    )
    op.create_index(
        op.f("ix_platform_workflow_instances_definition_id"),
        "platform_workflow_instances",
        ["definition_id"],
        unique=False,
    )

    op.create_table(
        "platform_workflow_histories",
        sa.Column("instance_id", sa.Uuid(), nullable=False),
        sa.Column("from_state", sa.String(length=32), nullable=False),
        sa.Column("to_state", sa.String(length=32), nullable=False),
        sa.Column("trigger", sa.String(length=64), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), nullable=True),
        sa.Column("actor_username", sa.String(length=128), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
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
        op.f("ix_platform_workflow_histories_instance_id"),
        "platform_workflow_histories",
        ["instance_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        op.f("ix_platform_workflow_histories_instance_id"),
        table_name="platform_workflow_histories",
    )
    op.drop_table("platform_workflow_histories")
    op.drop_index(
        op.f("ix_platform_workflow_instances_definition_id"),
        table_name="platform_workflow_instances",
    )
    op.drop_index(
        op.f("ix_platform_workflow_instances_entity_id"),
        table_name="platform_workflow_instances",
    )
    op.drop_index(
        op.f("ix_platform_workflow_instances_entity_type"),
        table_name="platform_workflow_instances",
    )
    op.drop_table("platform_workflow_instances")
    op.drop_index(
        op.f("ix_platform_workflow_definitions_enabled"),
        table_name="platform_workflow_definitions",
    )
    op.drop_index(
        op.f("ix_platform_workflow_definitions_entity_type"),
        table_name="platform_workflow_definitions",
    )
    op.drop_table("platform_workflow_definitions")
