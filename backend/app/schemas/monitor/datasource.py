from typing import Any
from uuid import UUID

from pydantic import Field

from app.models.monitor.enums import DatasourceType
from app.schemas.base import SchemaBase


class DatasourceBase(SchemaBase):
    code: str
    name: str
    type: DatasourceType
    description: str | None = None
    enabled: bool = True
    connection_config: dict[str, Any] = Field(default_factory=dict)
    polling_config: dict[str, Any] = Field(default_factory=dict)


class DatasourceCreate(DatasourceBase):
    pass


class DatasourceUpdate(SchemaBase):
    name: str | None = None
    description: str | None = None
    enabled: bool | None = None
    connection_config: dict[str, Any] | None = None
    polling_config: dict[str, Any] | None = None


class DatasourceRead(DatasourceBase):
    id: UUID
