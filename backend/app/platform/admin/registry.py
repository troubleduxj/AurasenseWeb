"""Admin registration decorator and registry.

Provides a declarative way to register models for automatic CRUD endpoint
generation, similar to Django Admin but for FastAPI.

Example:
    from app.platform.admin import register_admin, AdminConfig

    @register_admin(
        model=User,
        list_fields=["id", "username", "email"],
        filter_fields=["username", "is_active"],
        permissions=["view", "create", "update", "delete"],
    )
    class UserAdmin(AdminConfig):
        search_fields = ["username", "email"]
        sort_fields = ["created_at"]
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, ClassVar, Generic, TypeVar

from sqlalchemy.orm import DeclarativeBase

ModelT = TypeVar("ModelT", bound=DeclarativeBase)

DEFAULT_SENSITIVE_FIELD_NAMES = {
    "access_key",
    "api_key",
    "api_secret",
    "client_secret",
    "credential",
    "credentials",
    "key_hash",
    "password",
    "password_hash",
    "private_key",
    "refresh_token",
    "secret",
    "secret_key",
    "session_key",
    "token",
    "token_jti",
}

DEFAULT_SENSITIVE_FIELD_SUFFIXES = (
    "_access_key",
    "_api_key",
    "_credential",
    "_credentials",
    "_hash",
    "_password",
    "_private_key",
    "_token",
)


@dataclass
class AdminFieldConfig:
    """Optional per-field overrides for resource metadata."""

    name: str
    label: str | None = None
    kind: str | None = None
    placeholder: str | None = None
    help_text: str | None = None
    read_only: bool | None = None
    required: bool | None = None
    visible_in_list: bool | None = None
    visible_in_detail: bool | None = None
    visible_in_form: bool | None = None
    filterable: bool | None = None
    searchable: bool | None = None
    sortable: bool | None = None
    choices: list[dict[str, Any]] | None = None
    relation_resource: str | None = None
    relation_label_field: str | None = None
    relation_value_field: str | None = None
    remote_options_path: str | None = None


@dataclass
class AdminActionConfig:
    """Metadata for resource actions exposed to the frontend."""

    key: str
    label: str
    kind: str = "row"
    method: str = "POST"
    permission: str | None = None
    confirmation: str | None = None


@dataclass
class AdminCapabilitySet:
    """Flags describing what the resource supports."""

    create: bool = True
    update: bool = True
    delete: bool = True
    detail: bool = True
    importable: bool = False
    exportable: bool = False
    bulk_actions: bool = False

    def to_dict(self) -> dict[str, bool]:
        return {
            "create": self.create,
            "update": self.update,
            "delete": self.delete,
            "detail": self.detail,
            "importable": self.importable,
            "exportable": self.exportable,
            "bulk_actions": self.bulk_actions,
        }


@dataclass
class AdminConfig(Generic[ModelT]):
    """Configuration for a registered admin model.

    This class serves both as a dataclass holding configuration
    and as a base class that can be subclassed for customization.
    """

    model: type[ModelT]
    name: str | None = None
    label: str | None = None
    group: str | None = None
    icon: str | None = None
    path: str | None = None
    description: str | None = None
    list_fields: list[str] = field(default_factory=list)
    detail_fields: list[str] = field(default_factory=list)
    form_fields: list[str] = field(default_factory=list)
    filter_fields: list[str] = field(default_factory=list)
    search_fields: list[str] = field(default_factory=list)
    sort_fields: list[str] = field(default_factory=list)
    readonly_fields: list[str] = field(default_factory=list)
    permissions: list[str] = field(
        default_factory=lambda: ["view", "create", "update", "delete"]
    )
    actions: list[AdminActionConfig] = field(default_factory=list)
    bulk_actions: list[AdminActionConfig] = field(default_factory=list)
    field_overrides: dict[str, AdminFieldConfig] = field(default_factory=dict)
    default_sort: str = "-created_at"
    page_size: int = 20
    page_size_options: list[int] = field(default_factory=lambda: [10, 20, 50, 100])
    importable: bool = False
    exportable: bool = False
    sensitive_fields: list[str] = field(default_factory=list)

    # Permission code overrides (auto-generated if not provided)
    permission_view: str | None = None
    permission_create: str | None = None
    permission_update: str | None = None
    permission_delete: str | None = None

    def __post_init__(self) -> None:
        if not self.name:
            self.name = self.model.__name__
        if not self.label:
            self.label = self._prettify_name(self.model.__name__)
        if not self.group:
            self.group = self._get_domain()
        if not self.path:
            self.path = self._to_kebab_case(self.model.__name__).replace("_", "-")
        if not self.detail_fields:
            self.detail_fields = list(self.list_fields)
        if not self.form_fields:
            self.form_fields = self._infer_form_fields()
        self._apply_sensitive_field_defaults()
        self.field_overrides = {
            name: value
            if isinstance(value, AdminFieldConfig)
            else AdminFieldConfig(name=name, **value)
            for name, value in self.field_overrides.items()
        }

    def get_permission_codes(self) -> dict[str, str]:
        """Generate permission codes based on model name.

        Format: {domain}:{model_snake}:{action}
        Examples:
            - system:user:view
            - monitor:device:create
        """
        domain = self._get_domain()
        model_name = self._to_snake_case(self.model.__name__)

        return {
            "view": self.permission_view or f"{domain}:{model_name}:view",
            "create": self.permission_create or f"{domain}:{model_name}:create",
            "update": self.permission_update or f"{domain}:{model_name}:update",
            "delete": self.permission_delete or f"{domain}:{model_name}:delete",
        }

    def get_resource_name(self) -> str:
        return self.name or self.model.__name__

    def get_path(self) -> str:
        return self.path or self._to_kebab_case(self.model.__name__).replace("_", "-")

    def get_capabilities(self) -> AdminCapabilitySet:
        return AdminCapabilitySet(
            create="create" in self.permissions,
            update="update" in self.permissions,
            delete="delete" in self.permissions,
            detail="view" in self.permissions,
            importable=self.importable,
            exportable=self.exportable,
            bulk_actions="delete" in self.permissions or len(self.bulk_actions) > 0,
        )

    def get_all_field_names(self) -> list[str]:
        ordered_fields: list[str] = []
        groups = (
            self.list_fields,
            self.detail_fields,
            self.form_fields,
            self.filter_fields,
            self.search_fields,
            self.sort_fields,
        )
        for fields in groups:
            for field_name in fields:
                if field_name not in ordered_fields:
                    ordered_fields.append(field_name)

        if not ordered_fields:
            ordered_fields = [column.name for column in self.model.__table__.columns]

        return [
            field_name
            for field_name in ordered_fields
            if not self.is_sensitive_field(field_name)
        ]

    def is_sensitive_field(self, field_name: str) -> bool:
        normalized = field_name.lower()
        return normalized in self.sensitive_fields or self._looks_sensitive_field(normalized)

    def get_field_metadata(self) -> list[dict[str, Any]]:
        return [
            self._build_field_metadata(field_name)
            for field_name in self.get_all_field_names()
        ]

    def to_dict(self) -> dict[str, Any]:
        """Serialize config to dict for API responses."""
        return {
            "name": self.get_resource_name(),
            "model": self.model.__name__,
            "label": self.label,
            "group": self.group,
            "icon": self.icon,
            "path": self.get_path(),
            "base_path": f"/api/v1/auto/{self.get_path()}",
            "description": self.description,
            "list_fields": self.list_fields,
            "detail_fields": self.detail_fields,
            "form_fields": self.form_fields,
            "filter_fields": self.filter_fields,
            "search_fields": self.search_fields,
            "sort_fields": self.sort_fields,
            "readonly_fields": self.readonly_fields,
            "permissions": self.permissions,
            "permission_codes": self.get_permission_codes(),
            "default_sort": self.default_sort,
            "page_size": self.page_size,
            "page_size_options": self.page_size_options,
            "capabilities": self.get_capabilities().to_dict(),
            "fields": self.get_field_metadata(),
            "actions": [self._serialize_action(action) for action in self.actions],
            "bulk_actions": [
                self._serialize_action(action) for action in self.bulk_actions
            ],
        }

    def _infer_form_fields(self) -> list[str]:
        fields = self.list_fields or [column.name for column in self.model.__table__.columns]
        form_fields: list[str] = []
        for field_name in fields:
            if self.is_sensitive_field(field_name):
                continue
            attr = getattr(self.model, field_name, None)
            if attr is None:
                continue
            if getattr(attr, "primary_key", False):
                continue
            form_fields.append(field_name)
        return form_fields

    def _apply_sensitive_field_defaults(self) -> None:
        self.sensitive_fields = sorted({field.lower() for field in self.sensitive_fields})
        for attr_name in (
            "list_fields",
            "detail_fields",
            "form_fields",
            "filter_fields",
            "search_fields",
            "sort_fields",
            "readonly_fields",
        ):
            fields = getattr(self, attr_name)
            setattr(
                self,
                attr_name,
                [field_name for field_name in fields if not self.is_sensitive_field(field_name)],
            )

    @staticmethod
    def _looks_sensitive_field(field_name: str) -> bool:
        return field_name in DEFAULT_SENSITIVE_FIELD_NAMES or any(
            field_name.endswith(suffix) for suffix in DEFAULT_SENSITIVE_FIELD_SUFFIXES
        )

    def _build_field_metadata(self, field_name: str) -> dict[str, Any]:
        attr = getattr(self.model, field_name, None)
        if attr is None or not hasattr(attr, "type"):
            metadata = {
                "name": field_name,
                "label": self._prettify_name(field_name),
                "kind": "string",
                "nullable": True,
                "required": False,
                "read_only": field_name in self.readonly_fields,
                "visible_in_list": field_name in self.list_fields,
                "visible_in_detail": field_name in self.detail_fields,
                "visible_in_form": field_name in self.form_fields,
                "filterable": field_name in self.filter_fields,
                "searchable": field_name in self.search_fields,
                "sortable": field_name in self.sort_fields,
                "choices": None,
                "relation": None,
                "placeholder": None,
                "help_text": None,
            }
            return self._apply_field_override(field_name, metadata)

        kind = self._infer_field_kind(attr)
        relation = self._infer_relation_metadata(attr)
        if relation is not None:
            kind = "fk"
        nullable = bool(getattr(attr, "nullable", True))
        is_pk = bool(getattr(attr, "primary_key", False))
        default = getattr(attr, "default", None)
        required = not nullable and default is None and not is_pk
        metadata = {
            "name": field_name,
            "label": self._prettify_name(field_name),
            "kind": kind,
            "nullable": nullable,
            "required": required,
            "read_only": is_pk or field_name in self.readonly_fields,
            "visible_in_list": field_name in self.list_fields,
            "visible_in_detail": field_name in self.detail_fields,
            "visible_in_form": field_name in self.form_fields and not is_pk,
            "filterable": field_name in self.filter_fields,
            "searchable": field_name in self.search_fields,
            "sortable": field_name in self.sort_fields,
            "choices": self._extract_choices(attr),
            "relation": relation,
            "placeholder": None,
            "help_text": None,
        }
        return self._apply_field_override(field_name, metadata)

    def _apply_field_override(
        self, field_name: str, metadata: dict[str, Any]
    ) -> dict[str, Any]:
        override = self.field_overrides.get(field_name)
        if override is None:
            return metadata

        for key, value in override.__dict__.items():
            if key == "name" or value is None:
                continue
            if key in {
                "relation_resource",
                "relation_label_field",
                "relation_value_field",
                "remote_options_path",
            }:
                relation = metadata.get("relation") or {}
                relation_key = key.removeprefix("relation_")
                if key == "remote_options_path":
                    relation_key = "remote_options_path"
                relation[relation_key] = value
                metadata["relation"] = relation
                if key == "relation_resource":
                    metadata["kind"] = "fk"
                continue
            metadata[key] = value
        return metadata

    def _serialize_action(self, action: AdminActionConfig) -> dict[str, Any]:
        return {
            "key": action.key,
            "label": action.label,
            "kind": action.kind,
            "method": action.method,
            "permission": action.permission,
            "confirmation": action.confirmation,
        }

    def _extract_choices(self, attr: Any) -> list[dict[str, Any]] | None:
        enum_class = getattr(attr.type, "enum_class", None)
        if enum_class is None or not issubclass(enum_class, Enum):
            return None
        return [
            {"label": member.name.replace("_", " ").title(), "value": member.value}
            for member in enum_class
        ]

    def _infer_field_kind(self, attr: Any) -> str:
        from sqlalchemy import Boolean, Date, DateTime, Float, Integer, JSON, String, Text, Uuid
        from sqlalchemy import Enum as SQLEnum

        column_type = attr.type
        if isinstance(column_type, Uuid):
            return "uuid"
        if isinstance(column_type, Boolean):
            return "boolean"
        if isinstance(column_type, Integer):
            return "number"
        if isinstance(column_type, Float):
            return "number"
        if isinstance(column_type, DateTime):
            return "datetime"
        if isinstance(column_type, Date):
            return "date"
        if isinstance(column_type, JSON):
            return "json"
        if isinstance(column_type, SQLEnum):
            return "enum"
        if isinstance(column_type, Text):
            return "text"
        if isinstance(column_type, String):
            return "string"
        return "string"

    def _infer_relation_metadata(self, attr: Any) -> dict[str, Any] | None:
        columns = getattr(getattr(attr, "property", None), "columns", None)
        if not columns:
            return None

        foreign_keys = list(getattr(columns[0], "foreign_keys", []) or [])
        if not foreign_keys:
            return None

        target_column = foreign_keys[0].column
        target_table = target_column.table
        resource_name = str(target_table.name).replace("_", "-")
        return {
            "resource": resource_name,
            "label_field": "name",
            "value_field": str(target_column.name),
            "remote_options_path": f"/api/v1/auto/{resource_name}",
        }

    def _get_domain(self) -> str:
        module_parts = self.model.__module__.split(".")
        domain = "system"
        for part in module_parts:
            if part in ("monitor", "system"):
                domain = part
                break
        return domain

    @staticmethod
    def _to_snake_case(name: str) -> str:
        """Convert CamelCase to snake_case."""
        result = []
        for i, char in enumerate(name):
            if char.isupper() and i > 0:
                result.append("_")
            result.append(char.lower())
        return "".join(result)

    @staticmethod
    def _to_kebab_case(name: str) -> str:
        result = []
        for i, char in enumerate(name):
            if char.isupper() and i > 0:
                result.append("-")
            result.append(char.lower())
        return "".join(result)

    @staticmethod
    def _prettify_name(name: str) -> str:
        return name.replace("_", " ").strip().title()


class AdminRegistry:
    """Global registry for admin configurations.

    Usage:
        # Register via decorator (automatic)
        @register_admin(model=User, ...)
        class UserAdmin(AdminConfig): ...

        # Access registry
        from app.platform.admin import AdminRegistry
        registry = AdminRegistry()
        config = registry.get(User)
    """

    _instance: ClassVar[AdminRegistry | None] = None
    _configs: dict[type[DeclarativeBase], AdminConfig[Any]]

    def __new__(cls) -> AdminRegistry:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._configs = {}
        return cls._instance

    def register(
        self,
        model: type[ModelT],
        config_class: type[AdminConfig[ModelT]] | None = None,
        **kwargs: Any,
    ) -> AdminConfig[ModelT]:
        """Register a model with its admin configuration."""
        if config_class is not None:
            config = config_class(model=model, **kwargs)
        else:
            config = AdminConfig(model=model, **kwargs)

        self._configs[model] = config
        return config

    def get(self, model: type[ModelT]) -> AdminConfig[ModelT] | None:
        """Get admin configuration for a model."""
        return self._configs.get(model)

    def get_by_name(self, name: str) -> AdminConfig[Any] | None:
        """Get admin configuration by model name or resource name."""
        for model, config in self._configs.items():
            if model.__name__ == name or config.get_resource_name() == name:
                return config
        return None

    def all(self) -> list[AdminConfig[Any]]:
        """Get all registered admin configurations."""
        return list(self._configs.values())

    def models(self) -> list[type[DeclarativeBase]]:
        """Get all registered model classes."""
        return list(self._configs.keys())

    def clear(self) -> None:
        """Clear all registrations (useful for testing)."""
        self._configs.clear()


def register_admin(
    model: type[ModelT] | None = None,
    *,
    list_fields: list[str] | None = None,
    detail_fields: list[str] | None = None,
    form_fields: list[str] | None = None,
    filter_fields: list[str] | None = None,
    search_fields: list[str] | None = None,
    sort_fields: list[str] | None = None,
    permissions: list[str] | None = None,
    default_sort: str | None = None,
    page_size: int | None = None,
    **extra_config: Any,
) -> Any:
    """Decorator to register a model for automatic CRUD endpoints."""
    registry = AdminRegistry()

    kwargs: dict[str, Any] = {}
    if list_fields is not None:
        kwargs["list_fields"] = list_fields
    if detail_fields is not None:
        kwargs["detail_fields"] = detail_fields
    if form_fields is not None:
        kwargs["form_fields"] = form_fields
    if filter_fields is not None:
        kwargs["filter_fields"] = filter_fields
    if search_fields is not None:
        kwargs["search_fields"] = search_fields
    if sort_fields is not None:
        kwargs["sort_fields"] = sort_fields
    if permissions is not None:
        kwargs["permissions"] = permissions
    if default_sort is not None:
        kwargs["default_sort"] = default_sort
    if page_size is not None:
        kwargs["page_size"] = page_size
    kwargs.update(extra_config)

    def decorator(cls: type[Any]) -> type[Any]:
        target_model: type[ModelT]

        if model is not None:
            target_model = model
        elif hasattr(cls, "__tablename__"):
            target_model = cls  # type: ignore[assignment]
        else:
            raise ValueError(
                "The 'model' parameter is required when decorating "
                "a non-model class. Use @register_admin(model=MyModel) "
                "or decorate the model class directly."
            )

        is_config_class = (
            isinstance(cls, type)
            and issubclass(cls, AdminConfig)
            and cls is not AdminConfig
        )

        config_class: type[AdminConfig[ModelT]] | None = None
        if is_config_class:
            config_class = cls  # type: ignore[assignment]

        registry.register(target_model, config_class=config_class, **kwargs)
        return cls

    return decorator


# Convenience singleton instance
admin_registry = AdminRegistry()
