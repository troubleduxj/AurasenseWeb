from __future__ import annotations

from collections import Counter
from datetime import datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.exc import DBAPIError, ProgrammingError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.device import Device
from app.models.monitor.enums import AlarmStatus, DeviceStatus
from app.models.system.api_key import PlatformApiKey
from app.models.system.audit_log import SystemAuditLog
from app.models.system.notification import PlatformNotification
from app.models.system.plugin_state import PlatformPluginState
from app.models.system.scheduled_job import PlatformScheduledJob
from app.models.system.session import SystemSession
from app.models.system.user import SystemUser
from app.models.system.workflow import (
    PlatformWorkflowDefinition,
    PlatformWorkflowInstance,
)
from app.platform.plugin_registry import registry
from app.platform.tasks import TaskStatus, task_queue
from app.repositories.system.access import list_accessible_menus

router = APIRouter(prefix="/system/workbench", tags=["system-workbench"])


async def _get_permissions(
    session: AsyncSession,
    current_user: SystemUser,
) -> set[str]:
    if current_user.is_superuser:
        return {"*"}

    menus = await list_accessible_menus(session, current_user)
    return {
        menu.permission_code
        for menu in menus
        if menu.permission_code and menu.is_enabled
    }


def _has_permission(permissions: set[str], permission_code: str) -> bool:
    return "*" in permissions or permission_code in permissions


def _build_recent_day_buckets(days: int = 7) -> tuple[datetime, list[tuple[str, str]]]:
    today = datetime.now(timezone.utc).date()
    bucket_days = [today - timedelta(days=offset) for offset in range(days - 1, -1, -1)]
    start_at = datetime.combine(bucket_days[0], time.min, tzinfo=timezone.utc)
    return start_at, [(day.isoformat(), day.strftime("%m/%d")) for day in bucket_days]


def _normalize_day_key(value: datetime | None) -> str | None:
    if value is None:
        return None

    if value.tzinfo is None:
        return value.date().isoformat()

    return value.astimezone(timezone.utc).date().isoformat()


def _is_high_priority(priority: str | None) -> bool:
    return (priority or "").lower() in {"high", "critical", "urgent"}


def _append_health_reason(
    reasons: list[dict[str, object]],
    code: str,
    count: int,
) -> None:
    reasons.append(
        {
            "code": code,
            "count": count,
        }
    )


def _resolve_notification_event_from_values(
    *,
    category: str | None,
    source_type: str | None,
    target_route: str | None,
    action_url: str | None,
    target_label: str | None,
    template_code: str | None,
) -> dict[str, str | None]:
    if category or source_type or target_route:
        return {
            "event_type": category or "notification",
            "source": source_type or "system_notification",
            "action_url": target_route or action_url or "/system/notification",
            "source_label": target_label or source_type or "通知中心",
        }

    template_code = (template_code or "").lower()

    if action_url:
        return {
            "event_type": "notification",
            "source": "in_app",
            "action_url": action_url,
            "source_label": "站内通知",
        }

    if "workflow" in template_code:
        return {
            "event_type": "workflow",
            "source": "workflow",
            "action_url": "/system/workflow",
            "source_label": "工作流",
        }

    if "plugin" in template_code:
        return {
            "event_type": "plugin",
            "source": "platform_plugin",
            "action_url": "/platform/plugin",
            "source_label": "插件治理",
        }

    if "task" in template_code:
        return {
            "event_type": "task",
            "source": "system_task",
            "action_url": "/system/task",
            "source_label": "任务中心",
        }

    if "api" in template_code or "key" in template_code:
        return {
            "event_type": "api_key",
            "source": "system_api_key",
            "action_url": "/system/api-key",
            "source_label": "API Key",
        }

    if "schedule" in template_code or "job" in template_code:
        return {
            "event_type": "scheduled_job",
            "source": "system_scheduled_job",
            "action_url": "/system/scheduled-job",
            "source_label": "调度任务",
        }

    if "session" in template_code or "auth" in template_code:
        return {
            "event_type": "security",
            "source": "system_security",
            "action_url": "/system/session",
            "source_label": "安全治理",
        }

    return {
        "event_type": "notification",
        "source": "system_notification",
        "action_url": "/system/notification",
        "source_label": "通知中心",
    }


