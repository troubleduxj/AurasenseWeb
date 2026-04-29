"""Automatic CRUD endpoint generation for registered admin models.

Generates standard REST endpoints from SQLAlchemy models:
    GET    /          -> list (with pagination, filter, sort)
    GET    /{id}      -> detail
    POST   /          -> create
    PUT    /{id}      -> update
    DELETE /{id}      -> delete

Usage:
    from app.platform.admin import AdminRegistry
    from app.platform.admin.auto_crud import generate_crud_router

    registry = AdminRegistry()
    for config in registry.all():
        router = generate_crud_router(config)
        app.include_router(router, prefix="/api/v1")
"""

from __future__ import annotations

from typing import Any, Generic, Optional, TypeVar
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, create_model
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase, InstrumentedAttribute

from app.core.db import get_db_session
from app.core.security import require_permission
from app.platform.admin.registry import AdminConfig

ModelT = TypeVar("ModelT", bound=DeclarativeBase)


# ---------------------------------------------------------------------------
# Schema generation helpers
# ---------------------------------------------------------------------------


def _sqla_type_to_python(attr: InstrumentedAttribute[Any]) -> type:
    """Map common SQLAlchemy column types to Python types."""
    from sqlalchemy import Boolean, DateTime, Float, Integer, String, Uuid

    column_type = attr.type
    if isinstance(column_type, Uuid):
        return UUID
    if isinstance(column_type, String):
        return str
    if isinstance(column_type, Integer):
        return int
    if isinstance(column_type, Float):
        return float
    if isinstance(column_type, Boolean):
        return bool
    if isinstance(column_type, DateTime):
        return str  # Simplified; could use datetime
    return str


def generate_schemas(
    config: AdminConfig[ModelT],
) -> tuple[type[BaseModel], type[BaseModel], type[BaseModel]]:
    """Generate Pydantic Create/Update/Read schemas from a SQLAlchemy model.

    Returns:
        (CreateSchema, UpdateSchema, ReadSchema)
    """
    model = config.model
    fields = config.list_fields or [c.name for c in model.__table__.columns]

    # Inspect model columns
    create_fields: dict[str, Any] = {}
    update_fields: dict[str, Any] = {}
    read_fields: dict[str, Any] = {}

    for col_name in fields:
        attr = getattr(model, col_name, None)
        if attr is None or not hasattr(attr, "type"):
            continue

        py_type = _sqla_type_to_python(attr)
        nullable = attr.nullable if hasattr(attr, "nullable") else True
        default = (
            attr.default.arg if hasattr(attr, "default") and attr.default else None
        )
        is_pk = attr.primary_key if hasattr(attr, "primary_key") else False

        # Read schema: all fields
        read_fields[col_name] = (py_type, ...)

        if is_pk:
            # Primary key excluded from create, optional in update
            continue

        # Create schema: required unless nullable/default
        if nullable or default is not None:
            create_fields[col_name] = (Optional[py_type], default)
        else:
            create_fields[col_name] = (py_type, ...)

        # Update schema: all optional
        update_fields[col_name] = (Optional[py_type], None)

    model_name = model.__name__
    CreateSchema = create_model(f"{model_name}AutoCreate", **create_fields)
    UpdateSchema = create_model(f"{model_name}AutoUpdate", **update_fields)
    ReadSchema = create_model(f"{model_name}AutoRead", **read_fields)

    return CreateSchema, UpdateSchema, ReadSchema


# ---------------------------------------------------------------------------
# Generic CRUD service
# ---------------------------------------------------------------------------


class GenericCrudService(Generic[ModelT]):
    """Generic async CRUD operations for any SQLAlchemy model."""

    def __init__(self, config: AdminConfig[ModelT]) -> None:
        self.config = config
        self.model = config.model

    async def list_all(self, session: AsyncSession) -> list[ModelT]:
        """List all records."""
        result = await session.execute(select(self.model))
        return list(result.scalars().all())

    async def get(self, session: AsyncSession, obj_id: UUID) -> ModelT | None:
        """Get a single record by ID."""
        result = await session.execute(
            select(self.model).where(self.model.id == obj_id)  # type: ignore[arg-type]
        )
        return result.scalar_one_or_none()

    async def create(self, session: AsyncSession, data: dict[str, Any]) -> ModelT:
        """Create a new record."""
        instance = self.model(**data)
        session.add(instance)
        await session.flush()
        await session.refresh(instance)
        return instance

    async def update(
        self, session: AsyncSession, obj_id: UUID, data: dict[str, Any]
    ) -> ModelT | None:
        """Update an existing record."""
        instance = await self.get(session, obj_id)
        if instance is None:
            return None
        for key, value in data.items():
            if value is not None:
                setattr(instance, key, value)
        await session.flush()
        await session.refresh(instance)
        return instance

    async def delete(self, session: AsyncSession, obj_id: UUID) -> bool:
        """Delete a record."""
        instance = await self.get(session, obj_id)
        if instance is None:
            return False
        await session.delete(instance)
        await session.flush()
        return True


# ---------------------------------------------------------------------------
# Router generation
# ---------------------------------------------------------------------------


def generate_crud_router(config: AdminConfig[ModelT]) -> APIRouter:
    """Generate a FastAPI router with standard CRUD endpoints.

    Args:
        config: AdminConfig with model and field settings

    Returns:
        Configured APIRouter ready to be included in the app
    """
    model_name = config.model.__name__
    path_prefix = _to_kebab_case(model_name).replace("_", "-")
    router = APIRouter(prefix=f"/{path_prefix}", tags=[path_prefix])

    CreateSchema, UpdateSchema, ReadSchema = generate_schemas(config)
    service = GenericCrudService(config)
    permission_codes = config.get_permission_codes()

    @router.get("", response_model=list[ReadSchema])
    async def list_endpoint(
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["view"])),
    ) -> list[Any]:
        return await service.list_all(session)

    @router.get("/{obj_id}", response_model=ReadSchema)
    async def detail_endpoint(
        obj_id: UUID,
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["view"])),
    ) -> Any:
        instance = await service.get(session, obj_id)
        if instance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
            )
        return instance

    @router.post("", response_model=ReadSchema, status_code=status.HTTP_201_CREATED)
    async def create_endpoint(
        payload: CreateSchema,  # type: ignore[valid-type]
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["create"])),
    ) -> Any:
        data = payload.model_dump(exclude_unset=True)  # type: ignore[attr-defined]
        return await service.create(session, data)

    @router.put("/{obj_id}", response_model=ReadSchema)
    async def update_endpoint(
        obj_id: UUID,
        payload: UpdateSchema,  # type: ignore[valid-type]
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["update"])),
    ) -> Any:
        data = payload.model_dump(
            exclude_unset=True, exclude_none=True
        )  # type: ignore[attr-defined]
        instance = await service.update(session, obj_id, data)
        if instance is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
            )
        return instance

    @router.delete("/{obj_id}", status_code=status.HTTP_204_NO_CONTENT)
    async def delete_endpoint(
        obj_id: UUID,
        session: AsyncSession = Depends(get_db_session),
        _current_user: Any = Depends(require_permission(permission_codes["delete"])),
    ) -> None:
        deleted = await service.delete(session, obj_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Not found"
            )

    return router


def _to_kebab_case(name: str) -> str:
    """Convert CamelCase to kebab-case."""
    result = []
    for i, char in enumerate(name):
        if char.isupper() and i > 0:
            result.append("-")
        result.append(char.lower())
    return "".join(result)
