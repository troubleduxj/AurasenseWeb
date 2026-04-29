from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import NotFoundError
from app.core.security import require_permission
from app.schemas.monitor.alarm_rule import (
    AlarmRuleCreate,
    AlarmRuleRead,
    AlarmRuleUpdate,
)
from app.services.monitor.catalog import get_alarm_rule, list_alarm_rules
from app.services.monitor.management import (
    create_alarm_rule,
    rollback_on_integrity_error,
    update_alarm_rule,
)

router = APIRouter(prefix="/alarm-rules", tags=["alarm-rules"])


@router.get("", response_model=list[AlarmRuleRead])
async def list_alarm_rules_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:rules:view")),
) -> list[AlarmRuleRead]:
    return await list_alarm_rules(session)


@router.get("/{rule_id}", response_model=AlarmRuleRead)
async def get_alarm_rule_endpoint(
    rule_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:rules:view")),
) -> AlarmRuleRead:
    rule = await get_alarm_rule(session, rule_id)
    if rule is None:
        raise NotFoundError("Alarm rule not found")
    return rule


@router.post("", response_model=AlarmRuleRead, status_code=status.HTTP_201_CREATED)
async def create_alarm_rule_endpoint(
    payload: AlarmRuleCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:rules:create")),
) -> AlarmRuleRead:
    try:
        return await create_alarm_rule(session, payload)
    except IntegrityError as error:
        await rollback_on_integrity_error(session, error)
        raise


@router.put("/{rule_id}", response_model=AlarmRuleRead)
async def update_alarm_rule_endpoint(
    rule_id: UUID,
    payload: AlarmRuleUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:alarm:rules:update")),
) -> AlarmRuleRead:
    return await update_alarm_rule(session, rule_id, payload)
