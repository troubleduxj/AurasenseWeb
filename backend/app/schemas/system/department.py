from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemDepartmentBase(SchemaBase):
    parent_id: UUID | None = None
    code: str
    name: str
    leader: str | None = None
    contact_phone: str | None = None
    description: str | None = None
    sort: int = 0
    enabled: bool = True


class SystemDepartmentCreate(SystemDepartmentBase):
    pass


class SystemDepartmentUpdate(SchemaBase):
    parent_id: UUID | None = None
    name: str | None = None
    leader: str | None = None
    contact_phone: str | None = None
    description: str | None = None
    sort: int | None = None
    enabled: bool | None = None


class SystemDepartmentRead(SystemDepartmentBase):
    id: UUID
    parent_name: str | None = None
    created_at: datetime
    updated_at: datetime


class SystemDepartmentTreeRead(SchemaBase):
    id: UUID
    parent_id: UUID | None = None
    code: str
    name: str
    leader: str | None = None
    contact_phone: str | None = None
    description: str | None = None
    sort: int
    enabled: bool
    children: list["SystemDepartmentTreeRead"] = Field(default_factory=list)


SystemDepartmentTreeRead.model_rebuild()
