from __future__ import annotations

from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class SystemDictType(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "system_dict_types"

    code: Mapped[str] = mapped_column(String(128), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    category: Mapped[str] = mapped_column(String(64), index=True, nullable=False, default="general")
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    items: Mapped[list["SystemDictData"]] = relationship(
        back_populates="dict_type",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="SystemDictData.sort.asc(), SystemDictData.value.asc()",
    )


class SystemDictData(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "system_dict_data"
    __table_args__ = (UniqueConstraint("dict_type_id", "value", name="uq_system_dict_data_type_value"),)

    dict_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("system_dict_types.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    label: Mapped[str] = mapped_column(String(128), nullable=False)
    value: Mapped[str] = mapped_column(String(128), nullable=False)
    color: Mapped[str | None] = mapped_column(String(32), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    is_default: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default="false")

    dict_type: Mapped[SystemDictType] = relationship(back_populates="items")
