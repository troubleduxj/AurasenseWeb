from __future__ import annotations

from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.monitor.enums import DatasourceType, sa_enum_values

if TYPE_CHECKING:
    from app.models.monitor.device import Device


class Datasource(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "monitor_datasource"

    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    type: Mapped[DatasourceType] = mapped_column(
        SQLEnum(DatasourceType, name="monitor_datasource_type", values_callable=sa_enum_values),
        nullable=False,
    )
    description: Mapped[str | None] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    connection_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    polling_config: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    devices: Mapped[list["Device"]] = relationship(back_populates="datasource")
