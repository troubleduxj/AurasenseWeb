"""sync platform_notifications with model

Revision ID: 20260428_000011
Revises: 20260428_000010
Create Date: 2026-04-28 12:00:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "20260428_000011"
down_revision = "20260428_000010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Drop obsolete indexes
    op.drop_index("ix_platform_notifications_status", table_name="platform_notifications")
    op.drop_index("ix_platform_notifications_recipient_user_id", table_name="platform_notifications")

    # 2. Drop obsolete columns
    op.drop_column("platform_notifications", "status")
    op.drop_column("platform_notifications", "sent_at")
    op.drop_column("platform_notifications", "error_message")
    op.drop_column("platform_notifications", "variables")

    # 3. Add missing columns (nullable first for backfill)
    op.add_column("platform_notifications",
        sa.Column("recipient_identifier", sa.String(length=255), nullable=True))
    op.add_column("platform_notifications",
        sa.Column("is_read", sa.Boolean(), nullable=True, server_default=sa.text("false")))
    op.add_column("platform_notifications",
        sa.Column("clicked_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("platform_notifications",
        sa.Column("action_url", sa.Text(), nullable=True))
    op.add_column("platform_notifications",
        sa.Column("meta", sa.JSON(), nullable=True))

    # 4. Backfill recipient_identifier from recipient_user_id
    op.execute(
        "UPDATE platform_notifications "
        "SET recipient_identifier = recipient_user_id::text "
        "WHERE recipient_identifier IS NULL AND recipient_user_id IS NOT NULL"
    )
    op.execute(
        "UPDATE platform_notifications "
        "SET recipient_identifier = 'unknown' "
        "WHERE recipient_identifier IS NULL"
    )

    # 5. Set recipient_identifier to NOT NULL and add index
    op.alter_column("platform_notifications", "recipient_identifier", nullable=False)
    op.execute(
        "ALTER TABLE platform_notifications ALTER COLUMN is_read SET NOT NULL"
    )

    # 6. Alter nullable columns to match model
    op.alter_column("platform_notifications", "template_code", nullable=True)
    op.alter_column("platform_notifications", "title", nullable=True)

    # 7. Fix FK ondelete action: drop CASCADE, recreate with SET NULL
    op.drop_constraint(
        "platform_notifications_recipient_user_id_fkey",
        "platform_notifications",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "platform_notifications_recipient_user_id_fkey",
        "platform_notifications",
        "system_users",
        ["recipient_user_id"],
        ["id"],
        ondelete="SET NULL",
    )

    # 8. Create new indexes
    op.create_index(
        "ix_platform_notifications_recipient_identifier",
        "platform_notifications",
        ["recipient_identifier"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notifications_unread",
        "platform_notifications",
        ["recipient_identifier", "is_read"],
        unique=False,
    )


def downgrade() -> None:
    # Reverse new indexes
    op.drop_index("ix_platform_notifications_unread", table_name="platform_notifications")
    op.drop_index("ix_platform_notifications_recipient_identifier", table_name="platform_notifications")

    # Reverse FK change
    op.drop_constraint(
        "platform_notifications_recipient_user_id_fkey",
        "platform_notifications",
        type_="foreignkey",
    )
    op.create_foreign_key(
        "platform_notifications_recipient_user_id_fkey",
        "platform_notifications",
        "system_users",
        ["recipient_user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    # Reverse nullable changes
    op.alter_column("platform_notifications", "title", nullable=False)
    op.alter_column("platform_notifications", "template_code", nullable=False)

    # Reverse recipient_identifier
    op.alter_column("platform_notifications", "recipient_identifier", nullable=True)

    # Reverse added columns
    op.drop_column("platform_notifications", "meta")
    op.drop_column("platform_notifications", "action_url")
    op.drop_column("platform_notifications", "clicked_at")
    op.drop_column("platform_notifications", "is_read")
    op.drop_column("platform_notifications", "recipient_identifier")

    # Re-add removed columns
    op.add_column("platform_notifications",
        sa.Column("variables", sa.JSON(), nullable=False))
    op.add_column("platform_notifications",
        sa.Column("error_message", sa.Text(), nullable=True))
    op.add_column("platform_notifications",
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("platform_notifications",
        sa.Column("status", sa.String(length=16), nullable=False, server_default="pending"))

    # Re-add old indexes
    op.create_index(
        "ix_platform_notifications_recipient_user_id",
        "platform_notifications",
        ["recipient_user_id"],
        unique=False,
    )
    op.create_index(
        "ix_platform_notifications_status",
        "platform_notifications",
        ["status"],
        unique=False,
    )
