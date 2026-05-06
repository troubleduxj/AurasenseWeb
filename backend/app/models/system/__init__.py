"""System domain models."""

from app.models.system.api_key import PlatformApiKey
from app.models.system.admin_import_batch import AdminImportBatch, AdminImportBatchEvent
from app.models.system.audit_log import SystemAuditLog
from app.models.system.config_entry import SystemConfigEntry
from app.models.system.data_permission import PlatformDataPermissionRule
from app.models.system.department import SystemDepartment
from app.models.system.dictionary import SystemDictData, SystemDictType
from app.models.system.file_record import PlatformFileRecord
from app.models.system.menu import SystemMenu
from app.models.system.notification import (
    PlatformNotificationChannelConfig,
    PlatformNotificationDeliveryLog,
    PlatformNotification,
    PlatformNotificationTemplate,
)
from app.models.system.relations import SystemRoleMenu, SystemUserRole
from app.models.system.role import SystemRole
from app.models.system.session import SystemSession
from app.models.system.plugin_state import PlatformPluginState
from app.models.system.scheduled_job import PlatformScheduledJob
from app.models.system.user import SystemUser
from app.models.system.webhook import PlatformWebhookSubscription
from app.models.system.workflow import (
    PlatformWorkflowDefinition,
    PlatformWorkflowHistory,
    PlatformWorkflowInstance,
)

__all__ = [
    "PlatformPluginState",
    "PlatformScheduledJob",
    "PlatformWorkflowDefinition",
    "PlatformWorkflowHistory",
    "PlatformWorkflowInstance",
    "AdminImportBatch",
    "AdminImportBatchEvent",
    "PlatformApiKey",
    "PlatformDataPermissionRule",
    "PlatformFileRecord",
    "PlatformNotificationChannelConfig",
    "PlatformNotificationDeliveryLog",
    "PlatformNotification",
    "PlatformNotificationTemplate",
    "PlatformWebhookSubscription",
    "SystemAuditLog",
    "SystemConfigEntry",
    "SystemDepartment",
    "SystemDictData",
    "SystemDictType",
    "SystemMenu",
    "SystemRole",
    "SystemRoleMenu",
    "SystemSession",
    "SystemUser",
    "SystemUserRole",
]
