from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.monitor.enums import AlarmComparator, AlarmLevel, sa_enum_values

if TYPE_CHECKING:
    from app.models.monitor.alarm_record import AlarmRecord
    from app.models.monitor.device import Device
    from app.models.monitor.device_field import DeviceField
    from app.models.monitor.device_type import DeviceType


class AlarmRule(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_alarm_rule"

    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    device_type_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_device_type.id"))
    device_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_device.id"))
    field_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_device_field.id"))
    level: Mapped[AlarmLevel] = mapped_column(
        SQLEnum(AlarmLevel, name="monitor_alarm_level", values_callable=sa_enum_values),
        default=AlarmLevel.WARNING,
        nullable=False,
    )
    comparator: Mapped[AlarmComparator] = mapped_column(
        SQLEnum(
            AlarmComparator,
            name="monitor_alarm_comparator",
            values_callable=sa_enum_values,
        ),
        nullable=False,
    )
    threshold_value: Mapped[float | None] = mapped_column(Float)
    recovery_value: Mapped[float | None] = mapped_column(Float)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    message_template: Mapped[str | None] = mapped_column(Text)
    rule_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    device_type: Mapped["DeviceType | None"] = relationship(back_populates="alarm_rules")
    device: Mapped["Device | None"] = relationship(back_populates="alarm_rules")
    field: Mapped["DeviceField | None"] = relationship(back_populates="alarm_rules")
    records: Mapped[list["AlarmRecord"]] = relationship(back_populates="rule")
