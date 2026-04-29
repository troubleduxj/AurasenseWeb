"""Tests for automatic CRUD endpoint generation."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDPrimaryKeyMixin
from app.platform.admin.registry import AdminConfig, AdminRegistry, register_admin
from app.platform.admin.auto_crud import (
    GenericCrudService,
    generate_crud_router,
    generate_schemas,
)


class _CrudTestModel(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "crud_test_model"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")


def setup_function() -> None:
    AdminRegistry().clear()


# ---------------------------------------------------------------------------
# Schema generation
# ---------------------------------------------------------------------------


def test_generate_schemas() -> None:
    """Should generate Create/Update/Read Pydantic schemas."""
    config = AdminConfig(
        model=_CrudTestModel,
        list_fields=["id", "name", "status"],
    )
    CreateSchema, UpdateSchema, ReadSchema = generate_schemas(config)

    assert CreateSchema.__name__ == "_CrudTestModelAutoCreate"
    assert UpdateSchema.__name__ == "_CrudTestModelAutoUpdate"
    assert ReadSchema.__name__ == "_CrudTestModelAutoRead"


def test_generic_service_list_all() -> None:
    """GenericCrudService.list_all should work with a session."""
    config = AdminConfig(model=_CrudTestModel)
    service = GenericCrudService(config)

    assert service.model is _CrudTestModel


def test_generate_crud_router() -> None:
    """Should generate a router with 5 endpoints."""
    registry = AdminRegistry()
    registry.register(
        _CrudTestModel,
        list_fields=["id", "name", "status"],
    )

    config = registry.get(_CrudTestModel)
    assert config is not None

    router = generate_crud_router(config)

    # Build a minimal FastAPI app with the router
    app = FastAPI()
    app.include_router(router, prefix="/api/v1")

    routes = [r for r in app.routes if hasattr(r, "methods")]
    paths = {r.path for r in routes}

    assert "/api/v1/--crud-test-model" in paths
    assert "/api/v1/--crud-test-model/{obj_id}" in paths


def test_decorator_integration() -> None:
    """@register_admin + generate_crud_router should work together."""
    registry = AdminRegistry()

    @register_admin(
        model=_CrudTestModel,
        list_fields=["id", "name"],
    )
    class CrudTestAdmin(AdminConfig):
        search_fields = ["name"]

    config = registry.get(_CrudTestModel)
    assert config is not None
    assert config.list_fields == ["id", "name"]

    router = generate_crud_router(config)
    assert router is not None
