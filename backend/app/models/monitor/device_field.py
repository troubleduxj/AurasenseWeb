from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.monitor.enums import CollectMode, FieldDataType, sa_enum_values

if TYPE_CHECKING:
    from app.models.monitor.alarm_record import AlarmRecord
    from app.models.monitor.alarm_rule import AlarmRule
    from app.models.monitor.device_type import DeviceType


class DeviceField(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_device_field"
    __table_args__ = (
        UniqueConstraint("device_type_id", "code", name="uq_monitor_device_field_type_code"),
    )

    device_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("monitor_device_type.id"),
        nullable=False,
    )
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    data_type: Mapped[FieldDataType] = mapped_column(
        SQLEnum(FieldDataType, name="monitor_field_data_type", values_callable=sa_enum_values),
        nullable=False,
    )
    unit: Mapped[str | None] = mapped_column(String(32))
    source_path: Mapped[str | None] = mapped_column(String(255))
    collect_mode: Mapped[CollectMode] = mapped_column(
        SQLEnum(CollectMode, name="monitor_collect_mode", values_callable=sa_enum_values),
        nullable=False,
        default=CollectMode.POLLING,
    )
    required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    alarm_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    field_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    device_type: Mapped["DeviceType"] = relationship(back_populates="fields")
    alarm_rules: Mapped[list["AlarmRule"]] = relationship(back_populates="field")
    alarm_records: Mapped[list["AlarmRecord"]] = relationship(back_populates="field")
