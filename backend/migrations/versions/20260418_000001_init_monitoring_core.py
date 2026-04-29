"""init monitoring core

Revision ID: 20260418_000001
Revises:
Create Date: 2026-04-18 21:30:00
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20260418_000001"
down_revision = None
branch_labels = None
depends_on = None


datasource_type = postgresql.ENUM(
    "modbus_tcp",
    "opc_ua",
    "mqtt",
    "http_pull",
    "tdengine",
    name="monitor_datasource_type",
    create_type=False,
)
device_status = postgresql.ENUM(
    "offline",
    "online",
    "warning",
    "alarm",
    "maintenance",
    name="monitor_device_status",
    create_type=False,
)
field_data_type = postgresql.ENUM(
    "integer",
    "float",
    "boolean",
    "string",
    "enum",
    name="monitor_field_data_type",
    create_type=False,
)
collect_mode = postgresql.ENUM(
    "polling",
    "subscription",
    "calculated",
    name="monitor_collect_mode",
    create_type=False,
)
alarm_level = postgresql.ENUM("info", "warning", "critical", name="monitor_alarm_level", create_type=False)
alarm_record_level = postgresql.ENUM(
    "info",
    "warning",
    "critical",
    name="monitor_alarm_record_level",
    create_type=False,
)
alarm_comparator = postgresql.ENUM(
    "gt",
    "gte",
    "lt",
    "lte",
    "eq",
    "ne",
    "range",
    "change_rate",
    name="monitor_alarm_comparator",
    create_type=False,
)
alarm_status = postgresql.ENUM(
    "active",
    "acknowledged",
    "resolved",
    "suppressed",
    name="monitor_alarm_status",
    create_type=False,
)


def upgrade() -> None:
    bind = op.get_bind()

    datasource_type.create(bind, checkfirst=True)
    device_status.create(bind, checkfirst=True)
    field_data_type.create(bind, checkfirst=True)
    collect_mode.create(bind, checkfirst=True)
    alarm_level.create(bind, checkfirst=True)
    alarm_record_level.create(bind, checkfirst=True)
    alarm_comparator.create(bind, checkfirst=True)
    alarm_status.create(bind, checkfirst=True)

    op.create_table(
        "monitor_datasource",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("type", datasource_type, nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("connection_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("polling_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
    op.create_index(
        op.f("ix_monitor_datasource_code"),
        "monitor_datasource",
        ["code"],
        unique=False,
    )

    op.create_table(
        "monitor_device_type",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("metadata_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
    op.create_index(
        op.f("ix_monitor_device_type_code"),
        "monitor_device_type",
        ["code"],
        unique=False,
    )

    op.create_table(
        "monitor_device",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("serial_number", sa.String(length=128), nullable=True),
        sa.Column("model", sa.String(length=128), nullable=True),
        sa.Column("location", sa.String(length=255), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("device_type_id", sa.Uuid(), nullable=False),
        sa.Column("datasource_id", sa.Uuid(), nullable=True),
        sa.Column("status", device_status, nullable=False, server_default="offline"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("install_date", sa.Date(), nullable=True),
        sa.Column("last_online_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metadata_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
        sa.ForeignKeyConstraint(["datasource_id"], ["monitor_datasource.id"]),
        sa.ForeignKeyConstraint(["device_type_id"], ["monitor_device_type.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(op.f("ix_monitor_device_code"), "monitor_device", ["code"], unique=False)

    op.create_table(
        "monitor_device_field",
        sa.Column("device_type_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("data_type", field_data_type, nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=True),
        sa.Column("source_path", sa.String(length=255), nullable=True),
        sa.Column("collect_mode", collect_mode, nullable=False, server_default="polling"),
        sa.Column("required", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("alarm_enabled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("sort", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("field_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
        sa.ForeignKeyConstraint(["device_type_id"], ["monitor_device_type.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("device_type_id", "code", name="uq_monitor_device_field_type_code"),
    )

    op.create_table(
        "monitor_alarm_rule",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("device_type_id", sa.Uuid(), nullable=True),
        sa.Column("device_id", sa.Uuid(), nullable=True),
        sa.Column("field_id", sa.Uuid(), nullable=True),
        sa.Column("level", alarm_level, nullable=False, server_default="warning"),
        sa.Column("comparator", alarm_comparator, nullable=False),
        sa.Column("threshold_value", sa.Float(), nullable=True),
        sa.Column("recovery_value", sa.Float(), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("message_template", sa.Text(), nullable=True),
        sa.Column("rule_config", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
        sa.ForeignKeyConstraint(["device_id"], ["monitor_device.id"]),
        sa.ForeignKeyConstraint(["device_type_id"], ["monitor_device_type.id"]),
        sa.ForeignKeyConstraint(["field_id"], ["monitor_device_field.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index(
        op.f("ix_monitor_alarm_rule_code"),
        "monitor_alarm_rule",
        ["code"],
        unique=False,
    )

    op.create_table(
        "monitor_alarm_record",
        sa.Column("rule_id", sa.Uuid(), nullable=True),
        sa.Column("device_id", sa.Uuid(), nullable=False),
        sa.Column("field_id", sa.Uuid(), nullable=True),
        sa.Column("level", alarm_record_level, nullable=False),
        sa.Column("status", alarm_status, nullable=False, server_default="active"),
        sa.Column("current_value", sa.String(length=128), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("threshold_snapshot", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("first_triggered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_triggered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("detail", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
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
        sa.ForeignKeyConstraint(["device_id"], ["monitor_device.id"]),
        sa.ForeignKeyConstraint(["field_id"], ["monitor_device_field.id"]),
        sa.ForeignKeyConstraint(["rule_id"], ["monitor_alarm_rule.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("monitor_alarm_record")
    op.drop_index(op.f("ix_monitor_alarm_rule_code"), table_name="monitor_alarm_rule")
    op.drop_table("monitor_alarm_rule")
    op.drop_table("monitor_device_field")
    op.drop_index(op.f("ix_monitor_device_code"), table_name="monitor_device")
    op.drop_table("monitor_device")
    op.drop_index(op.f("ix_monitor_device_type_code"), table_name="monitor_device_type")
    op.drop_table("monitor_device_type")
    op.drop_index(op.f("ix_monitor_datasource_code"), table_name="monitor_datasource")
    op.drop_table("monitor_datasource")

    bind = op.get_bind()
    alarm_status.drop(bind, checkfirst=True)
    alarm_comparator.drop(bind, checkfirst=True)
    alarm_record_level.drop(bind, checkfirst=True)
    alarm_level.drop(bind, checkfirst=True)
    collect_mode.drop(bind, checkfirst=True)
    field_data_type.drop(bind, checkfirst=True)
    device_status.drop(bind, checkfirst=True)
    datasource_type.drop(bind, checkfirst=True)
