from enum import Enum


def sa_enum_values(enum_cls: type[Enum]) -> list[str]:
    return [member.value for member in enum_cls]


class DatasourceType(str, Enum):
    MODBUS_TCP = "modbus_tcp"
    OPC_UA = "opc_ua"
    MQTT = "mqtt"
    HTTP_PULL = "http_pull"
    TDENGINE = "tdengine"


class DeviceStatus(str, Enum):
    OFFLINE = "offline"
    ONLINE = "online"
    WARNING = "warning"
    ALARM = "alarm"
    MAINTENANCE = "maintenance"


class FieldDataType(str, Enum):
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    STRING = "string"
    ENUM = "enum"


class CollectMode(str, Enum):
    POLLING = "polling"
    SUBSCRIPTION = "subscription"
    CALCULATED = "calculated"


class AlarmLevel(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


class AlarmComparator(str, Enum):
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    EQ = "eq"
    NE = "ne"
    RANGE = "range"
    CHANGE_RATE = "change_rate"


class AlarmStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"
