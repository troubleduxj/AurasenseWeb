"""Workflow management endpoints.

Provides CRUD for workflow definitions and instance-level state transitions.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import ConflictError, UnprocessableEntityError
from app.core.security import get_current_user
from app.models.system.user import SystemUser
from app.models.system.workflow import (
    PlatformWorkflowDefinition,
    PlatformWorkflowHistory,
    PlatformWorkflowInstance,
)
from app.repositories.system.access import list_accessible_menus, list_roles_for_user
from app.platform.workflow import (
    StateMachineEngine,
    TransitionRule,
    WorkflowDefinition,
)
from app.schemas.system.workflow import (
    WorkflowAvailableTransition,
    WorkflowDefinitionCreate,
    WorkflowDefinitionRead,
    WorkflowDefinitionUpdate,
    WorkflowHistoryRead,
    WorkflowInstanceCreate,
    WorkflowInstanceRead,
    WorkflowTransitionPayload,
    WorkflowTransitionResult,
)

router = APIRouter(prefix="/system/workflows", tags=["system-workflows"])


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------


def _build_engine(definition: PlatformWorkflowDefinition) -> StateMachineEngine:
    engine = StateMachineEngine()
    transitions: list[TransitionRule] = []
    for t in definition.transitions:
        if not isinstance(t, dict):
            continue
        perms_raw = t.get("permissions")
        permissions: list[str] = (
            [str(p) for p in perms_raw] if isinstance(perms_raw, list) else []
        )
        guard = t.get("guard_expression")
        guard_expression: str | None = str(guard) if guard is not None else None
        transitions.append(
            TransitionRule(
                from_state=str(t.get("from_state", "")),
                to_state=str(t.get("to_state", "")),
                trigger=str(t.get("trigger", "")),
                permissions=permissions,
                guard_expression=guard_expression,
            )
        )
    engine.register(
        WorkflowDefinition(
            entity_type=definition.entity_type,
            states=list(definition.states),
            default_state=definition.default_state,
            transitions=transitions,
        )
    )
    return engine


async def _build_actor_context(
    session: AsyncSession,
    current_user: SystemUser,
) -> dict[str, list[str]]:
    roles = await list_roles_for_user(session, current_user.id)
    menus = await list_accessible_menus(session, current_user)
    return {
        "actor_role_codes": [role.code for role in roles if role.code],
        "actor_permissions": sorted(
            {
                menu.permission_code
                for menu in menus
                if menu.permission_code and menu.is_enabled
            }
        ),
    }


def _serialize_transition_payloads(
    transitions: list[Any],
) -> list[dict[str, object]]:
    return [
        t.model_dump(mode="json") if hasattr(t, "model_dump") else dict(t)
        for t in transitions
    ]


def _validate_workflow_definition_payload(
    *,
    name: str,
    description: str | None,
    entity_type: str,
    default_state: str,
    states: list[str],
    transitions: list[dict[str, object]],
    enabled: bool,
) -> None:
    try:
        WorkflowDefinitionCreate.model_validate(
            {
                "name": name,
                "description": description,
                "entity_type": entity_type,
                "default_state": default_state,
                "states": states,
                "transitions": transitions,
                "enabled": enabled,
            }
        )
    except Exception as exc:
        raise UnprocessableEntityError(str(exc)) from exc


# ------------------------------------------------------------------
# Workflow Definitions
# ------------------------------------------------------------------


@router.get("", response_model=list[WorkflowDefinitionRead])
async def list_workflow_definitions(
    session: AsyncSession = Depends(get_db_session),
) -> list[WorkflowDefinitionRead]:
    result = await session.execute(
        select(PlatformWorkflowDefinition).order_by(
            PlatformWorkflowDefinition.created_at.desc()
        )
    )
    items = result.scalars().all()
    return [WorkflowDefinitionRead.model_validate(i) for i in items]


@router.post(
    "", response_model=WorkflowDefinitionRead, status_code=status.HTTP_201_CREATED
)
async def create_workflow_definition(
    payload: WorkflowDefinitionCreate,
    session: AsyncSession = Depends(get_db_session),
) -> WorkflowDefinitionRead:
    transitions = _serialize_transition_payloads(payload.transitions)
    _validate_workflow_definition_payload(
        name=payload.name,
        description=payload.description,
        entity_type=payload.entity_type,
        default_state=payload.default_state,
        states=payload.states,
        transitions=transitions,
        enabled=payload.enabled,
    )
    item = PlatformWorkflowDefinition(
        name=payload.name,
        description=payload.description,
        entity_type=payload.entity_type,
        default_state=payload.default_state,
        states=payload.states,
        transitions=transitions,
        enabled=payload.enabled,
    )
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return WorkflowDefinitionRead.model_validate(item)


@router.get("/{definition_id}", response_model=WorkflowDefinitionRead)
async def get_workflow_definition(
    definition_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> WorkflowDefinitionRead:
    item = await session.get(PlatformWorkflowDefinition, definition_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workflow definition not found")
    return WorkflowDefinitionRead.model_validate(item)


@router.put("/{definition_id}", response_model=WorkflowDefinitionRead)
async def update_workflow_definition(
    definition_id: UUID,
    payload: WorkflowDefinitionUpdate,
    session: AsyncSession = Depends(get_db_session),
) -> WorkflowDefinitionRead:
    item = await session.get(PlatformWorkflowDefinition, definition_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workflow definition not found")

    updates: dict[str, Any] = payload.model_dump(exclude_unset=True)
    if "transitions" in updates:
        raw_transitions: list[Any] = updates["transitions"]
        updates["transitions"] = _serialize_transition_payloads(raw_transitions)

    merged = {
        "name": updates.get("name", item.name),
        "description": updates.get("description", item.description),
        "entity_type": item.entity_type,
        "default_state": updates.get("default_state", item.default_state),
        "states": updates.get("states", list(item.states)),
        "transitions": updates.get("transitions", list(item.transitions)),
        "enabled": updates.get("enabled", item.enabled),
    }
    _validate_workflow_definition_payload(**merged)

    for key, value in updates.items():
        setattr(item, key, value)

    await session.commit()
    await session.refresh(item)
    return WorkflowDefinitionRead.model_validate(item)


@router.delete("/{definition_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workflow_definition(
    definition_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> None:
    item = await session.get(PlatformWorkflowDefinition, definition_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workflow definition not found")

    instance_count = await session.scalar(
        select(func.count())
        .select_from(PlatformWorkflowInstance)
        .where(PlatformWorkflowInstance.definition_id == definition_id)
    )
    if instance_count:
        raise ConflictError(
            "Workflow definition has existing instances and cannot be deleted"
        )

    await session.delete(item)
    await session.commit()


# ------------------------------------------------------------------
# Workflow Instances
# ------------------------------------------------------------------


@router.get("/instances", response_model=list[WorkflowInstanceRead])
async def list_workflow_instances(
    entity_type: str | None = None,
    entity_id: str | None = None,
    session: AsyncSession = Depends(get_db_session),
) -> list[WorkflowInstanceRead]:
    stmt = select(PlatformWorkflowInstance).order_by(
        PlatformWorkflowInstance.created_at.desc()
    )
    if entity_type:
        stmt = stmt.where(PlatformWorkflowInstance.entity_type == entity_type)
    if entity_id:
        stmt = stmt.where(PlatformWorkflowInstance.entity_id == entity_id)
    result = await session.execute(stmt)
    items = result.scalars().all()
    return [WorkflowInstanceRead.model_validate(i) for i in items]


@router.post(
    "/instances",
    response_model=WorkflowInstanceRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_workflow_instance(
    payload: WorkflowInstanceCreate,
    session: AsyncSession = Depends(get_db_session),
) -> WorkflowInstanceRead:
    def_result = await session.execute(
        select(PlatformWorkflowDefinition).where(
            PlatformWorkflowDefinition.entity_type == payload.entity_type,
            PlatformWorkflowDefinition.enabled.is_(True),
        )
    )
    definition = def_result.scalar_one_or_none()
    if definition is None:
        raise HTTPException(
            status_code=404,
            detail=f"No enabled workflow definition for entity_type '{payload.entity_type}'",
        )

    initial_state = payload.initial_state or definition.default_state
    if initial_state not in definition.states:
        raise HTTPException(
            status_code=400,
            detail=f"Initial state '{initial_state}' not in allowed states",
        )

    instance = PlatformWorkflowInstance(
        definition_id=definition.id,
        entity_type=payload.entity_type,
        entity_id=payload.entity_id,
        current_state=initial_state,
        context=payload.context,
    )
    session.add(instance)
    await session.commit()
    await session.refresh(instance)
    return WorkflowInstanceRead.model_validate(instance)


@router.get("/instances/{instance_id}", response_model=WorkflowInstanceRead)
async def get_workflow_instance(
    instance_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> WorkflowInstanceRead:
    item = await session.get(PlatformWorkflowInstance, instance_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Workflow instance not found")
    return WorkflowInstanceRead.model_validate(item)


@router.post(
    "/instances/{instance_id}/transitions", response_model=WorkflowTransitionResult
)
async def transition_workflow_instance(
    instance_id: UUID,
    payload: WorkflowTransitionPayload,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> WorkflowTransitionResult:
    instance = await session.get(PlatformWorkflowInstance, instance_id)
    if instance is None:
        raise HTTPException(status_code=404, detail="Workflow instance not found")

    definition = await session.get(PlatformWorkflowDefinition, instance.definition_id)
    if definition is None or not definition.enabled:
        raise HTTPException(
            status_code=404, detail="Workflow definition not found or disabled"
        )

    engine = _build_engine(definition)

    ctx = await _build_actor_context(session, current_user)

    result = engine.transition(
        entity_type=definition.entity_type,
        current_state=instance.current_state,
        trigger=payload.trigger,
        entity_id=str(instance.entity_id),
        context=ctx,
    )

    if result.success:
        instance.current_state = result.new_state  # type: ignore[assignment]
        next_rules = engine.available_transitions(
            definition.entity_type,
            result.new_state or "",
        )
        instance.completed_at = None if next_rules else instance.updated_at
        await session.commit()
        await session.refresh(instance)

        history = PlatformWorkflowHistory(
            instance_id=instance.id,
            from_state=result.old_state or "",
            to_state=result.new_state or "",
            trigger=payload.trigger,
            actor_user_id=current_user.id,
            actor_username=current_user.username,
            reason=payload.reason,
        )
        session.add(history)
        await session.commit()

    return WorkflowTransitionResult(
        success=result.success,
        old_state=result.old_state,
        new_state=result.new_state,
        trigger=result.trigger,
        entity_type=result.entity_type,
        entity_id=result.entity_id,
        error=result.error,
    )


@router.get(
    "/instances/{instance_id}/available-transitions",
    response_model=list[WorkflowAvailableTransition],
)
async def list_available_transitions(
    instance_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> list[WorkflowAvailableTransition]:
    instance = await session.get(PlatformWorkflowInstance, instance_id)
    if instance is None:
        raise HTTPException(status_code=404, detail="Workflow instance not found")

    definition = await session.get(PlatformWorkflowDefinition, instance.definition_id)
    if definition is None:
        raise HTTPException(status_code=404, detail="Workflow definition not found")

    engine = _build_engine(definition)
    ctx = await _build_actor_context(session, current_user)
    rules = engine.available_transitions(definition.entity_type, instance.current_state)
    return [
        WorkflowAvailableTransition(
            from_state=r.from_state,
            to_state=r.to_state,
            trigger=r.trigger,
            permissions=r.permissions,
        )
        for r in rules
        if engine.can_transition(
            definition.entity_type,
            instance.current_state,
            r.trigger,
            context=ctx,
        )
    ]


@router.get(
    "/instances/{instance_id}/history", response_model=list[WorkflowHistoryRead]
)
async def list_instance_history(
    instance_id: UUID,
    session: AsyncSession = Depends(get_db_session),
) -> list[WorkflowHistoryRead]:
    result = await session.execute(
        select(PlatformWorkflowHistory)
        .where(PlatformWorkflowHistory.instance_id == instance_id)
        .order_by(PlatformWorkflowHistory.created_at.desc())
    )
    items = result.scalars().all()
    return [WorkflowHistoryRead.model_validate(i) for i in items]
