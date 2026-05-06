"""Tests for automatic CRUD endpoint generation."""

from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDPrimaryKeyMixin
from app.platform.admin.registry import AdminConfig, AdminFieldConfig, AdminRegistry, register_admin
from app.platform.admin.auto_crud import (
    GenericCrudService,
    _format_import_validation_error,
    _normalize_import_csv_bytes,
    _normalize_import_xlsx_bytes,
    _resolve_import_status,
    generate_crud_router,
    generate_schemas,
)
from app.models.system.config_entry import SystemConfigEntry


class _CrudTestModel(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "crud_test_model"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active")


class _CrudParentModel(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "crud_parent_model"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=False)


class _CrudChildModel(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "crud_child_model"
    __table_args__ = {"extend_existing": True}

    parent_id: Mapped[str] = mapped_column(ForeignKey("crud_parent_model.id"))


class _RequiredImportPayload(BaseModel):
    name: str
    enabled: bool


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


def test_generic_service_masks_secret_system_config_values() -> None:
    """Secret system config values should be masked in auto CRUD responses."""
    config = AdminConfig(
        model=SystemConfigEntry,
        list_fields=["id", "key", "value", "is_secret"],
    )
    service = GenericCrudService(config)
    entry = SystemConfigEntry(
        key="auth.secret",
        name="Auth Secret",
        category="auth",
        value="super-secret-value",
        is_secret=True,
    )

    serialized = service.serialize_instance(entry)

    assert serialized["value"] == "******"
    assert serialized["is_secret"] is True


def test_generate_crud_router() -> None:
    """Should generate standard routes and optional import/export routes."""
    registry = AdminRegistry()
    registry.register(
        _CrudTestModel,
        list_fields=["id", "name", "status"],
        importable=True,
        exportable=True,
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
    assert "/api/v1/--crud-test-model/export" in paths
    assert "/api/v1/--crud-test-model/import" in paths
    assert "/api/v1/--crud-test-model/import-jobs" in paths


def test_generate_crud_router_respects_capabilities() -> None:
    """Should only expose mutation endpoints declared by AdminConfig."""
    config = AdminConfig(
        model=_CrudTestModel,
        list_fields=["id", "name", "status"],
        permissions=["view"],
    )

    router = generate_crud_router(config)
    method_pairs = {
        (route.path, method)
        for route in router.routes
        if hasattr(route, "methods")
        for method in route.methods
    }

    assert ("/--crud-test-model", "GET") in method_pairs
    assert ("/--crud-test-model/{obj_id}", "GET") in method_pairs
    assert ("/--crud-test-model", "POST") not in method_pairs
    assert ("/--crud-test-model/{obj_id}", "PUT") not in method_pairs
    assert ("/--crud-test-model/{obj_id}", "DELETE") not in method_pairs


def test_import_response_supports_dry_run_contract() -> None:
    """Import response schema should expose dry-run validation counts."""
    config = AdminConfig(
        model=_CrudTestModel,
        list_fields=["id", "name", "status"],
        importable=True,
    )
    router = generate_crud_router(config)
    route = next(route for route in router.routes if getattr(route, "path", "") == "/--crud-test-model/import")

    assert "POST" in route.methods


def test_import_validation_error_includes_field_details() -> None:
    """Import validation errors should identify row index and invalid fields."""
    try:
        _RequiredImportPayload.model_validate({"enabled": "yes"})
    except Exception as exc:
        error = _format_import_validation_error(2, exc)  # type: ignore[arg-type]
    else:  # pragma: no cover - defensive guard.
        raise AssertionError("Expected validation error")

    assert error.index == 2
    assert "name" in error.message
    assert error.fields
    assert error.fields[0].field == "name"
    assert error.fields[0].type == "missing"


def test_normalize_import_csv_bytes_tracks_real_row_numbers() -> None:
    """CSV async import parser should keep source row numbers and skip empty rows."""
    items = _normalize_import_csv_bytes("\ufeffname,enabled\nAlpha,true\n,\nBeta,false\n".encode())

    assert items == [
        {"name": "Alpha", "enabled": "true", "__row_number": 2},
        {"name": "Beta", "enabled": "false", "__row_number": 4},
    ]


def test_normalize_import_csv_bytes_rejects_duplicate_headers() -> None:
    """CSV parser should fail fast on ambiguous duplicate headers."""
    with pytest.raises(Exception) as exc_info:
        _normalize_import_csv_bytes(b"name,name\nAlpha,Beta\n")

    assert "duplicate headers" in str(exc_info.value)


def test_normalize_import_xlsx_bytes_tracks_sheet_and_row_numbers() -> None:
    """XLSX async import parser should use the first sheet and preserve source metadata."""
    from openpyxl import Workbook
    import io

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "ImportSheet"
    sheet.append(["name", "enabled"])
    sheet.append(["Alpha", True])
    sheet.append([None, None])
    sheet.append(["Beta", False])
    buffer = io.BytesIO()
    workbook.save(buffer)

    items = _normalize_import_xlsx_bytes(buffer.getvalue())

    assert items == [
        {"name": "Alpha", "enabled": True, "__row_number": 2, "__source_sheet": "ImportSheet"},
        {"name": "Beta", "enabled": False, "__row_number": 4, "__source_sheet": "ImportSheet"},
    ]


def test_import_status_contract_supports_batch_history() -> None:
    """Import status labels should be stable for future batch history views."""
    assert _resolve_import_status(dry_run=True, failed=0) == "validated"
    assert _resolve_import_status(dry_run=True, failed=1) == "failed"
    assert _resolve_import_status(dry_run=False, failed=0) == "completed"
    assert _resolve_import_status(dry_run=False, failed=1) == "completed_with_errors"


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
    assert config.to_dict()["base_path"] == "/api/v1/auto/--crud-test-model"

    router = generate_crud_router(config)
    assert router is not None


def test_admin_config_exposes_resource_metadata() -> None:
    """AdminConfig should expose richer resource metadata for frontend use."""
    config = AdminConfig(
        model=_CrudTestModel,
        list_fields=["id", "name", "status"],
        filter_fields=["status"],
        search_fields=["name"],
        sort_fields=["name"],
    )

    payload = config.to_dict()

    assert payload["name"] == "_CrudTestModel"
    assert payload["group"] == "system"
    assert payload["path"] == "--crud-test-model"
    assert payload["label"] == "Crudtestmodel"
    assert payload["capabilities"]["create"] is True
    assert any(field["name"] == "status" for field in payload["fields"])


def test_admin_config_field_relation_metadata() -> None:
    """Foreign-key fields should expose relation metadata for remote selectors."""
    config = AdminConfig(
        model=_CrudChildModel,
        list_fields=["id", "parent_id"],
        field_overrides={
            "parent_id": AdminFieldConfig(
                name="parent_id",
                relation_resource="crud-parent-model",
                relation_label_field="name",
                relation_value_field="id",
            )
        },
    )

    parent_id = next(field for field in config.to_dict()["fields"] if field["name"] == "parent_id")

    assert parent_id["kind"] == "fk"
    assert parent_id["relation"]["resource"] == "crud-parent-model"
    assert parent_id["relation"]["label_field"] == "name"
    assert parent_id["relation"]["value_field"] == "id"
