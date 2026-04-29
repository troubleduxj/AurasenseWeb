"""Unit tests for the workflow / finite-state-machine engine."""

from __future__ import annotations

import pytest

from app.platform.workflow import (
    StateMachineEngine,
    TransitionRule,
    WorkflowDefinition,
)


@pytest.fixture
def engine() -> StateMachineEngine:
    return StateMachineEngine()


class TestWorkflowRegistration:
    def test_register_and_retrieve(self, engine: StateMachineEngine) -> None:
        definition = WorkflowDefinition(
            entity_type="repair_order",
            states=["draft", "pending", "approved"],
            transitions=[
                TransitionRule(
                    from_state="draft", to_state="pending", trigger="submit"
                ),
            ],
            default_state="draft",
        )
        engine.register(definition)
        assert engine.get_definition("repair_order") is definition

    def test_unregister(self, engine: StateMachineEngine) -> None:
        definition = WorkflowDefinition(
            entity_type="repair_order",
            states=["draft", "pending"],
            transitions=[
                TransitionRule(
                    from_state="draft", to_state="pending", trigger="submit"
                ),
            ],
            default_state="draft",
        )
        engine.register(definition)
        engine.unregister("repair_order")
        assert engine.get_definition("repair_order") is None

    def test_invalid_default_state_raises(self) -> None:
        with pytest.raises(ValueError, match="default_state"):
            WorkflowDefinition(
                entity_type="x",
                states=["a", "b"],
                transitions=[],
                default_state="c",
            )

    def test_invalid_transition_state_raises(self) -> None:
        with pytest.raises(ValueError, match="from_state"):
            WorkflowDefinition(
                entity_type="x",
                states=["a", "b"],
                transitions=[TransitionRule(from_state="z", to_state="a", trigger="t")],
                default_state="a",
            )


class TestWorkflowTransitions:
    def test_successful_transition(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending", "approved"],
                transitions=[
                    TransitionRule(
                        from_state="draft", to_state="pending", trigger="submit"
                    ),
                    TransitionRule(
                        from_state="pending",
                        to_state="approved",
                        trigger="approve",
                    ),
                ],
                default_state="draft",
            )
        )
        result = engine.transition(
            entity_type="order",
            current_state="draft",
            trigger="submit",
        )
        assert result.success is True
        assert result.old_state == "draft"
        assert result.new_state == "pending"

    def test_missing_definition(self, engine: StateMachineEngine) -> None:
        result = engine.transition(
            entity_type="unknown",
            current_state="draft",
            trigger="submit",
        )
        assert result.success is False
        assert result.error is not None
        assert "No workflow definition found" in result.error

    def test_invalid_current_state(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending"],
                transitions=[
                    TransitionRule(
                        from_state="draft", to_state="pending", trigger="submit"
                    )
                ],
                default_state="draft",
            )
        )
        result = engine.transition(
            entity_type="order",
            current_state="invalid",
            trigger="submit",
        )
        assert result.success is False
        assert result.error is not None
        assert "not a valid state" in result.error

    def test_invalid_trigger(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending"],
                transitions=[
                    TransitionRule(
                        from_state="draft", to_state="pending", trigger="submit"
                    )
                ],
                default_state="draft",
            )
        )
        result = engine.transition(
            entity_type="order",
            current_state="draft",
            trigger="reject",
        )
        assert result.success is False
        assert result.error is not None
        assert "No transition found" in result.error
        assert "submit" in result.error

    def test_permission_denied(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending"],
                transitions=[
                    TransitionRule(
                        from_state="draft",
                        to_state="pending",
                        trigger="submit",
                        permissions=["order:submit"],
                    )
                ],
                default_state="draft",
            )
        )
        result = engine.transition(
            entity_type="order",
            current_state="draft",
            trigger="submit",
            context={"actor_role_codes": ["other"]},
        )
        assert result.success is False
        assert result.error is not None
        assert "Permission denied" in result.error

    def test_permission_granted(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending"],
                transitions=[
                    TransitionRule(
                        from_state="draft",
                        to_state="pending",
                        trigger="submit",
                        permissions=["order:submit"],
                    )
                ],
                default_state="draft",
            )
        )
        result = engine.transition(
            entity_type="order",
            current_state="draft",
            trigger="submit",
            context={"actor_permissions": ["order:submit"]},
        )
        assert result.success is True
        assert result.new_state == "pending"


class TestWorkflowIntrospection:
    def test_available_transitions(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending", "rejected"],
                transitions=[
                    TransitionRule(
                        from_state="draft", to_state="pending", trigger="submit"
                    ),
                    TransitionRule(
                        from_state="draft", to_state="rejected", trigger="reject"
                    ),
                ],
                default_state="draft",
            )
        )
        rules = engine.available_transitions("order", "draft")
        triggers = {r.trigger for r in rules}
        assert triggers == {"submit", "reject"}

    def test_can_transition_dry_run(self, engine: StateMachineEngine) -> None:
        engine.register(
            WorkflowDefinition(
                entity_type="order",
                states=["draft", "pending"],
                transitions=[
                    TransitionRule(
                        from_state="draft", to_state="pending", trigger="submit"
                    )
                ],
                default_state="draft",
            )
        )
        assert engine.can_transition("order", "draft", "submit") is True
        assert engine.can_transition("order", "draft", "reject") is False
