from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.notification import (
    PlatformNotificationChannelConfig,
    PlatformNotificationDeliveryLog,
)
from app.models.system.user import SystemUser
from app.platform.notifications import (
    EmailChannel,
    NotificationContent,
    WebhookChannel,
)
from app.schemas.system.notification import (
    NotificationChannelConfigCreate,
    NotificationChannelConfigRead,
    NotificationChannelConfigUpdate,
    NotificationChannelTestRequest,
    NotificationChannelTestResponse,
    NotificationDeliveryLogRead,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.operations import record_audit_log

SENSITIVE_CONFIG_FIELDS = {"password", "webhook_url", "secret", "access_token"}


def _normalize_channel_type(channel_type: str) -> str:
    normalized = channel_type.strip().lower()
    if normalized not in {"email", "webhook", "dingtalk", "wecom"}:
        raise SystemConflictError("Unsupported notification channel type")
    return normalized


def _mask_value(value: object) -> str:
    text = str(value or "")
    if not text:
        return ""
    if len(text) <= 8:
        return "*" * len(text)
    return f"{text[:4]}{'*' * max(4, len(text) - 8)}{text[-4:]}"


def _sanitize_channel_config(config_json: dict[str, object]) -> dict[str, object]:
    sanitized: dict[str, object] = {}
    for key, value in config_json.items():
        if key in SENSITIVE_CONFIG_FIELDS and value not in (None, ""):
            sanitized[key] = _mask_value(value)
            continue
        sanitized[key] = value
    return sanitized


def _to_channel_read_model(entity: PlatformNotificationChannelConfig) -> NotificationChannelConfigRead:
    payload = NotificationChannelConfigRead.model_validate(entity).model_dump()
    payload["config_json"] = _sanitize_channel_config(entity.config_json or {})
    return NotificationChannelConfigRead.model_validate(payload)


def _merge_channel_config(
    existing_config: dict[str, object],
    new_config: dict[str, object] | None,
) -> dict[str, object] | None:
    if new_config is None:
        return None

    merged = dict(existing_config or {})
    for key, value in new_config.items():
        if key in SENSITIVE_CONFIG_FIELDS and value in ("", None):
            continue
        merged[key] = value
    return merged


async def list_notification_channel_configs(
    session: AsyncSession,
    *,
    keyword: str | None = None,
    enabled: bool | None = None,
) -> list[NotificationChannelConfigRead]:
    statement = select(PlatformNotificationChannelConfig)
    if enabled is not None:
        statement = statement.where(PlatformNotificationChannelConfig.enabled == enabled)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                PlatformNotificationChannelConfig.code.ilike(pattern),
                PlatformNotificationChannelConfig.name.ilike(pattern),
                PlatformNotificationChannelConfig.description.ilike(pattern),
            )
        )
    statement = statement.order_by(
        PlatformNotificationChannelConfig.channel_type.asc(),
        PlatformNotificationChannelConfig.name.asc(),
    )
    rows = (await session.scalars(statement)).all()
    return [_to_channel_read_model(row) for row in rows]


async def create_notification_channel_config(
    session: AsyncSession,
    payload: NotificationChannelConfigCreate,
    *,
    actor: SystemUser | None = None,
) -> NotificationChannelConfigRead:
    existing = await session.scalar(
        select(PlatformNotificationChannelConfig).where(
            PlatformNotificationChannelConfig.code == payload.code.strip()
        )
    )
    if existing is not None:
        raise SystemConflictError(f"Notification channel code '{payload.code}' already exists")

    entity = PlatformNotificationChannelConfig(
        code=payload.code.strip(),
        name=payload.name.strip(),
        channel_type=_normalize_channel_type(payload.channel_type),
        enabled=payload.enabled,
        is_system=payload.is_system,
        config_json=payload.config_json,
        description=payload.description.strip() if isinstance(payload.description, str) and payload.description.strip() else None,
    )
    session.add(entity)
    await record_audit_log(
        session,
        actor=actor,
        module="system.notification_channel",
        action="create",
        target_type="notification_channel",
        target_name=entity.code,
        message=f"Created notification channel '{entity.code}'.",
        detail={"channel_type": entity.channel_type, "enabled": entity.enabled},
    )
    await session.commit()
    await session.refresh(entity)
    return _to_channel_read_model(entity)


async def update_notification_channel_config(
    session: AsyncSession,
    channel_id: UUID,
    payload: NotificationChannelConfigUpdate,
    *,
    actor: SystemUser | None = None,
) -> NotificationChannelConfigRead:
    entity = await session.get(PlatformNotificationChannelConfig, channel_id)
    if entity is None:
        raise SystemNotFoundError("Notification channel not found")

    update_data = payload.model_dump(exclude_unset=True)
    if "name" in update_data and isinstance(update_data["name"], str):
        update_data["name"] = update_data["name"].strip()
    if "description" in update_data and isinstance(update_data["description"], str):
        update_data["description"] = update_data["description"].strip() or None
    if "config_json" in update_data:
        update_data["config_json"] = _merge_channel_config(
            entity.config_json or {},
            update_data["config_json"],
        )

    for field, value in update_data.items():
        setattr(entity, field, value)

    await record_audit_log(
        session,
        actor=actor,
        module="system.notification_channel",
        action="update",
        target_type="notification_channel",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Updated notification channel '{entity.code}'.",
        detail={"updated_fields": sorted(update_data.keys())},
    )
    await session.commit()
    await session.refresh(entity)
    return _to_channel_read_model(entity)


