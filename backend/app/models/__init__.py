"""Database models."""

from app.models.base import Base
from app.models.monitor import AlarmRecord, AlarmRule, Datasource, Device, DeviceField, DeviceType
from app.models.system import (
    SystemAuditLog,
    SystemConfigEntry,
    SystemDepartment,
    SystemDictData,
    SystemDictType,
    SystemMenu,
    SystemRole,
    SystemRoleMenu,
    SystemSession,
    SystemUser,
    SystemUserRole,
)

__all__ = [
    "AlarmRecord",
    "AlarmRule",
    "Base",
    "Datasource",
    "Device",
    "DeviceField",
    "DeviceType",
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
