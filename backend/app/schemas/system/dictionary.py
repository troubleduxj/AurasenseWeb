from __future__ import annotations

from datetime import datetime
from uuid import UUID

from app.schemas.base import SchemaBase


class SystemDictTypeBase(SchemaBase):
    code: str
    name: str
    category: str = "general"
    description: str | None = None
    sort: int = 0
    enabled: bool = True
    is_system: bool = False


class SystemDictTypeCreate(SystemDictTypeBase):
    pass


class SystemDictTypeUpdate(SchemaBase):
    name: str | None = None
    category: str | None = None
    description: str | None = None
    sort: int | None = None
    enabled: bool | None = None
    is_system: bool | None = None


class SystemDictTypeRead(SystemDictTypeBase):
    id: UUID
    item_count: int = 0
    created_at: datetime
    updated_at: datetime


class SystemDictDataBase(SchemaBase):
    dict_type_id: UUID
    label: str
    value: str
    color: str | None = None
    description: str | None = None
    sort: int = 0
    enabled: bool = True
    is_default: bool = False


class SystemDictDataCreate(SystemDictDataBase):
    pass


class SystemDictDataUpdate(SchemaBase):
    label: str | None = None
    value: str | None = None
    color: str | None = None
    description: str | None = None
    sort: int | None = None
    enabled: bool | None = None
    is_default: bool | None = None


class SystemDictDataRead(SystemDictDataBase):
    id: UUID
    dict_type_code: str
    dict_type_name: str
    created_at: datetime
    updated_at: datetime
