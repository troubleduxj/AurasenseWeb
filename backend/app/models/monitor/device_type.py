from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.monitor.alarm_rule import AlarmRule
    from app.models.monitor.device import Device
    from app.models.monitor.device_field import DeviceField


class DeviceType(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_device_type"

    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    metadata_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    fields: Mapped[list["DeviceField"]] = relationship(
        back_populates="device_type",
        cascade="all, delete-orphan",
    )
    devices: Mapped[list["Device"]] = relationship(back_populates="device_type")
    alarm_rules: Mapped[list["AlarmRule"]] = relationship(back_populates="device_type")
