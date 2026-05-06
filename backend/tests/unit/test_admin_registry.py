"""Tests for the Admin registration decorator and registry."""

from __future__ import annotations

import uuid

import pytest
from sqlalchemy import Column, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, UUIDPrimaryKeyMixin
from app.platform.admin.registry import AdminConfig, AdminRegistry, register_admin


class _FakeModel(UUIDPrimaryKeyMixin, Base):
    """A fake SQLAlchemy model for testing."""

    __tablename__ = "fake_model_test"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=True)


class _FakeModel2(UUIDPrimaryKeyMixin, Base):
    """Another fake model for testing."""

    __tablename__ = "fake_model2_test"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=True)


class _SensitiveModel(UUIDPrimaryKeyMixin, Base):
    """A fake model with sensitive fields for safety defaults."""

    __tablename__ = "sensitive_model_test"
    __table_args__ = {"extend_existing": True}

    name: Mapped[str] = mapped_column(String(50), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=True)
    api_token: Mapped[str] = mapped_column(String(255), nullable=True)


def setup_function() -> None:
    """Clear registry before each test."""
    registry = AdminRegistry()
    registry.clear()


# ---------------------------------------------------------------------------
# AdminConfig
# ---------------------------------------------------------------------------


def test_admin_config_permission_codes() -> None:
    """Permission codes should be auto-generated from model name."""
    config = AdminConfig(model=_FakeModel)
    codes = config.get_permission_codes()

    assert "view" in codes
    assert "create" in codes
    assert "update" in codes
    assert "delete" in codes
    assert codes["view"].endswith(":view")


def test_admin_config_snake_case_conversion() -> None:
    """CamelCase model names should be converted to snake_case."""
    config = AdminConfig(model=_FakeModel)
    codes = config.get_permission_codes()

    assert "fake_model" in codes["view"]


def test_admin_config_to_dict() -> None:
    """Config should serialize to dict for API responses."""
    config = AdminConfig(
        model=_FakeModel,
        list_fields=["id", "name"],
        permissions=["view"],
    )
    data = config.to_dict()

    assert data["model"] == "_FakeModel"
    assert data["list_fields"] == ["id", "name"]
    assert data["permissions"] == ["view"]
    assert "permission_codes" in data


def test_admin_config_excludes_sensitive_fields_by_default() -> None:
    """Sensitive-looking fields should not leak through resource metadata."""
    config = AdminConfig(
        model=_SensitiveModel,
        list_fields=["id", "name", "password_hash", "api_token"],
        detail_fields=["id", "name", "password_hash", "api_token"],
        form_fields=["name", "password_hash", "api_token"],
        filter_fields=["password_hash"],
        search_fields=["api_token"],
        sort_fields=["password_hash"],
    )
    payload = config.to_dict()

    assert config.get_all_field_names() == ["id", "name"]
    assert payload["list_fields"] == ["id", "name"]
    assert payload["detail_fields"] == ["id", "name"]
    assert payload["form_fields"] == ["name"]
    assert payload["filter_fields"] == []
    assert payload["search_fields"] == []
    assert payload["sort_fields"] == []
    assert {field["name"] for field in payload["fields"]} == {"id", "name"}


def test_registered_admin_resources_do_not_expose_sensitive_fields() -> None:
    """Runtime registered admin resources should not expose sensitive fields."""
    from app.api.v1.auto_crud import build_auto_crud_router
    from app.platform.plugin_registry import registry as plugin_registry

    AdminRegistry().clear()
    plugin_registry.load(["monitor", "system"])
    plugin_registry.collect_admin_configs()
    build_auto_crud_router()

    leaked_fields: list[str] = []
    for config in AdminRegistry().all():
        for field in config.get_all_field_names():
            if config.is_sensitive_field(field):
                leaked_fields.append(f"{config.model.__name__}.{field}")

    assert leaked_fields == []


# ---------------------------------------------------------------------------
# AdminRegistry
# ---------------------------------------------------------------------------


def test_registry_register_and_get() -> None:
    """Registry should store and retrieve configurations."""
    registry = AdminRegistry()

    config = registry.register(_FakeModel, list_fields=["id"])

    retrieved = registry.get(_FakeModel)
    assert retrieved is config
    assert retrieved is not None
    assert retrieved.list_fields == ["id"]


def test_registry_get_by_name() -> None:
    """Registry should support lookup by model name."""
    registry = AdminRegistry()
    registry.register(_FakeModel)

    found = registry.get_by_name("_FakeModel")
    assert found is not None
    assert found.model is _FakeModel

    not_found = registry.get_by_name("NonExistent")
    assert not_found is None


def test_registry_all_and_models() -> None:
    """Registry should list all configs and models."""
    registry = AdminRegistry()
    registry.register(_FakeModel)
    registry.register(_FakeModel2)

    assert len(registry.all()) == 2
    assert len(registry.models()) == 2


def test_registry_clear() -> None:
    """Registry should support clearing all registrations."""
    registry = AdminRegistry()
    registry.register(_FakeModel)

    registry.clear()
    assert registry.get(_FakeModel) is None


def test_registry_is_singleton() -> None:
    """AdminRegistry should be a singleton."""
    registry1 = AdminRegistry()
    registry2 = AdminRegistry()

    assert registry1 is registry2


# ---------------------------------------------------------------------------
# @register_admin decorator
# ---------------------------------------------------------------------------


def test_register_admin_decorator_with_model() -> None:
    """Decorator should register config with explicit model parameter."""
    registry = AdminRegistry()

    @register_admin(
        model=_FakeModel,
        list_fields=["id", "name"],
        filter_fields=["name"],
    )
    class FakeAdmin(AdminConfig):
        search_fields = ["name"]

    config = registry.get(_FakeModel)
    assert config is not None
    assert config.list_fields == ["id", "name"]
    assert config.filter_fields == ["name"]


def test_register_admin_decorator_direct() -> None:
    """Decorator should work when applied directly to a model class."""
    registry = AdminRegistry()

    @register_admin(list_fields=["id"])
    class _DirectModel(UUIDPrimaryKeyMixin, Base):
        __tablename__ = "direct_model_test"
        __table_args__ = {"extend_existing": True}

        name: Mapped[str] = mapped_column(String(50), nullable=True)

    config = registry.get(_DirectModel)
    assert config is not None
    assert config.list_fields == ["id"]


def test_register_admin_default_config() -> None:
    """Decorator without extra args should create default config."""
    registry = AdminRegistry()

    @register_admin(model=_FakeModel2)
    class Fake2Admin(AdminConfig):
        pass

    config = registry.get(_FakeModel2)
    assert config is not None
    assert config.list_fields == []
    assert config.permissions == ["view", "create", "update", "delete"]


def test_register_admin_permission_override() -> None:
    """Custom permission codes should override auto-generated ones."""
    registry = AdminRegistry()

    @register_admin(
        model=_FakeModel,
        permission_view="custom:view",
        permission_create="custom:create",
    )
    class CustomPermAdmin(AdminConfig):
        pass

    config = registry.get(_FakeModel)
    assert config is not None
    codes = config.get_permission_codes()

    assert codes["view"] == "custom:view"
    assert codes["create"] == "custom:create"
    # _FakeModel -> __fake_model (leading underscore preserved)
    assert codes["update"] == "system:__fake_model:update"


def test_register_admin_model_required_for_config_class() -> None:
    """Decorating AdminConfig subclass without model should raise error."""
    with pytest.raises(ValueError, match="model.*required"):

        @register_admin(list_fields=["id"])
        class BadAdmin(AdminConfig):
            pass
