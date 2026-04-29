"""Data permission engine – row-level and field-level access control.

The engine evaluates rules registered against ``(entity_type, role_codes)``
and produces:

* **Row-level filters** – constraints injected into SQLAlchemy ``Select``
  statements or applied to in-memory dicts.
* **Field-level filters** – ``visible_fields`` / ``hidden_fields`` applied to
  result dictionaries (e.g. before Pydantic serialisation).

Variable substitution
---------------------
Rule values may reference runtime context using ``${path.to.value}`` syntax::

    row_filter={"created_by": "${user.id}"}

The engine resolves the variable by walking the ``context`` dict.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from sqlalchemy import Select


@dataclass
class DataPermissionRule:
    """A declarative data-permission rule.

    Parameters
    ----------
    entity_type:
        Logical entity name, e.g. ``"system_users"`` or ``"monitor_devices"``.
    role_codes:
        Role codes this rule applies to.  Empty list = applies to **all** roles.
    row_filter:
        Dict mapping column names to literal values or ``${context.var}``
        expressions.  All conditions are AND-ed together.
    visible_fields:
        If provided, only these fields are retained (whitelist).
    hidden_fields:
        If provided, these fields are stripped (blacklist).
    priority:
        Higher priority rules are evaluated first.  Tie-break by registration
        order.
    """

    entity_type: str
    role_codes: list[str] = field(default_factory=list)
    row_filter: dict[str, Any] | None = None
    visible_fields: list[str] | None = None
    hidden_fields: list[str] | None = None
    priority: int = 0


class DataPermissionEngine:
    """In-memory rule registry and evaluator.

    Rules are registered at startup (or loaded from the database) and then
    evaluated per-request based on the caller's roles.
    """

    def __init__(self) -> None:
        self._rules: list[DataPermissionRule] = []

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, rule: DataPermissionRule) -> None:
        """Add a rule and re-sort by *priority* descending."""
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority, reverse=True)

    def clear(self) -> None:
        """Remove every registered rule (useful in tests)."""
        self._rules.clear()

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def rules_for(
        self, entity_type: str, role_codes: list[str]
    ) -> list[DataPermissionRule]:
        """Return rules matching *entity_type* and at least one of *role_codes*.

        Rules with an empty ``role_codes`` list match every role (global).
        """
        return [
            r
            for r in self._rules
            if r.entity_type == entity_type
            and (not r.role_codes or any(rc in r.role_codes for rc in role_codes))
        ]

    # ------------------------------------------------------------------
    # Row-level filtering
    # ------------------------------------------------------------------

    def apply_query_filter(
        self,
        query: Select,
        model: type[Any],
        entity_type: str,
        role_codes: list[str],
        context: dict[str, Any],
    ) -> Select:
        """Append ``WHERE`` clauses to a SQLAlchemy ``Select``.

        The *model* class is inspected via ``getattr`` to obtain the actual
        column objects, so the returned query is fully executable.
        """
        rules = self.rules_for(entity_type, role_codes)
        for rule in rules:
            if rule.row_filter:
                query = self._append_where(query, model, rule.row_filter, context)
        return query

    def _append_where(
        self,
        query: Select,
        model: type[Any],
        filter_spec: dict[str, Any],
        context: dict[str, Any],
    ) -> Select:
        for col_name, raw_value in filter_spec.items():
            value = self._resolve_value(raw_value, context)
            if value is None:
                continue
            if not hasattr(model, col_name):
                continue
            column = getattr(model, col_name)
            query = query.where(column == value)  # type: ignore[arg-type]
        return query

    def can_access_row(
        self,
        data: dict[str, Any],
        entity_type: str,
        role_codes: list[str],
        context: dict[str, Any],
    ) -> bool:
        """Post-query guard: ensure *data* satisfies every applicable row filter.

        Useful when row-level filters cannot be pushed to the database
        (e.g. complex business logic).
        """
        rules = self.rules_for(entity_type, role_codes)
        for rule in rules:
            if not rule.row_filter:
                continue
            for col_name, raw_value in rule.row_filter.items():
                expected = self._resolve_value(raw_value, context)
                if expected is None:
                    continue
                if data.get(col_name) != expected:
                    return False
        return True

    # ------------------------------------------------------------------
    # Field-level filtering
    # ------------------------------------------------------------------

    def apply_field_filter(
        self,
        data: dict[str, Any],
        entity_type: str,
        role_codes: list[str],
    ) -> dict[str, Any]:
        """Apply visible / hidden field rules to a single data dict.

        Evaluation order:
        1. If any rule specifies ``visible_fields``, the intersection of all
           such sets is used as a whitelist.
        2. ``hidden_fields`` from **all** applicable rules are merged into a
           blacklist and removed from the result.
        3. If no rules match, the dict is returned unchanged.
        """
        rules = self.rules_for(entity_type, role_codes)
        if not rules:
            return dict(data)

        visible: set[str] | None = None
        hidden: set[str] = set()

        for rule in rules:
            if rule.visible_fields is not None:
                if visible is None:
                    visible = set(rule.visible_fields)
                else:
                    visible &= set(rule.visible_fields)
            if rule.hidden_fields is not None:
                hidden |= set(rule.hidden_fields)

        if visible is not None:
            result = {k: v for k, v in data.items() if k in visible}
        else:
            result = dict(data)

        for key in hidden:
            result.pop(key, None)

        return result

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _resolve_value(raw: Any, context: dict[str, Any]) -> Any:
        """Resolve a value that may be a ``${context.path}`` expression."""
        if isinstance(raw, str) and raw.startswith("${") and raw.endswith("}"):
            path = raw[2:-1]
            return DataPermissionEngine._walk_context(path, context)
        return raw

    @staticmethod
    def _walk_context(path: str, context: dict[str, Any]) -> Any:
        parts = path.split(".")
        value: Any = context
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            else:
                return None
            if value is None:
                return None
        return value
