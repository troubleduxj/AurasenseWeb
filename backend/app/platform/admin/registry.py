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
from typing import Any, Callable, ClassVar, Generic, TypeVar

from sqlalchemy.orm import DeclarativeBase

ModelT = TypeVar("ModelT", bound=DeclarativeBase)


@dataclass
class AdminConfig(Generic[ModelT]):
    """Configuration for a registered admin model.

    This class serves both as a dataclass holding configuration
    and as a base class that can be subclassed for customization.
    """

    model: type[ModelT]
    list_fields: list[str] = field(default_factory=list)
    detail_fields: list[str] = field(default_factory=list)
    filter_fields: list[str] = field(default_factory=list)
    search_fields: list[str] = field(default_factory=list)
    sort_fields: list[str] = field(default_factory=list)
    permissions: list[str] = field(
        default_factory=lambda: ["view", "create", "update", "delete"]
    )
    default_sort: str = "-created_at"
    page_size: int = 20
    page_size_options: list[int] = field(default_factory=lambda: [10, 20, 50, 100])

    # Permission code overrides (auto-generated if not provided)
    permission_view: str | None = None
    permission_create: str | None = None
    permission_update: str | None = None
    permission_delete: str | None = None

    def get_permission_codes(self) -> dict[str, str]:
        """Generate permission codes based on model name.

        Format: {domain}:{model_snake}:{action}
        Examples:
            - system:user:view
            - monitor:device:create
        """
        # Derive domain from model module (e.g., app.models.monitor.device -> monitor)
        module_parts = self.model.__module__.split(".")
        domain = "system"
        for part in module_parts:
            if part in ("monitor", "system"):
                domain = part
                break

        # Convert model name to snake_case
        model_name = self._to_snake_case(self.model.__name__)

        return {
            "view": self.permission_view or f"{domain}:{model_name}:view",
            "create": self.permission_create or f"{domain}:{model_name}:create",
            "update": self.permission_update or f"{domain}:{model_name}:update",
            "delete": self.permission_delete or f"{domain}:{model_name}:delete",
        }

    @staticmethod
    def _to_snake_case(name: str) -> str:
        """Convert CamelCase to snake_case."""
        result = []
        for i, char in enumerate(name):
            if char.isupper() and i > 0:
                result.append("_")
            result.append(char.lower())
        return "".join(result)

    def to_dict(self) -> dict[str, Any]:
        """Serialize config to dict for API responses."""
        return {
            "model": self.model.__name__,
            "list_fields": self.list_fields,
            "detail_fields": self.detail_fields,
            "filter_fields": self.filter_fields,
            "search_fields": self.search_fields,
            "sort_fields": self.sort_fields,
            "permissions": self.permissions,
            "permission_codes": self.get_permission_codes(),
            "default_sort": self.default_sort,
            "page_size": self.page_size,
            "page_size_options": self.page_size_options,
        }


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
        """Register a model with its admin configuration.

        Args:
            model: The SQLAlchemy model class
            config_class: Optional custom AdminConfig subclass
            **kwargs: Configuration fields if config_class not provided

        Returns:
            The registered AdminConfig instance
        """
        if config_class is not None:
            # Use provided config class - instantiate with model
            config = config_class(model=model, **kwargs)
        else:
            # Create default config with provided kwargs
            config = AdminConfig(model=model, **kwargs)

        self._configs[model] = config
        return config

    def get(self, model: type[ModelT]) -> AdminConfig[ModelT] | None:
        """Get admin configuration for a model."""
        return self._configs.get(model)

    def get_by_name(self, name: str) -> AdminConfig[Any] | None:
        """Get admin configuration by model name."""
        for model, config in self._configs.items():
            if model.__name__ == name:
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
    filter_fields: list[str] | None = None,
    search_fields: list[str] | None = None,
    sort_fields: list[str] | None = None,
    permissions: list[str] | None = None,
    default_sort: str | None = None,
    page_size: int | None = None,
    **extra_config: Any,
) -> Any:
    """Decorator to register a model for automatic CRUD endpoints.

    Usage:
        @register_admin(model=User, list_fields=["id", "name"])
        class UserAdmin(AdminConfig):
            search_fields = ["name"]

    Args:
        model: The SQLAlchemy model class. Required when decorating
            an AdminConfig subclass. Optional when decorating the model itself.
        list_fields: Fields to display in list view
        detail_fields: Fields to display in detail view (defaults to list_fields)
        filter_fields: Fields that can be filtered
        search_fields: Fields that can be searched
        sort_fields: Fields that can be sorted
        permissions: Allowed actions ["view", "create", "update", "delete"]
        default_sort: Default sort field (prefix with - for desc)
        page_size: Default page size
        **extra_config: Additional configuration options

    Returns:
        A decorator function
    """
    registry = AdminRegistry()

    # Build kwargs from decorator arguments
    kwargs: dict[str, Any] = {}
    if list_fields is not None:
        kwargs["list_fields"] = list_fields
    if detail_fields is not None:
        kwargs["detail_fields"] = detail_fields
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
        # Determine target model
        target_model: type[ModelT]

        if model is not None:
            target_model = model
        elif hasattr(cls, "__tablename__"):
            # Decorating a model class directly
            target_model = cls  # type: ignore[assignment]
        else:
            raise ValueError(
                "The 'model' parameter is required when decorating "
                "a non-model class. Use @register_admin(model=MyModel) "
                "or decorate the model class directly."
            )

        # Check if cls is an AdminConfig subclass (not AdminConfig itself)
        is_config_class = (
            isinstance(cls, type)
            and issubclass(cls, AdminConfig)
            and cls is not AdminConfig
        )

        config_class: type[AdminConfig[ModelT]] | None = None
        if is_config_class:
            config_class = cls  # type: ignore[assignment]

        # Register the configuration
        registry.register(target_model, config_class=config_class, **kwargs)

        # Return the original class unchanged
        return cls

    return decorator


# Convenience singleton instance
admin_registry = AdminRegistry()
