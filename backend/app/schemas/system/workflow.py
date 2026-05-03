from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.schemas.base import SchemaBase


class WorkflowTransition(SchemaBase):
    from_state: str
    to_state: str
    trigger: str
    permissions: list[str] = Field(default_factory=list)
    guard_expression: str | None = None

    @field_validator("from_state", "to_state", "trigger", mode="before")
    @classmethod
    def _normalize_required_text(cls, value: object) -> str:
        normalized = str(value or "").strip()
        if not normalized:
            raise ValueError("This field is required")
        return normalized

    @field_validator("permissions", mode="before")
    @classmethod
    def _normalize_permissions(cls, value: object) -> list[str]:
        if value is None:
            return []
        if not isinstance(value, list):
            raise ValueError("Permissions must be a list")
        normalized = []
        seen: set[str] = set()
        for item in value:
            permission = str(item or "").strip()
            if permission and permission not in seen:
                seen.add(permission)
                normalized.append(permission)
        return normalized


class WorkflowDefinitionBase(SchemaBase):
    name: str
    description: str | None = None
    entity_type: str
    default_state: str
    states: list[str] = Field(default_factory=list)
    transitions: list[WorkflowTransition] = Field(default_factory=list)
    enabled: bool = True

    @field_validator("name", "entity_type", "default_state", mode="before")
    @classmethod
    def _normalize_text(cls, value: object) -> str:
        normalized = str(value or "").strip()
        if not normalized:
            raise ValueError("This field is required")
        return normalized

    @field_validator("states", mode="before")
    @classmethod
    def _normalize_states(cls, value: object) -> list[str]:
        if not isinstance(value, list):
            raise ValueError("States must be a list")
        normalized = []
        seen: set[str] = set()
        for item in value:
            state = str(item or "").strip()
            if state and state not in seen:
                seen.add(state)
                normalized.append(state)
        return normalized

    @model_validator(mode="after")
    def _validate_definition(self) -> "WorkflowDefinitionBase":
        if not self.states:
            raise ValueError("At least one state is required")
        if self.default_state not in self.states:
            raise ValueError("Default state must exist in states")
        for transition in self.transitions:
            if transition.from_state not in self.states:
                raise ValueError(
                    f"Transition from_state '{transition.from_state}' is not defined in states"
                )
            if transition.to_state not in self.states:
                raise ValueError(
                    f"Transition to_state '{transition.to_state}' is not defined in states"
                )
        return self


class WorkflowDefinitionCreate(WorkflowDefinitionBase):
    pass


class WorkflowDefinitionUpdate(SchemaBase):
    name: str | None = None
    description: str | None = None
    default_state: str | None = None
    states: list[str] | None = None
    transitions: list[WorkflowTransition] | None = None
    enabled: bool | None = None


class WorkflowDefinitionRead(WorkflowDefinitionBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


class WorkflowInstanceBase(SchemaBase):
    definition_id: UUID
    entity_type: str
    entity_id: str
    current_state: str
    context: dict[str, object] = Field(default_factory=dict)
    completed_at: datetime | None = None


class WorkflowInstanceCreate(SchemaBase):
    entity_type: str
    entity_id: str
    initial_state: str | None = None
    context: dict[str, object] = Field(default_factory=dict)


class WorkflowInstanceRead(WorkflowInstanceBase):
    id: UUID
    started_at: datetime
    created_at: datetime
    updated_at: datetime


class WorkflowTransitionPayload(SchemaBase):
    trigger: str
    reason: str | None = None


class WorkflowTransitionResult(SchemaBase):
    success: bool
    old_state: str | None
    new_state: str | None
    trigger: str
    entity_type: str
    entity_id: str | None = None
    error: str | None = None


class WorkflowHistoryRead(SchemaBase):
    id: UUID
    instance_id: UUID
    from_state: str
    to_state: str
    trigger: str
    actor_user_id: UUID | None = None
    actor_username: str | None = None
    reason: str | None = None
    created_at: datetime


class WorkflowAvailableTransition(SchemaBase):
    from_state: str
    to_state: str
    trigger: str
    permissions: list[str]
