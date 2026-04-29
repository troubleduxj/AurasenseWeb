"""Monitoring schemas."""

from app.schemas.monitor.alarm_record import AlarmRecordCreate, AlarmRecordRead, AlarmRecordUpdate
from app.schemas.monitor.alarm_rule import AlarmRuleCreate, AlarmRuleRead, AlarmRuleUpdate
from app.schemas.monitor.datasource import DatasourceCreate, DatasourceRead, DatasourceUpdate
from app.schemas.monitor.device import DeviceCreate, DeviceRead, DeviceUpdate
from app.schemas.monitor.device_field import DeviceFieldCreate, DeviceFieldRead, DeviceFieldUpdate
from app.schemas.monitor.device_type import DeviceTypeCreate, DeviceTypeRead, DeviceTypeUpdate
from app.schemas.monitor.health import HealthResponse

__all__ = [
    "AlarmRecordCreate",
    "AlarmRecordRead",
    "AlarmRecordUpdate",
    "AlarmRuleCreate",
    "AlarmRuleRead",
    "AlarmRuleUpdate",
    "DatasourceCreate",
    "DatasourceRead",
    "DatasourceUpdate",
    "DeviceCreate",
    "DeviceFieldCreate",
    "DeviceFieldRead",
    "DeviceFieldUpdate",
    "DeviceRead",
    "DeviceTypeCreate",
    "DeviceTypeRead",
    "DeviceTypeUpdate",
    "DeviceUpdate",
    "HealthResponse",
]
