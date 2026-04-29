"""Workflow definition and instance models for state machine engine."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import JSON, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class PlatformWorkflowDefinition(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A persisted finite-state-machine definition."""

    __tablename__ = "platform_workflow_definitions"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, unique=True)
    default_state: Mapped[str] = mapped_column(String(32), nullable=False)
    states: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    transitions: Mapped[list[dict[str, object]]] = mapped_column(
        JSON, nullable=False, default=list
    )
    enabled: Mapped[bool] = mapped_column(default=True, nullable=False)


class PlatformWorkflowInstance(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A running workflow instance bound to a business object."""

    __tablename__ = "platform_workflow_instances"

    definition_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    current_state: Mapped[str] = mapped_column(String(32), nullable=False)
    context: Mapped[dict[str, object]] = mapped_column(
        JSON, nullable=False, default=dict
    )
    started_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)


class PlatformWorkflowHistory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Audit trail of state transitions."""

    __tablename__ = "platform_workflow_histories"

    instance_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    from_state: Mapped[str] = mapped_column(String(32), nullable=False)
    to_state: Mapped[str] = mapped_column(String(32), nullable=False)
    trigger: Mapped[str] = mapped_column(String(64), nullable=False)
    actor_user_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)
    actor_username: Mapped[str | None] = mapped_column(String(128), nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
