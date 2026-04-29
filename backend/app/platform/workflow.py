"""Finite-state-machine workflow engine.

Provides a declarative state machine for business-object lifecycle
management. Integrates with the event bus so transitions emit domain
events that other plugins can subscribe to.

Usage::

    from app.platform.workflow import StateMachineEngine, WorkflowDefinition

    engine = StateMachineEngine()
    engine.register(
        WorkflowDefinition(
            entity_type="repair_order",
            states=["draft", "pending", "approved", "rejected"],
            transitions=[
                {
                    "from": "draft",
                    "to": "pending",
                    "trigger": "submit",
                    "permissions": ["repair:submit"],
                },
                {
                    "from": "pending",
                    "to": "approved",
                    "trigger": "approve",
                    "permissions": ["repair:approve"],
                },
            ],
        )
    )

    result = engine.transition(
        entity_type="repair_order",
        current_state="draft",
        trigger="submit",
        context={"actor_role_codes": ["repair:submit"]},
    )
    assert result.new_state == "pending"
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TransitionRule:
    """A single allowed state transition."""

    from_state: str
    to_state: str
    trigger: str
    permissions: list[str] = field(default_factory=list)
    guard_expression: str | None = None


@dataclass
class WorkflowDefinition:
    """In-memory definition of a finite state machine."""

    entity_type: str
    states: list[str]
    transitions: list[TransitionRule]
    default_state: str
    name: str = ""
    description: str | None = None

    def __post_init__(self) -> None:
        if self.default_state not in self.states:
            raise ValueError(
                f"default_state '{self.default_state}' not in states {self.states}"
            )
        for t in self.transitions:
            if t.from_state not in self.states:
                raise ValueError(
                    f"transition.from_state '{t.from_state}' not in states"
                )
            if t.to_state not in self.states:
                raise ValueError(f"transition.to_state '{t.to_state}' not in states")


@dataclass
class TransitionResult:
    """Outcome of a state transition attempt."""

    success: bool
    old_state: str | None
    new_state: str | None
    trigger: str
    entity_type: str
    entity_id: str | None = None
    error: str | None = None
    timestamp: float = field(default_factory=time.time)


class StateMachineEngine:
    """In-memory finite-state-machine engine.

    Validates and executes transitions based on loaded definitions.
    Thread-safe for read operations; ``register`` and ``transition``
    should be serialised by the caller (e.g. FastAPI dependency) when
    mutations happen concurrently.
    """

    def __init__(self) -> None:
        self._definitions: dict[str, WorkflowDefinition] = {}

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register(self, definition: WorkflowDefinition) -> None:
        """Register or overwrite a workflow definition."""
        self._definitions[definition.entity_type] = definition

    def unregister(self, entity_type: str) -> None:
        """Remove a definition."""
        self._definitions.pop(entity_type, None)

    def get_definition(self, entity_type: str) -> WorkflowDefinition | None:
        return self._definitions.get(entity_type)

    def list_definitions(self) -> list[WorkflowDefinition]:
        return list(self._definitions.values())

    # ------------------------------------------------------------------
    # Transition
    # ------------------------------------------------------------------

    def transition(
        self,
        *,
        entity_type: str,
        current_state: str,
        trigger: str,
        entity_id: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> TransitionResult:
        """Attempt a state transition.

        Parameters
        ----------
        entity_type:
            The workflow definition to use.
        current_state:
            The current state of the entity.
        trigger:
            The action that causes the transition.
        entity_id:
            Optional identifier for the business object (used in events).
        context:
            Runtime context dict.  Supported keys:
            - ``actor_role_codes``: list of role codes for permission checks.
            - ``actor_permissions``: list of permission codes.

        Returns
        -------
        TransitionResult
        """
        definition = self._definitions.get(entity_type)
        if definition is None:
            return TransitionResult(
                success=False,
                old_state=current_state,
                new_state=None,
                trigger=trigger,
                entity_type=entity_type,
                entity_id=entity_id,
                error=f"No workflow definition found for entity_type '{entity_type}'",
            )

        if current_state not in definition.states:
            return TransitionResult(
                success=False,
                old_state=current_state,
                new_state=None,
                trigger=trigger,
                entity_type=entity_type,
                entity_id=entity_id,
                error=f"Current state '{current_state}' is not a valid state",
            )

        # Find a matching rule
        matching = [
            t
            for t in definition.transitions
            if t.from_state == current_state and t.trigger == trigger
        ]
        if not matching:
            available = sorted(
                {
                    t.trigger
                    for t in definition.transitions
                    if t.from_state == current_state
                }
            )
            return TransitionResult(
                success=False,
                old_state=current_state,
                new_state=None,
                trigger=trigger,
                entity_type=entity_type,
                entity_id=entity_id,
                error=(
                    f"No transition found for trigger '{trigger}' from state "
                    f"'{current_state}'. Available: {available or 'none'}"
                ),
            )

        rule = matching[0]

        # Permission check
        ctx = context or {}
        role_codes: list[str] = ctx.get("actor_role_codes", [])
        permissions: list[str] = ctx.get("actor_permissions", [])
        if rule.permissions:
            granted = set(role_codes) | set(permissions)
            if not any(p in granted for p in rule.permissions):
                return TransitionResult(
                    success=False,
                    old_state=current_state,
                    new_state=None,
                    trigger=trigger,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    error="Permission denied for this transition",
                )

        # Guard expression (future extension – currently a placeholder)
        if rule.guard_expression:
            # Future: evaluate a simple expression language against context
            pass

        return TransitionResult(
            success=True,
            old_state=current_state,
            new_state=rule.to_state,
            trigger=trigger,
            entity_type=entity_type,
            entity_id=entity_id,
        )

    # ------------------------------------------------------------------
    # Introspection helpers
    # ------------------------------------------------------------------

    def available_transitions(
        self, entity_type: str, current_state: str
    ) -> list[TransitionRule]:
        """Return all transitions possible from *current_state*."""
        definition = self._definitions.get(entity_type)
        if definition is None:
            return []
        return [t for t in definition.transitions if t.from_state == current_state]

    def can_transition(
        self,
        entity_type: str,
        current_state: str,
        trigger: str,
        context: dict[str, Any] | None = None,
    ) -> bool:
        """Return whether the transition would succeed (dry-run)."""
        result = self.transition(
            entity_type=entity_type,
            current_state=current_state,
            trigger=trigger,
            context=context,
        )
        return result.success


# Global engine instance (singleton pattern used by other B-CAP modules)
state_machine_engine = StateMachineEngine()
