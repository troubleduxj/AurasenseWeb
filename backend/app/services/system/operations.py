from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.audit_log import SystemAuditLog
from app.models.system.config_entry import SystemConfigEntry
from app.models.system.user import SystemUser
from app.repositories.system import operations as operations_repository
from app.schemas.system.operations import (
    SystemAuditLogRead,
    SystemConfigCreate,
    SystemConfigRead,
    SystemConfigUpdate,
)
from app.schemas.system.public import PublicBrandingRead
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError

ALLOWED_CONFIG_VALUE_TYPES = {"string", "number", "boolean", "json"}


async def list_system_configs(
    session: AsyncSession,
    *,
    category: str | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
) -> list[SystemConfigRead]:
    rows = await operations_repository.list_config_entries(
        session,
        category=category,
        enabled=enabled,
        keyword=keyword,
    )
    return [SystemConfigRead.model_validate(row) for row in rows]


async def get_public_branding(session: AsyncSession) -> PublicBrandingRead:
    branding_entry = await operations_repository.get_config_by_key(session, "branding.settings")
    branding_payload: dict[str, Any] = {}
    if branding_entry and branding_entry.enabled and branding_entry.value.strip():
        try:
            parsed = json.loads(branding_entry.value)
            if isinstance(parsed, dict):
                branding_payload = parsed
        except json.JSONDecodeError:
            branding_payload = {}

    legacy_entry = await operations_repository.get_config_by_key(session, "system.title")
    legacy_title = (
        legacy_entry.value.strip()
        if legacy_entry and legacy_entry.enabled and legacy_entry.value.strip()
        else ""
    )
    system_title = str(branding_payload.get("system_title") or legacy_title or "AurasenseWeb").strip()
    system_subtitle = branding_payload.get("system_subtitle")
    logo_text = branding_payload.get("logo_text")

    return PublicBrandingRead(
        system_title=system_title,
        system_subtitle=str(system_subtitle).strip() if isinstance(system_subtitle, str) and system_subtitle.strip() else None,
        logo_text=str(logo_text).strip() if isinstance(logo_text, str) and logo_text.strip() else None,
    )


async def create_system_config(
    session: AsyncSession,
    payload: SystemConfigCreate,
    *,
    actor: SystemUser | None = None,
) -> SystemConfigRead:
    if await operations_repository.get_config_by_key(session, payload.key):
        raise SystemConflictError(f"Config key '{payload.key}' already exists")

    normalized_value = _normalize_config_value(payload.value_type, payload.value)
    entity = SystemConfigEntry(
        key=payload.key,
        name=payload.name,
        category=payload.category,
        value=normalized_value,
        value_type=payload.value_type,
        description=payload.description,
        sort=payload.sort,
        enabled=payload.enabled,
        is_system=payload.is_system,
        is_secret=payload.is_secret,
    )
    await operations_repository.add_config_entry(session, entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.config",
        action="create",
        target_type="system_config",
        target_id=str(entity.id),
        target_name=entity.key,
        message=f"Created system config '{entity.key}'.",
        detail={
            "category": entity.category,
            "value_type": entity.value_type,
            "enabled": entity.enabled,
            "is_secret": entity.is_secret,
        },
    )
    await session.commit()
    await session.refresh(entity)
    return SystemConfigRead.model_validate(entity)


async def update_system_config(
    session: AsyncSession,
    entry_id: UUID,
    payload: SystemConfigUpdate,
    *,
    actor: SystemUser | None = None,
) -> SystemConfigRead:
    entity = await operations_repository.get_config_entry(session, entry_id)
    if entity is None:
        raise SystemNotFoundError("System config not found")

    update_data = payload.model_dump(exclude_unset=True)
    next_value_type = update_data.get("value_type", entity.value_type)
    if "value" in update_data:
        update_data["value"] = _normalize_config_value(next_value_type, update_data["value"])
    elif "value_type" in update_data:
        update_data["value"] = _normalize_config_value(next_value_type, entity.value)

    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.config",
        action="update",
        target_type="system_config",
        target_id=str(entity.id),
        target_name=entity.key,
        message=f"Updated system config '{entity.key}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    await session.refresh(entity)
    return SystemConfigRead.model_validate(entity)


async def list_system_audit_logs(
    session: AsyncSession,
    *,
    module: str | None = None,
    action: str | None = None,
    status: str | None = None,
    actor: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    keyword: str | None = None,
    limit: int = 200,
) -> list[SystemAuditLogRead]:
    rows = await operations_repository.list_audit_logs(
        session,
        module=module,
        action=action,
        status=status,
        actor=actor,
        target_type=target_type,
        target_id=target_id,
        keyword=keyword,
        limit=max(1, min(limit, 500)),
    )
    return [SystemAuditLogRead.model_validate(row) for row in rows]


async def record_audit_log(
    session: AsyncSession,
    *,
    module: str,
    action: str,
    status: str = "success",
    actor: SystemUser | None = None,
    actor_username: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    target_name: str | None = None,
    ip_address: str | None = None,
    message: str | None = None,
    detail: dict[str, Any] | None = None,
) -> SystemAuditLog:
    entity = SystemAuditLog(
        actor_user_id=actor.id if actor else None,
        actor_username=actor.username if actor else actor_username,
        module=module,
        action=action,
        target_type=target_type,
        target_id=target_id,
        target_name=target_name,
        status=status,
        ip_address=ip_address,
        message=message,
        detail=detail or {},
    )
    return await operations_repository.add_audit_log(session, entity)


def _normalize_config_value(value_type: str, value: str) -> str:
    normalized_type = value_type.strip().lower()
    if normalized_type not in ALLOWED_CONFIG_VALUE_TYPES:
        raise SystemConflictError(
            f"Unsupported config value type '{value_type}'. Allowed: {', '.join(sorted(ALLOWED_CONFIG_VALUE_TYPES))}",
        )

    trimmed = value.strip()
    if normalized_type == "string":
        return value
    if normalized_type == "number":
        try:
            float(trimmed)
        except ValueError as error:
            raise SystemConflictError("Config value must be a valid number") from error
        return trimmed
    if normalized_type == "boolean":
        lowered = trimmed.lower()
        if lowered not in {"true", "false"}:
            raise SystemConflictError("Boolean config values must be 'true' or 'false'")
        return lowered

    try:
        json.loads(trimmed)
    except json.JSONDecodeError as error:
        raise SystemConflictError("JSON config values must be valid JSON") from error
    return trimmed