def _resolve_notification_event(item: PlatformNotification) -> dict[str, str | None]:
    return _resolve_notification_event_from_values(
        category=item.category,
        source_type=item.source_type,
        target_route=item.target_route,
        action_url=item.action_url,
        target_label=item.target_label,
        template_code=item.template_code,
    )


async def _fetch_recent_notifications(
    session: AsyncSession,
    recipient_identifier: str,
) -> list[dict[str, object | None]]:
    legacy_stmt = (
        select(
            PlatformNotification.id.label("id"),
            PlatformNotification.title.label("title"),
            PlatformNotification.content.label("content"),
            PlatformNotification.priority.label("priority"),
            PlatformNotification.created_at.label("created_at"),
            PlatformNotification.template_code.label("template_code"),
            PlatformNotification.action_url.label("action_url"),
        )
        .where(PlatformNotification.recipient_identifier == recipient_identifier)
        .order_by(PlatformNotification.created_at.desc())
        .limit(4)
    )

    extended_stmt = legacy_stmt.add_columns(
        PlatformNotification.category.label("category"),
        PlatformNotification.source_type.label("source_type"),
        PlatformNotification.target_route.label("target_route"),
        PlatformNotification.target_label.label("target_label"),
    )

    try:
        result = await session.execute(extended_stmt)
        return [dict(row) for row in result.mappings().all()]
    except (ProgrammingError, DBAPIError):
        await session.rollback()
        result = await session.execute(legacy_stmt)
        return [dict(row) for row in result.mappings().all()]


