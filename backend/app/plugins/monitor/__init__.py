"""Monitor plugin – device monitoring domain.

This plugin provides:
* Device management (types, fields, instances)
* Datasource configuration
* Real-time telemetry & history
* Alarm rules & records
* Statistics & dashboard
"""

from typing import Any

from app.platform.admin import AdminConfig
from app.platform.admin.registry import AdminFieldConfig
from app.platform.plugin import Plugin
from fastapi import APIRouter

from app.api.v1.monitor.alarm_records import router as alarm_records_router
from app.api.v1.monitor.alarm_rules import router as alarm_rules_router
from app.api.v1.monitor.datasources import router as datasources_router
from app.api.v1.monitor.device_fields import router as device_fields_router
from app.api.v1.monitor.device_types import router as device_types_router
from app.api.v1.monitor.devices import router as devices_router
from app.api.v1.monitor.telemetry import router as telemetry_router
from app.core.config import settings


class MonitorPlugin(Plugin):
    name = "monitor"
    version = "0.1.0"
    description = "Device monitoring and alarm management"
    dependencies: list[str] = []
    migration_branch = "monitor"

    def register_routes(self, router: APIRouter) -> None:
        router.include_router(alarm_records_router)
        router.include_router(alarm_rules_router)
        router.include_router(datasources_router)
        router.include_router(device_fields_router)
        router.include_router(device_types_router)
        router.include_router(devices_router)
        router.include_router(telemetry_router)

    def register_permissions(self) -> list[str]:
        return [
            "monitor:dashboard:view",
            "monitor:realtime:view",
            "monitor:history:view",
            "monitor:device:list:view",
            "monitor:device:list:create",
            "monitor:device:list:update",
            "monitor:device:type:view",
            "monitor:device:type:create",
            "monitor:device:type:update",
            "monitor:device:field:view",
            "monitor:device:field:create",
            "monitor:device:field:update",
            "monitor:datasource:view",
            "monitor:datasource:create",
            "monitor:datasource:update",
            "monitor:alarm:monitoring:view",
            "monitor:alarm:rules:view",
            "monitor:alarm:rules:create",
            "monitor:alarm:rules:update",
            "monitor:alarm:records:view",
            "monitor:alarm:records:update",
            "monitor:statistics:view",
        ]

    def register_pages(self) -> list[dict[str, object]]:
        return [
            {
                "path": "dashboard",
                "name": "MonitorDashboard",
                "title_key": "monitor.pages.dashboard.title",
                "nav_title_key": "monitor.pages.dashboard.title",
                "nav_description_key": "monitor.pages.dashboard.description",
                "page_code": "DB",
                "permission_code": "monitor:dashboard:view",
                "section_title_key": "monitor.sections.dashboard.title",
                "section_description_key": "monitor.sections.dashboard.description",
                "section_path": "/monitor/dashboard",
                "nav_icon": "dashboard",
            },
            {
                "path": "realtime",
                "name": "RealtimeMonitor",
                "title_key": "monitor.pages.realtime.title",
                "nav_title_key": "monitor.pages.realtime.title",
                "nav_description_key": "monitor.pages.realtime.description",
                "page_code": "RT",
                "permission_code": "monitor:realtime:view",
                "section_title_key": "monitor.sections.monitoring.title",
                "section_description_key": "monitor.sections.monitoring.description",
                "section_path": "/monitor/realtime",
                "nav_icon": "pulse",
            },
            {
                "path": "history",
                "name": "MonitorHistory",
                "title_key": "monitor.pages.history.title",
                "nav_title_key": "monitor.pages.history.title",
                "nav_description_key": "monitor.pages.history.description",
                "page_code": "HI",
                "permission_code": "monitor:history:view",
                "section_title_key": "monitor.sections.monitoring.title",
                "section_description_key": "monitor.sections.monitoring.description",
                "section_path": "/monitor/realtime",
                "nav_icon": "history",
            },
            {
                "path": "device/list",
                "name": "DeviceList",
                "title_key": "monitor.pages.deviceList.title",
                "nav_title_key": "monitor.pages.deviceList.title",
                "nav_description_key": "monitor.pages.deviceList.description",
                "page_code": "DL",
                "permission_code": "monitor:device:list:view",
                "section_title_key": "monitor.sections.assets.title",
                "section_description_key": "monitor.sections.assets.description",
                "section_path": "/monitor/device/list",
                "nav_icon": "device",
            },
            {
                "path": "device/type",
                "name": "DeviceType",
                "title_key": "monitor.pages.deviceType.title",
                "nav_title_key": "monitor.pages.deviceType.title",
                "nav_description_key": "monitor.pages.deviceType.description",
                "page_code": "DT",
                "permission_code": "monitor:device:type:view",
                "section_title_key": "monitor.sections.assets.title",
                "section_description_key": "monitor.sections.assets.description",
                "section_path": "/monitor/device/list",
                "nav_icon": "layers",
            },
            {
                "path": "device/field",
                "name": "DeviceField",
                "title_key": "monitor.pages.deviceField.title",
                "nav_title_key": "monitor.pages.deviceField.title",
                "nav_description_key": "monitor.pages.deviceField.description",
                "page_code": "DF",
                "permission_code": "monitor:device:field:view",
                "section_title_key": "monitor.sections.assets.title",
                "section_description_key": "monitor.sections.assets.description",
                "section_path": "/monitor/device/list",
                "nav_icon": "field",
            },
            {
                "path": "datasource",
                "name": "Datasource",
                "title_key": "monitor.pages.datasource.title",
                "nav_title_key": "monitor.pages.datasource.title",
                "nav_description_key": "monitor.pages.datasource.description",
                "page_code": "DS",
                "permission_code": "monitor:datasource:view",
                "section_title_key": "monitor.sections.assets.title",
                "section_description_key": "monitor.sections.assets.description",
                "section_path": "/monitor/device/list",
                "nav_icon": "database",
            },
            {
                "path": "alarm/monitoring",
                "name": "AlarmMonitoring",
                "title_key": "monitor.pages.alarmMonitoring.title",
                "nav_title_key": "monitor.pages.alarmMonitoring.title",
                "nav_description_key": "monitor.pages.alarmMonitoring.description",
                "page_code": "AM",
                "permission_code": "monitor:alarm:monitoring:view",
                "section_title_key": "monitor.sections.monitoring.title",
                "section_description_key": "monitor.sections.monitoring.description",
                "section_path": "/monitor/realtime",
                "nav_icon": "alarm",
            },
            {
                "path": "alarm/rules",
                "name": "AlarmRules",
                "title_key": "monitor.pages.alarmRules.title",
                "nav_title_key": "monitor.pages.alarmRules.title",
                "nav_description_key": "monitor.pages.alarmRules.description",
                "page_code": "AR",
                "permission_code": "monitor:alarm:rules:view",
                "section_title_key": "monitor.sections.monitoring.title",
                "section_description_key": "monitor.sections.monitoring.description",
                "section_path": "/monitor/realtime",
                "nav_icon": "rule",
            },
            {
                "path": "alarm/records",
                "name": "AlarmRecords",
                "title_key": "monitor.pages.alarmRecords.title",
                "nav_title_key": "monitor.pages.alarmRecords.title",
                "nav_description_key": "monitor.pages.alarmRecords.description",
                "page_code": "AL",
                "permission_code": "monitor:alarm:records:view",
                "section_title_key": "monitor.sections.monitoring.title",
                "section_description_key": "monitor.sections.monitoring.description",
                "section_path": "/monitor/realtime",
                "nav_icon": "alarm",
            },
            {
                "path": "statistics",
                "name": "MonitorStatistics",
                "title_key": "monitor.pages.statistics.title",
                "nav_title_key": "monitor.pages.statistics.title",
                "nav_description_key": "monitor.pages.statistics.description",
                "page_code": "ST",
                "permission_code": "monitor:statistics:view",
                "section_title_key": "monitor.sections.statistics.title",
                "section_description_key": "monitor.sections.statistics.description",
                "section_path": "/monitor/statistics",
                "nav_icon": "chart",
            },
        ]

    def register_admin_configs(self) -> list[AdminConfig]:
        from app.models.monitor.device_type import DeviceType
        from app.models.monitor.datasource import Datasource

        return [
            AdminConfig(
                model=DeviceType,
                label="设备类型",
                icon="layers",
                description="统一维护设备类型模板，用于支撑设备建模、字段定义和治理配置。",
                list_fields=["id", "code", "name", "category", "enabled", "sort"],
                detail_fields=[
                    "id",
                    "code",
                    "name",
                    "category",
                    "description",
                    "enabled",
                    "sort",
                    "metadata_config",
                    "created_at",
                    "updated_at",
                ],
                form_fields=[
                    "code",
                    "name",
                    "category",
                    "description",
                    "enabled",
                    "sort",
                    "metadata_config",
                ],
                filter_fields=["category", "enabled"],
                search_fields=["code", "name"],
                sort_fields=["sort", "created_at", "name"],
                permissions=["view", "create", "update"],
                permission_view="monitor:device:type:view",
                permission_create="monitor:device:type:create",
                permission_update="monitor:device:type:update",
                importable=True,
                exportable=True,
                field_overrides={
                    "code": AdminFieldConfig(
                        name="code",
                        label="类型编码",
                        placeholder="例如 host_machine",
                    ),
                    "name": AdminFieldConfig(name="name", label="类型名称"),
                    "category": AdminFieldConfig(name="category", label="业务分类"),
                    "description": AdminFieldConfig(
                        name="description",
                        label="类型说明",
                        kind="text",
                    ),
                    "enabled": AdminFieldConfig(name="enabled", label="启用"),
                    "sort": AdminFieldConfig(name="sort", label="排序"),
                    "metadata_config": AdminFieldConfig(
                        name="metadata_config",
                        label="元数据配置",
                        kind="json",
                        help_text="使用 JSON 维护类型级扩展配置。",
                    ),
                },
            ),
            AdminConfig(
                model=Datasource,
                label="数据源",
                icon="database",
                description="统一维护监测平台的数据接入节点，包括协议类型、连接参数和轮询策略。",
                list_fields=["id", "code", "name", "type", "enabled"],
                detail_fields=[
                    "id",
                    "code",
                    "name",
                    "type",
                    "description",
                    "enabled",
                    "connection_config",
                    "polling_config",
                    "created_at",
                    "updated_at",
                ],
                form_fields=[
                    "code",
                    "name",
                    "type",
                    "description",
                    "enabled",
                    "connection_config",
                    "polling_config",
                ],
                filter_fields=["type", "enabled"],
                search_fields=["code", "name"],
                sort_fields=["created_at"],
                permissions=["view", "create", "update"],
                importable=True,
                exportable=True,
                field_overrides={
                    "code": AdminFieldConfig(name="code", label="编码"),
                    "name": AdminFieldConfig(name="name", label="名称"),
                    "type": AdminFieldConfig(name="type", label="协议类型"),
                    "description": AdminFieldConfig(
                        name="description",
                        label="说明",
                        kind="text",
                    ),
                    "enabled": AdminFieldConfig(name="enabled", label="启用"),
                    "connection_config": AdminFieldConfig(
                        name="connection_config",
                        label="连接配置",
                        kind="json",
                    ),
                    "polling_config": AdminFieldConfig(
                        name="polling_config",
                        label="轮询配置",
                        kind="json",
                    ),
                },
            ),
        ]

    async def seed_data(self, session: Any) -> None:
        from app.plugins.monitor.seed import ensure_monitor_seed
        from app.services.monitor.seed import (
            monitoring_demo_data_exists,
            seed_monitoring_demo_data,
        )

        await ensure_monitor_seed(session)
        if settings.monitor_seed_demo_data and not await monitoring_demo_data_exists(
            session
        ):
            await seed_monitoring_demo_data(session)


plugin = MonitorPlugin()
