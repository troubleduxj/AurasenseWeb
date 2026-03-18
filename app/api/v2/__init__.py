"""
API v2 路由模块
提供新版本的API接口
"""

from fastapi import APIRouter

# 创建v2版本的路由器（不需要前缀，因为在主路由中已经添加了/v2前缀）
v2_router = APIRouter()

# 导入v2版本的子路由
from .base import router as base_router
from .auth import router as auth_router
from .users import router as users_router
from .roles import router as roles_router
from .menus import router as menus_router
from .departments import router as departments_router
from .devices import router as devices_router
from .device_maintenance import router as device_maintenance_router
from .device_repair_records import router as device_repair_records_router
from .device_process import router as device_process_router
from .device_field_config import router as device_field_config_router
from .device_fields import router as device_fields_router  # 设备字段动态参数展示
from .tdengine_fields import router as tdengine_fields_router  # TDengine 字段提取
from .health import router as health_router
from .docs import router as docs_router

# 导入新增的系统管理模块路由
from .apis import router as apis_router
from .api_groups import router as api_groups_router
from .api_classification import router as api_classification_router
from .audit_logs import router as audit_logs_router
from .dict_types import router as dict_types_router
from .dict_data import router as dict_data_router
from .system_params import router as system_params_router
from .avatar import router as avatar_router
from .alarms import router as alarms_router
from .init_button_permissions import router as init_button_permissions_router
from .mock_data import router as mock_data_router

# ⭐ 导入元数据管理模块路由（新增）
from .metadata import router as metadata_router
from .metadata_sync import router as metadata_sync_router  # 元数据同步路由

# ⭐ 导入动态模型模块路由（Phase 2 新增）
from .dynamic_models import router as dynamic_models_router

# ⭐ 导入数据查询模块路由（Phase 2 新增）
from .data_query import router as data_query_router

# ⭐ 导入系统健康检查路由
from .system_health import router as system_health_router

# 注册基础模块路由
v2_router.include_router(base_router, prefix="/base", tags=["基础功能 v2"])
v2_router.include_router(auth_router, prefix="/auth", tags=["认证管理 v2"])
v2_router.include_router(avatar_router, prefix="/avatar", tags=["头像生成 v2"])

# 注册系统管理模块路由
v2_router.include_router(users_router, prefix="/users", tags=["用户管理 v2"])
v2_router.include_router(roles_router, prefix="/roles", tags=["角色管理 v2"])
v2_router.include_router(menus_router, prefix="/menus", tags=["菜单管理 v2"])
v2_router.include_router(departments_router, prefix="/departments", tags=["部门管理 v2"])

# 注册新增的系统管理模块路由
v2_router.include_router(apis_router, prefix="/apis", tags=["API管理 v2"])
v2_router.include_router(api_groups_router, prefix="/api-groups", tags=["API分组管理 v2"])
v2_router.include_router(api_classification_router, prefix="/api-classification", tags=["API分类优化 v2"])
v2_router.include_router(audit_logs_router, prefix="/audit-logs", tags=["审计日志 v2"])
v2_router.include_router(dict_types_router, prefix="/dict-types", tags=["字典类型管理 v2"])
v2_router.include_router(dict_data_router, prefix="/dict-data", tags=["字典数据管理 v2"])
v2_router.include_router(system_params_router, prefix="/system-params", tags=["系统参数管理 v2"])
v2_router.include_router(system_params_router, prefix="/system/config", tags=["系统配置管理 v2"])

# 注册设备管理模块路由
v2_router.include_router(devices_router, prefix="/devices", tags=["设备管理 v2"])
v2_router.include_router(device_maintenance_router, prefix="/device", tags=["设备维护管理 v2"])
v2_router.include_router(device_repair_records_router, prefix="/device/maintenance", tags=["设备维修记录管理 v2"])
v2_router.include_router(device_field_config_router, prefix="/device/config", tags=["设备字段配置管理 v2"])
v2_router.include_router(device_fields_router, tags=["设备字段动态参数展示 v2"])
v2_router.include_router(tdengine_fields_router, tags=["TDengine字段提取 v2"])
v2_router.include_router(device_process_router, prefix="/devices", tags=["设备工艺管理 v2"])

