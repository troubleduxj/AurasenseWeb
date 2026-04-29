from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class WorkflowTransition(SchemaBase):
    from_state: str
    to_state: str
    trigger: str
    permissions: list[str] = Field(default_factory=list)
    guard_expression: str | None = None


class WorkflowDefinitionBase(SchemaBase):
    name: str
    description: str | None = None
    entity_type: str
    default_state: str
    states: list[str] = Field(default_factory=list)
    transitions: list[WorkflowTransition] = Field(default_factory=list)
    enabled: bool = True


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
