"""add system sessions

Revision ID: 20260421_000007
Revises: 20260420_000006
Create Date: 2026-04-21 10:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260421_000007"
down_revision = "20260420_000006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "system_sessions",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("session_key", sa.String(length=128), nullable=False),
        sa.Column("token_jti", sa.String(length=128), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("logged_out_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_by_user_id", sa.Uuid(), nullable=True),
        sa.Column("revoke_reason", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["revoked_by_user_id"], ["system_users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["user_id"], ["system_users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("session_key"),
        sa.UniqueConstraint("token_jti"),
    )
    op.create_index(op.f("ix_system_sessions_expires_at"), "system_sessions", ["expires_at"], unique=False)
    op.create_index(op.f("ix_system_sessions_session_key"), "system_sessions", ["session_key"], unique=False)
    op.create_index(op.f("ix_system_sessions_status"), "system_sessions", ["status"], unique=False)
    op.create_index(op.f("ix_system_sessions_token_jti"), "system_sessions", ["token_jti"], unique=False)
    op.create_index(op.f("ix_system_sessions_user_id"), "system_sessions", ["user_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_system_sessions_user_id"), table_name="system_sessions")
    op.drop_index(op.f("ix_system_sessions_token_jti"), table_name="system_sessions")
    op.drop_index(op.f("ix_system_sessions_status"), table_name="system_sessions")
    op.drop_index(op.f("ix_system_sessions_session_key"), table_name="system_sessions")
    op.drop_index(op.f("ix_system_sessions_expires_at"), table_name="system_sessions")
    op.drop_table("system_sessions")