# 注册报警管理模块路由
v2_router.include_router(alarms_router, prefix="/alarms", tags=["报警管理 v2"])

# 注册报警规则管理模块路由
from .alarm_rules import router as alarm_rules_router

v2_router.include_router(alarm_rules_router, prefix="/alarm-rules", tags=["报警规则管理 v2"])

# 注册报警记录管理模块路由
from .alarm_records import router as alarm_records_router

v2_router.include_router(alarm_records_router, prefix="/alarm-records", tags=["报警记录管理 v2"])

# 注册报警监控模块路由
from .alarm_monitoring import router as alarm_monitoring_router

v2_router.include_router(alarm_monitoring_router, prefix="/alarm-monitoring", tags=["报警监控 v2"])

# 注册报警WebSocket路由
from .alarm_websocket import router as alarm_websocket_router

v2_router.include_router(alarm_websocket_router, prefix="/alarm-ws", tags=["报警WebSocket v2"])

# 注册通知管理模块路由
from .notifications import router as notifications_router

v2_router.include_router(notifications_router, prefix="/notifications", tags=["通知管理 v2"])

# 注册用户通知路由
from .user_notifications import router as user_notifications_router

v2_router.include_router(user_notifications_router, prefix="/user/notifications", tags=["用户通知 v2"])

# 注册邮件服务器配置路由
from .email_server import router as email_server_router

v2_router.include_router(email_server_router, prefix="/email-servers", tags=["邮件服务器配置 v2"])

# 注册邮件模板路由
from .email_template import router as email_template_router

v2_router.include_router(email_template_router, prefix="/email-templates", tags=["邮件模板 v2"])

# 注册通知发送配置路由
from .notification_config import router as notification_config_router

v2_router.include_router(notification_config_router, prefix="/notification-configs", tags=["通知发送配置 v2"])

# ⭐ 注册元数据管理模块路由（新增）
v2_router.include_router(metadata_router, tags=["元数据管理 v2"])
v2_router.include_router(metadata_sync_router, tags=["元数据同步 v2"])

# ⭐ 注册动态模型模块路由（Phase 2 新增）
v2_router.include_router(dynamic_models_router, tags=["动态模型 v2"])

# ⭐ 注册数据查询模块路由（Phase 2 新增）
v2_router.include_router(data_query_router, tags=["数据查询 v2"])

# ⭐ 注册数据视图模块路由（跨数据源元数据管理）
from .data_view import data_view_router

v2_router.include_router(data_view_router, tags=["数据视图管理 v2"])

# ⭐ 注册图表配置模块路由（元数据增强 - Phase 2）
from .chart_config import chart_config_router

v2_router.include_router(chart_config_router, tags=["图表配置 v2"])

# ⭐ 注册 UI 组件模块路由（元数据增强 - Phase 2）
from .ui_component import ui_component_router

v2_router.include_router(ui_component_router, tags=["UI组件 v2"])

# ⭐ 注册数据源管理模块路由
from .datasource import router as datasource_router

v2_router.include_router(datasource_router, tags=["数据源管理 v2"])

# 注册前端日志接口
from .frontend_logs import router as frontend_logs_router

v2_router.include_router(frontend_logs_router, tags=["前端日志 v2"])

# ⭐ 注册连接配置管理路由（用于前端"连接配置"页面）
from .connection_config import router as connection_config_router

v2_router.include_router(connection_config_router, tags=["连接配置管理 v2"])

# 注册其他模块路由
v2_router.include_router(health_router, prefix="/health", tags=["健康检查 v2"])
v2_router.include_router(system_health_router, tags=["系统健康 v2"])
v2_router.include_router(docs_router, prefix="/docs", tags=["API文档 v2"])
v2_router.include_router(init_button_permissions_router, tags=["系统初始化 v2"])
v2_router.include_router(mock_data_router, tags=["Mock数据管理 v2"])

__all__ = ["v2_router"]