@router.get("/overview")
async def get_workbench_overview(
    request: Request,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, object]:
    permissions = await _get_permissions(session, current_user)
    active_session_count = 0
    failed_login_count = 0
    revoked_session_count = 0
    high_priority_unread_count = 0
    expiring_api_key_count = 0
    scheduled_job_error_count = 0
    task_failed_count = 0

    unread_result = await session.execute(
        select(func.count())
        .select_from(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
            PlatformNotification.is_read.is_(False),
        )
    )
    unread_count = unread_result.scalar_one() or 0

    high_priority_unread_result = await session.execute(
        select(func.count())
        .select_from(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
            PlatformNotification.is_read.is_(False),
            PlatformNotification.priority.in_(["high", "critical", "urgent"]),
        )
    )
    high_priority_unread_count = high_priority_unread_result.scalar_one() or 0

    notifications = await _fetch_recent_notifications(session, str(current_user.id))

    sessions_summary: dict[str, int] | None = None
    if _has_permission(permissions, "system:session:view"):
        active_sessions_result = await session.execute(
            select(func.count())
            .select_from(SystemSession)
            .where(SystemSession.status == "active")
        )
        active_session_count = active_sessions_result.scalar_one() or 0
        sessions_summary = {
            "active_count": active_session_count,
        }

    audit_summary: dict[str, int] | None = None
    if _has_permission(permissions, "system:audit-log:view"):
        login_failed_result = await session.execute(
            select(func.count())
            .select_from(SystemAuditLog)
            .where(
                SystemAuditLog.module == "auth",
                SystemAuditLog.action == "login",
                SystemAuditLog.status == "failed",
            )
        )
        revoked_result = await session.execute(
            select(func.count())
            .select_from(SystemAuditLog)
            .where(
                SystemAuditLog.module == "system.session",
                SystemAuditLog.action == "revoke",
            )
        )
        failed_login_count = login_failed_result.scalar_one() or 0
        revoked_session_count = revoked_result.scalar_one() or 0
        audit_summary = {
            "failed_login_count": failed_login_count,
            "revoked_session_count": revoked_session_count,
        }

    plugins_summary: dict[str, object] | None = None
    plugin_anomaly_count = 0
    if _has_permission(permissions, "system:plugin:view"):
        try:
            states: dict[str, PlatformPluginState] = {}
            try:
                state_result = await session.execute(select(PlatformPluginState))
                states = {state.name: state for state in state_result.scalars().all()}
            except ProgrammingError:
                states = {}

            plugin_items: list[dict[str, object]] = []
            enabled_count = 0
            migrated_count = 0
            for plugin in registry.plugins:
                state = states.get(plugin.name)
                enabled = state.enabled if state else True
                migration_branch = getattr(plugin, "migration_branch", None)
                migration_version = state.migration_version if state else None
                if enabled:
                    enabled_count += 1
                if migration_branch:
                    migrated_count += 1
                if enabled and migration_branch and migration_version != plugin.version:
                    plugin_anomaly_count += 1
                plugin_items.append(
                    {
                        "name": plugin.name,
                        "version": plugin.version,
                        "description": plugin.description,
                        "enabled": enabled,
                        "migration_branch": migration_branch,
                        "migration_version": migration_version,
                        "dependency_count": len(plugin.dependencies),
                    }
                )

            plugins_summary = {
                "total_count": len(plugin_items),
                "enabled_count": enabled_count,
                "migrated_count": migrated_count,
                "top_items": plugin_items[:4],
            }
        except Exception:
            plugins_summary = None

    system_summary: dict[str, object] | None = None
    if (
        _has_permission(permissions, "system:view")
        or _has_permission(permissions, "system:task:view")
        or _has_permission(permissions, "system:api-key:view")
        or _has_permission(permissions, "system:scheduled-job:view")
        or _has_permission(permissions, "system:workflow:view")
    ):
        try:
            api_key_total = 0
            active_api_key_count = 0
            inactive_api_key_count = 0
            expiring_api_key_count = 0
            if _has_permission(permissions, "system:api-key:view"):
                api_key_result = await session.execute(select(PlatformApiKey))
                api_keys = api_key_result.scalars().all()
                now = datetime.now(timezone.utc)
                expiry_threshold = now + timedelta(days=7)
                api_key_total = len(api_keys)
                active_api_key_count = sum(1 for key in api_keys if key.active)
                inactive_api_key_count = api_key_total - active_api_key_count
                expiring_api_key_count = sum(
                    1
                    for key in api_keys
                    if key.active and key.expires_at and now <= key.expires_at <= expiry_threshold
                )

            scheduled_job_total = 0
            scheduled_job_enabled_count = 0
            scheduled_job_running_count = 0
            if _has_permission(permissions, "system:scheduled-job:view"):
                scheduled_job_result = await session.execute(select(PlatformScheduledJob))
                scheduled_jobs = scheduled_job_result.scalars().all()
                scheduled_job_total = len(scheduled_jobs)
                scheduled_job_enabled_count = sum(1 for job in scheduled_jobs if job.enabled)
                scheduled_job_error_count = sum(
                    1 for job in scheduled_jobs if (job.last_status or "").lower() == "failed"
                )
                scheduled_job_running_count = sum(
                    1 for job in scheduled_jobs if (job.last_status or "").lower() == "running"
                )

            workflow_definition_total = 0
            workflow_enabled_definition_count = 0
            workflow_instance_total = 0
            workflow_completed_instance_count = 0
            if _has_permission(permissions, "system:workflow:view"):
                workflow_definition_total = (
                    await session.scalar(select(func.count()).select_from(PlatformWorkflowDefinition))
                    or 0
                )
                workflow_enabled_definition_count = (
                    await session.scalar(
                        select(func.count())
                        .select_from(PlatformWorkflowDefinition)
                        .where(PlatformWorkflowDefinition.enabled.is_(True))
                    )
                    or 0
                )
                workflow_instance_total = (
                    await session.scalar(select(func.count()).select_from(PlatformWorkflowInstance))
                    or 0
                )
                workflow_completed_instance_count = (
                    await session.scalar(
                        select(func.count())
                        .select_from(PlatformWorkflowInstance)
                        .where(PlatformWorkflowInstance.completed_at.is_not(None))
                    )
                    or 0
                )

            task_total = 0
            task_pending_count = 0
            task_running_count = 0
            task_success_count = 0
            if _has_permission(permissions, "system:task:view"):
                task_records = await task_queue.list_tasks(limit=500)
                task_total = len(task_records)
                task_pending_count = sum(1 for record in task_records if record.status == TaskStatus.PENDING)
                task_running_count = sum(1 for record in task_records if record.status == TaskStatus.RUNNING)
                task_success_count = sum(1 for record in task_records if record.status == TaskStatus.SUCCESS)
                task_failed_count = sum(1 for record in task_records if record.status == TaskStatus.FAILED)

            system_summary = {
                "api_keys": {
                    "total_count": api_key_total,
                    "active_count": active_api_key_count,
                    "inactive_count": inactive_api_key_count,
                    "expiring_count": expiring_api_key_count,
                },
                "scheduled_jobs": {
                    "total_count": scheduled_job_total,
                    "enabled_count": scheduled_job_enabled_count,
                    "error_count": scheduled_job_error_count,
                    "running_count": scheduled_job_running_count,
                },
                "workflows": {
                    "definition_count": workflow_definition_total,
                    "enabled_definition_count": workflow_enabled_definition_count,
                    "instance_count": workflow_instance_total,
                    "completed_instance_count": workflow_completed_instance_count,
                },
                "tasks": {
                    "total_count": task_total,
                    "pending_count": task_pending_count,
                    "running_count": task_running_count,
                    "success_count": task_success_count,
                    "failed_count": task_failed_count,
                },
                "plugins": {
                    "anomaly_count": plugin_anomaly_count,
                },
            }
        except Exception:
            system_summary = None

    monitor_summary: dict[str, object] | None = None
    if _has_permission(permissions, "monitor:dashboard:view") or _has_permission(
        permissions, "monitor:realtime:view"
    ):
        try:
            trend_start_at, trend_day_buckets = _build_recent_day_buckets()
            device_total_result = await session.execute(select(func.count()).select_from(Device))
            status_breakdown_result = await session.execute(
                select(Device.status, func.count())
                .select_from(Device)
                .group_by(Device.status)
            )
            status_breakdown_map = {
                status.value: count
                for status, count in status_breakdown_result.all()
                if status is not None
            }

            online_result = status_breakdown_map.get(DeviceStatus.ONLINE.value, 0)
            warning_result = status_breakdown_map.get(DeviceStatus.WARNING.value, 0)
            alarm_result = status_breakdown_map.get(DeviceStatus.ALARM.value, 0)
            offline_result = status_breakdown_map.get(DeviceStatus.OFFLINE.value, 0)
            maintenance_result = status_breakdown_map.get(DeviceStatus.MAINTENANCE.value, 0)

            alarm_level_breakdown_result = await session.execute(
                select(AlarmRecord.level, func.count())
                .select_from(AlarmRecord)
                .group_by(AlarmRecord.level)
            )
            alarm_level_breakdown_map = {
                level.value: count
                for level, count in alarm_level_breakdown_result.all()
                if level is not None
            }
            active_alarm_result = await session.execute(
                select(func.count())
                .select_from(AlarmRecord)
                .where(AlarmRecord.status == AlarmStatus.ACTIVE)
            )
            alarm_trend_result = await session.execute(
                select(AlarmRecord.first_triggered_at, AlarmRecord.level)
                .where(AlarmRecord.first_triggered_at >= trend_start_at)
            )
            alarm_trend_counter: Counter[str] = Counter()
            recent_alarm_level_counter: Counter[str] = Counter()
            for first_triggered_at, level in alarm_trend_result.all():
                day_key = _normalize_day_key(first_triggered_at)
                if day_key:
                    alarm_trend_counter[day_key] += 1
                if level is not None:
                    recent_alarm_level_counter[level.value] += 1

            device_activity_result = await session.execute(
                select(Device.last_online_at).where(
                    Device.last_online_at.is_not(None),
                    Device.last_online_at >= trend_start_at,
                )
            )
            device_activity_counter: Counter[str] = Counter()
            for (last_online_at,) in device_activity_result.all():
                day_key = _normalize_day_key(last_online_at)
                if day_key:
                    device_activity_counter[day_key] += 1

            recent_alarm_result = await session.execute(
                select(AlarmRecord).order_by(AlarmRecord.first_triggered_at.desc()).limit(4)
            )
            recent_alarm_items = recent_alarm_result.scalars().all()
            recent_alarm_device_ids = list(
                {
                    alarm.device_id
                    for alarm in recent_alarm_items
                    if alarm.device_id is not None
                }
            )
            device_name_map: dict[str, str] = {}
            if recent_alarm_device_ids:
                device_name_result = await session.execute(
                    select(Device.id, Device.name).where(Device.id.in_(recent_alarm_device_ids))
                )
                device_name_map = {
                    str(device_id): name
                    for device_id, name in device_name_result.all()
                }

            monitor_summary = {
                "device_total": device_total_result.scalar_one() or 0,
                "online_count": online_result,
                "offline_count": offline_result,
                "maintenance_count": maintenance_result,
                "warning_count": warning_result,
                "alarm_count": alarm_result,
                "active_alarm_count": active_alarm_result.scalar_one() or 0,
                "status_breakdown": [
                    {"key": DeviceStatus.ONLINE.value, "count": online_result},
                    {"key": DeviceStatus.WARNING.value, "count": warning_result},
                    {"key": DeviceStatus.ALARM.value, "count": alarm_result},
                    {"key": DeviceStatus.OFFLINE.value, "count": offline_result},
                    {"key": DeviceStatus.MAINTENANCE.value, "count": maintenance_result},
                ],
                "alarm_level_breakdown": [
                    {
                        "key": "critical",
                        "count": alarm_level_breakdown_map.get("critical", 0),
                        "recent_count": recent_alarm_level_counter.get("critical", 0),
                    },
                    {
                        "key": "warning",
                        "count": alarm_level_breakdown_map.get("warning", 0),
                        "recent_count": recent_alarm_level_counter.get("warning", 0),
                    },
                    {
                        "key": "info",
                        "count": alarm_level_breakdown_map.get("info", 0),
                        "recent_count": recent_alarm_level_counter.get("info", 0),
                    },
                ],
                "device_activity_trend": [
                    {
                        "label": label,
                        "value": device_activity_counter.get(day_key, 0),
                    }
                    for day_key, label in trend_day_buckets
                ],
                "alarm_trend": [
                    {
                        "label": label,
                        "value": alarm_trend_counter.get(day_key, 0),
                    }
                    for day_key, label in trend_day_buckets
                ],
                "recent_alarms": [
                    {
                        "id": str(alarm.id),
                        "message": alarm.message,
                        "level": alarm.level.value,
                        "status": alarm.status.value,
                        "device_id": str(alarm.device_id),
                        "device_name": device_name_map.get(str(alarm.device_id)),
                        "first_triggered_at": alarm.first_triggered_at,
                    }
                    for alarm in recent_alarm_items
                ],
            }
        except Exception:
            monitor_summary = None

    base_url = str(request.base_url).rstrip("/")
    health_status = "healthy"
    health_reasons: list[dict[str, object]] = []
    if plugin_anomaly_count > 0:
        _append_health_reason(health_reasons, "plugin_anomaly", plugin_anomaly_count)
    if task_failed_count > 0:
        _append_health_reason(health_reasons, "failed_task", task_failed_count)
    if scheduled_job_error_count > 0:
        _append_health_reason(health_reasons, "scheduled_job_error", scheduled_job_error_count)
    if expiring_api_key_count > 0:
        _append_health_reason(health_reasons, "expiring_api_key", expiring_api_key_count)
    if high_priority_unread_count > 0:
        _append_health_reason(health_reasons, "high_priority_notification", high_priority_unread_count)
    if failed_login_count >= 3:
        _append_health_reason(health_reasons, "failed_login", failed_login_count)

    if (
        plugin_anomaly_count >= 3
        or task_failed_count >= 5
        or scheduled_job_error_count >= 3
        or high_priority_unread_count >= 5
        or failed_login_count >= 10
    ):
        health_status = "unhealthy"
    elif health_reasons:
        health_status = "degraded"

    return {
        "health": {
            "status": health_status,
            "metrics_url": f"{base_url}/api/v1/metrics",
            "issue_count": len(health_reasons),
            "reasons": health_reasons,
            "signals": {
                "plugin_anomaly_count": plugin_anomaly_count,
                "failed_task_count": task_failed_count,
                "scheduled_job_error_count": scheduled_job_error_count,
                "high_priority_notification_count": high_priority_unread_count,
                "expiring_api_key_count": expiring_api_key_count,
                "failed_login_count": failed_login_count,
            },
        },
        "notifications": {
            "unread_count": unread_count,
            "high_priority_unread_count": high_priority_unread_count,
            "recent": [
                {
                    "id": str(item["id"]),
                    "title": item["title"],
                    "content": item["content"],
                    "priority": item["priority"],
                    "created_at": item["created_at"],
                }
                | _resolve_notification_event_from_values(
                    category=item.get("category"),
                    source_type=item.get("source_type"),
                    target_route=item.get("target_route"),
                    action_url=item.get("action_url"),
                    target_label=item.get("target_label"),
                    template_code=item.get("template_code"),
                )
                for item in notifications
            ],
        },
        "sessions": sessions_summary,
        "audit": audit_summary,
        "plugins": plugins_summary,
        "system": system_summary,
        "monitor": monitor_summary,
    }
