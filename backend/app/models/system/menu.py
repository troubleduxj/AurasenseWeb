from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class SystemMenu(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "system_menus"

    parent_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        ForeignKey("system_menus.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    route_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    component: Mapped[str | None] = mapped_column(String(255), nullable=True)
    redirect: Mapped[str | None] = mapped_column(String(255), nullable=True)
    icon: Mapped[str | None] = mapped_column(String(64), nullable=True)
    permission_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    menu_type: Mapped[str] = mapped_column(String(32), nullable=False, default="page")
    sort: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    is_visible: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    is_enabled: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default="true",
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
