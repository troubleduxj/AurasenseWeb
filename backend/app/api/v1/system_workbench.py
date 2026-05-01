from __future__ import annotations

from collections import Counter
from datetime import datetime, time, timedelta, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import func, select
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.device import Device
from app.models.monitor.enums import AlarmStatus, DeviceStatus
from app.models.system.audit_log import SystemAuditLog
from app.models.system.notification import PlatformNotification
from app.models.system.plugin_state import PlatformPluginState
from app.models.system.session import SystemSession
from app.models.system.user import SystemUser
from app.platform.plugin_registry import registry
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


@router.get("/overview")
async def get_workbench_overview(
    request: Request,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, object]:
    permissions = await _get_permissions(session, current_user)

    unread_result = await session.execute(
        select(func.count())
        .select_from(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
            PlatformNotification.is_read.is_(False),
        )
    )
    unread_count = unread_result.scalar_one() or 0

    notifications_result = await session.execute(
        select(PlatformNotification)
        .where(PlatformNotification.recipient_identifier == str(current_user.id))
        .order_by(PlatformNotification.created_at.desc())
        .limit(4)
    )
    notifications = notifications_result.scalars().all()

    sessions_summary: dict[str, int] | None = None
    if _has_permission(permissions, "system:session:view"):
        active_sessions_result = await session.execute(
            select(func.count())
            .select_from(SystemSession)
            .where(SystemSession.status == "active")
        )
        sessions_summary = {
            "active_count": active_sessions_result.scalar_one() or 0,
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
        audit_summary = {
            "failed_login_count": login_failed_result.scalar_one() or 0,
            "revoked_session_count": revoked_result.scalar_one() or 0,
        }

    plugins_summary: dict[str, object] | None = None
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
                if enabled:
                    enabled_count += 1
                if migration_branch:
                    migrated_count += 1
                plugin_items.append(
                    {
                        "name": plugin.name,
                        "version": plugin.version,
                        "description": plugin.description,
                        "enabled": enabled,
                        "migration_branch": migration_branch,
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
    return {
        "health": {
            "status": "healthy",
            "metrics_url": f"{base_url}/api/v1/metrics",
        },
        "notifications": {
            "unread_count": unread_count,
            "recent": [
                {
                    "id": str(item.id),
                    "title": item.title,
                    "content": item.content,
                    "priority": item.priority,
                    "created_at": item.created_at,
                }
                for item in notifications
            ],
        },
        "sessions": sessions_summary,
        "audit": audit_summary,
        "plugins": plugins_summary,
        "monitor": monitor_summary,
    }
