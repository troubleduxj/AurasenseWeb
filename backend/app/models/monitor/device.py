from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.monitor.enums import DeviceStatus, sa_enum_values

if TYPE_CHECKING:
    from app.models.monitor.alarm_record import AlarmRecord
    from app.models.monitor.alarm_rule import AlarmRule
    from app.models.monitor.datasource import Datasource
    from app.models.monitor.device_type import DeviceType


class Device(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_device"

    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    serial_number: Mapped[str | None] = mapped_column(String(128))
    model: Mapped[str | None] = mapped_column(String(128))
    location: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    device_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("monitor_device_type.id"),
        nullable=False,
    )
    datasource_id: Mapped[UUID | None] = mapped_column(ForeignKey("monitor_datasource.id"))
    status: Mapped[DeviceStatus] = mapped_column(
        SQLEnum(DeviceStatus, name="monitor_device_status", values_callable=sa_enum_values),
        default=DeviceStatus.OFFLINE,
        nullable=False,
    )
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    install_date: Mapped[date | None] = mapped_column(Date)
    last_online_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    metadata_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    device_type: Mapped["DeviceType"] = relationship(back_populates="devices")
    datasource: Mapped["Datasource | None"] = relationship(back_populates="devices")
    alarm_rules: Mapped[list["AlarmRule"]] = relationship(back_populates="device")
    alarm_records: Mapped[list["AlarmRecord"]] = relationship(back_populates="device")