async def delete_notification_channel_config(
    session: AsyncSession,
    channel_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> None:
    entity = await session.get(PlatformNotificationChannelConfig, channel_id)
    if entity is None:
        raise SystemNotFoundError("Notification channel not found")
    if entity.is_system:
        raise SystemConflictError("System notification channel cannot be deleted")

    await record_audit_log(
        session,
        actor=actor,
        module="system.notification_channel",
        action="delete",
        target_type="notification_channel",
        target_id=str(entity.id),
        target_name=entity.code,
        message=f"Deleted notification channel '{entity.code}'.",
        detail={"channel_type": entity.channel_type},
    )
    await session.delete(entity)
    await session.commit()


async def list_notification_delivery_logs(
    session: AsyncSession,
    *,
    keyword: str | None = None,
    channel_type: str | None = None,
    status: str | None = None,
    limit: int = 50,
) -> list[NotificationDeliveryLogRead]:
    statement = select(PlatformNotificationDeliveryLog).limit(limit)
    if channel_type:
        statement = statement.where(PlatformNotificationDeliveryLog.channel_type == channel_type)
    if status:
        statement = statement.where(PlatformNotificationDeliveryLog.status == status)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                PlatformNotificationDeliveryLog.recipient.ilike(pattern),
                PlatformNotificationDeliveryLog.title.ilike(pattern),
                PlatformNotificationDeliveryLog.content.ilike(pattern),
                PlatformNotificationDeliveryLog.error_message.ilike(pattern),
            )
        )
    statement = statement.order_by(PlatformNotificationDeliveryLog.created_at.desc())
    rows = (await session.scalars(statement)).all()
    return [NotificationDeliveryLogRead.model_validate(row) for row in rows]


async def test_notification_channel(
    session: AsyncSession,
    channel_id: UUID,
    payload: NotificationChannelTestRequest,
    *,
    actor: SystemUser | None = None,
) -> NotificationChannelTestResponse:
    channel = await session.get(PlatformNotificationChannelConfig, channel_id)
    if channel is None:
        raise SystemNotFoundError("Notification channel not found")

    content = NotificationContent(
        title=payload.title or "渠道测试通知",
        body=payload.content,
    )
    delivery_log = PlatformNotificationDeliveryLog(
        channel_config_id=channel.id,
        channel_type=channel.channel_type,
        recipient=payload.recipient.strip(),
        status="pending",
        title=content.title,
        content=content.body,
        meta={"test": True, "channel_code": channel.code},
    )
    session.add(delivery_log)
    await session.flush()

    channel_runtime = _build_channel_runtime(channel.channel_type, channel.config_json)

    try:
        await channel_runtime.send(payload.recipient.strip(), content)
        delivery_log.status = "success"
        delivery_log.sent_at = datetime.now(timezone.utc)
        message = "测试发送成功"
    except Exception as error:  # noqa: BLE001
        delivery_log.status = "failed"
        delivery_log.error_message = str(error)
        delivery_log.retry_count += 1
        message = f"测试发送失败: {error}"

    await record_audit_log(
        session,
        actor=actor,
        module="system.notification_channel",
        action="test",
        target_type="notification_channel",
        target_id=str(channel.id),
        target_name=channel.code,
        message=f"Tested notification channel '{channel.code}'.",
        detail={"recipient": payload.recipient, "status": delivery_log.status},
    )
    await session.commit()
    return NotificationChannelTestResponse(success=delivery_log.status == "success", message=message)


async def retry_notification_delivery(
    session: AsyncSession,
    delivery_id: UUID,
    *,
    actor: SystemUser | None = None,
) -> NotificationDeliveryLogRead:
    delivery_log = await session.get(PlatformNotificationDeliveryLog, delivery_id)
    if delivery_log is None:
        raise SystemNotFoundError("Notification delivery log not found")
    if delivery_log.channel_config_id is None:
        raise SystemConflictError("Delivery log has no bound channel configuration")

    channel = await session.get(PlatformNotificationChannelConfig, delivery_log.channel_config_id)
    if channel is None:
        raise SystemNotFoundError("Notification channel not found")

    content = NotificationContent(
        title=delivery_log.title or "系统通知",
        body=delivery_log.content,
    )
    channel_runtime = _build_channel_runtime(channel.channel_type, channel.config_json)

    try:
        await channel_runtime.send(delivery_log.recipient, content)
        delivery_log.status = "success"
        delivery_log.error_message = None
        delivery_log.sent_at = datetime.now(timezone.utc)
    except Exception as error:  # noqa: BLE001
        delivery_log.status = "failed"
        delivery_log.error_message = str(error)
    finally:
        delivery_log.retry_count += 1

    await record_audit_log(
        session,
        actor=actor,
        module="system.notification_delivery",
        action="retry",
        target_type="notification_delivery",
        target_id=str(delivery_log.id),
        target_name=delivery_log.recipient,
        message="Retried notification delivery.",
        detail={"status": delivery_log.status, "channel_type": delivery_log.channel_type},
    )
    await session.commit()
    await session.refresh(delivery_log)
    return NotificationDeliveryLogRead.model_validate(delivery_log)


def _build_channel_runtime(channel_type: str, config_json: dict[str, object]):
    if channel_type == "email":
        return EmailChannel(config_json)
    runtime_config = dict(config_json)
    if channel_type in {"dingtalk", "wecom"}:
        runtime_config["provider"] = channel_type
    return WebhookChannel(runtime_config)
