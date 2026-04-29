from __future__ import annotations

from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemRoleSummaryRead(SchemaBase):
    id: UUID
    code: str
    name: str


class SystemMenuNodeRead(SchemaBase):
    id: UUID
    parent_id: UUID | None
    code: str
    title: str
    description: str | None
    path: str | None
    route_name: str | None
    component: str | None
    redirect: str | None
    icon: str | None
    permission_code: str | None
    menu_type: str
    sort: int
    children: list["SystemMenuNodeRead"] = Field(default_factory=list)


class CurrentUserAccessRead(SchemaBase):
    roles: list[SystemRoleSummaryRead]
    permissions: list[str]
    menus: list[SystemMenuNodeRead]
