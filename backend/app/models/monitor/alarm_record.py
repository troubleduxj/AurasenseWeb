from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.monitor.enums import AlarmLevel, AlarmStatus, sa_enum_values

if TYPE_CHECKING:
    from app.models.monitor.alarm_rule import AlarmRule
    from app.models.monitor.device import Device
    from app.models.monitor.device_field import DeviceField


class AlarmRecord(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_alarm_record"

    rule_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_alarm_rule.id"))
    device_id: Mapped[UUID] = mapped_column(ForeignKey("monitor_device.id"), nullable=False)
    field_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_device_field.id"))
    level: Mapped[AlarmLevel] = mapped_column(
        SQLEnum(AlarmLevel, name="monitor_alarm_record_level", values_callable=sa_enum_values),
        nullable=False,
    )
    status: Mapped[AlarmStatus] = mapped_column(
        SQLEnum(AlarmStatus, name="monitor_alarm_status", values_callable=sa_enum_values),
        default=AlarmStatus.ACTIVE,
        nullable=False,
    )
    current_value: Mapped[str | None] = mapped_column(String(128))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    threshold_snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    first_triggered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_triggered_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    detail: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    rule: Mapped["AlarmRule | None"] = relationship(back_populates="records")
    device: Mapped["Device"] = relationship(back_populates="alarm_records")
    field: Mapped["DeviceField | None"] = relationship(back_populates="alarm_records")
