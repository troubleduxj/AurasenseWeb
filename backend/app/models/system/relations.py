from uuid import UUID

from sqlalchemy import ForeignKey, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class SystemUserRole(TimestampMixin, Base):
    __tablename__ = "system_user_roles"

    user_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("system_users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    role_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("system_roles.id", ondelete="CASCADE"),
        primary_key=True,
    )


class SystemRoleMenu(TimestampMixin, Base):
    __tablename__ = "system_role_menus"

    role_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("system_roles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    menu_id: Mapped[UUID] = mapped_column(
        Uuid,
        ForeignKey("system_menus.id", ondelete="CASCADE"),
        primary_key=True,
    )
