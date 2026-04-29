from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemRoleOptionRead(SchemaBase):
    id: UUID
    code: str
    name: str


class SystemUserBase(SchemaBase):
    username: str
    display_name: str
    email: str | None = None
    is_active: bool = True
    is_superuser: bool = False


class SystemUserCreate(SystemUserBase):
    password: str = Field(min_length=8, max_length=128)
    role_ids: list[UUID] = Field(default_factory=list)


class SystemUserUpdate(SchemaBase):
    display_name: str | None = None
    email: str | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    is_active: bool | None = None
    is_superuser: bool | None = None
    role_ids: list[UUID] | None = None


class SystemUserRead(SystemUserBase):
    id: UUID
    role_ids: list[UUID] = Field(default_factory=list)
    roles: list[SystemRoleOptionRead] = Field(default_factory=list)


class SystemRoleBase(SchemaBase):
    code: str
    name: str
    description: str | None = None
    enabled: bool = True
    is_system: bool = False


class SystemRoleCreate(SystemRoleBase):
    menu_ids: list[UUID] = Field(default_factory=list)


class SystemRoleUpdate(SchemaBase):
    name: str | None = None
    description: str | None = None
    enabled: bool | None = None
    is_system: bool | None = None
    menu_ids: list[UUID] | None = None


class SystemRoleRead(SystemRoleBase):
    id: UUID
    menu_ids: list[UUID] = Field(default_factory=list)


class SystemMenuBase(SchemaBase):
    parent_id: UUID | None = None
    code: str
    title: str
    description: str | None = None
    path: str | None = None
    route_name: str | None = None
    component: str | None = None
    redirect: str | None = None
    icon: str | None = None
    permission_code: str | None = None
    menu_type: str = "page"
    sort: int = 0
    is_visible: bool = True
    is_enabled: bool = True


class SystemMenuCreate(SystemMenuBase):
    pass


class SystemMenuUpdate(SchemaBase):
    parent_id: UUID | None = None
    title: str | None = None
    description: str | None = None
    path: str | None = None
    route_name: str | None = None
    component: str | None = None
    redirect: str | None = None
    icon: str | None = None
    permission_code: str | None = None
    menu_type: str | None = None
    sort: int | None = None
    is_visible: bool | None = None
    is_enabled: bool | None = None


class SystemMenuRead(SystemMenuBase):
    id: UUID
    parent_title: str | None = None


class SystemUserRoleAssignment(SchemaBase):
    role_ids: list[UUID] = Field(default_factory=list)


class SystemRoleMenuAssignment(SchemaBase):
    menu_ids: list[UUID] = Field(default_factory=list)
