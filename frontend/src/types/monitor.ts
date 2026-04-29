export type DeviceStatus = "offline" | "online" | "warning" | "alarm" | "maintenance";

export type AlarmLevel = "info" | "warning" | "critical";
export type AlarmStatus = "active" | "acknowledged" | "resolved" | "suppressed";
export type DatasourceType = "modbus_tcp" | "opc_ua" | "mqtt" | "http_pull" | "tdengine";
export type FieldDataType = "integer" | "float" | "boolean" | "string" | "enum";
export type CollectMode = "polling" | "subscription" | "calculated";
export type AlarmComparator = "gt" | "gte" | "lt" | "lte" | "eq" | "ne" | "range" | "change_rate";
export type TelemetryQuality = "good" | "warning" | "alarm" | "stale";
export type TelemetryValue = number | boolean | string;

export interface Datasource {
  id: string;
  code: string;
  name: string;
  type: DatasourceType;
  description: string | null;
  enabled: boolean;
  connection_config: Record<string, unknown>;
  polling_config: Record<string, unknown>;
}

export interface DatasourceCreatePayload {
  code: string;
  name: string;
  type: DatasourceType;
  description: string | null;
  enabled: boolean;
  connection_config: Record<string, unknown>;
  polling_config: Record<string, unknown>;
}

export interface DatasourceUpdatePayload {
  name: string;
  description: string | null;
  enabled: boolean;
  connection_config: Record<string, unknown>;
  polling_config: Record<string, unknown>;
}

export interface DeviceType {
  id: string;
  code: string;
  name: string;
  category: string;
  description: string | null;
  enabled: boolean;
  sort: number;
  metadata_config: Record<string, unknown>;
}

export interface DeviceTypeCreatePayload {
  code: string;
  name: string;
  category: string;
  description: string | null;
  enabled: boolean;
  sort: number;
  metadata_config: Record<string, unknown>;
}

export interface DeviceTypeUpdatePayload {
  name: string;
  category: string;
  description: string | null;
  enabled: boolean;
  sort: number;
  metadata_config: Record<string, unknown>;
}

export interface DeviceField {
  id: string;
  device_type_id: string;
  code: string;
  name: string;
  data_type: FieldDataType;
  unit: string | null;
  source_path: string | null;
  collect_mode: CollectMode;
  required: boolean;
  alarm_enabled: boolean;
  sort: number;
  description: string | null;
  field_config: Record<string, unknown>;
}

export interface DeviceFieldCreatePayload {
  device_type_id: string;
  code: string;
  name: string;
  data_type: FieldDataType;
  unit: string | null;
  source_path: string | null;
  collect_mode: CollectMode;
  required: boolean;
  alarm_enabled: boolean;
  sort: number;
  description: string | null;
  field_config: Record<string, unknown>;
}

export interface DeviceFieldUpdatePayload {
  name: string;
  unit: string | null;
  source_path: string | null;
  collect_mode: CollectMode;
  required: boolean;
  alarm_enabled: boolean;
  sort: number;
  description: string | null;
  field_config: Record<string, unknown>;
}

export interface Device {
  id: string;
  code: string;
  name: string;
  serial_number: string | null;
  model: string | null;
  location: string | null;
  description: string | null;
  device_type_id: string;
  datasource_id: string | null;
  status: DeviceStatus;
  enabled: boolean;
  install_date: string | null;
  last_online_at: string | null;
  metadata_config: Record<string, unknown>;
}

export interface DeviceCreatePayload {
  code: string;
  name: string;
  serial_number: string | null;
  model: string | null;
  location: string | null;
  description: string | null;
  device_type_id: string;
  datasource_id: string | null;
  status: DeviceStatus;
  enabled: boolean;
  install_date: string | null;
  last_online_at: string | null;
  metadata_config: Record<string, unknown>;
}

export interface DeviceUpdatePayload {
  name: string;
  serial_number: string | null;
  model: string | null;
  location: string | null;
  description: string | null;
  datasource_id: string | null;
  status: DeviceStatus;
  enabled: boolean;
  install_date: string | null;
  last_online_at: string | null;
  metadata_config: Record<string, unknown>;
}

export interface AlarmRule {
  id: string;
  code: string;
  name: string;
  device_type_id: string | null;
  device_id: string | null;
  field_id: string | null;
  level: AlarmLevel;
  comparator: AlarmComparator;
  threshold_value: number | null;
  recovery_value: number | null;
  duration_seconds: number;
  enabled: boolean;
  message_template: string | null;
  rule_config: Record<string, unknown>;
}

export interface AlarmRuleCreatePayload {
  code: string;
  name: string;
  device_type_id: string | null;
  device_id: string | null;
  field_id: string | null;
  level: AlarmLevel;
  comparator: AlarmComparator;
  threshold_value: number | null;
  recovery_value: number | null;
  duration_seconds: number;
  enabled: boolean;
  message_template: string | null;
  rule_config: Record<string, unknown>;
}

export interface AlarmRuleUpdatePayload {
  name: string;
  level: AlarmLevel;
  comparator: AlarmComparator;
  threshold_value: number | null;
  recovery_value: number | null;
  duration_seconds: number;
  enabled: boolean;
  message_template: string | null;
  rule_config: Record<string, unknown>;
}

export interface AlarmRecord {
  id: string;
  rule_id: string | null;
  device_id: string;
  field_id: string | null;
  level: AlarmLevel;
  status: AlarmStatus;
  current_value: string | null;
  message: string;
  threshold_snapshot: Record<string, unknown>;
  first_triggered_at: string;
  last_triggered_at: string | null;
  acknowledged_at: string | null;
  resolved_at: string | null;
  detail: Record<string, unknown>;
}

export interface AlarmRecordUpdatePayload {
  status?: AlarmStatus;
  current_value?: string | null;
  acknowledged_at?: string | null;
  resolved_at?: string | null;
  detail?: Record<string, unknown>;
}

export interface TelemetrySample {
  timestamp: string;
  value: TelemetryValue;
  quality: TelemetryQuality;
  in_alarm: boolean;
}

export interface TelemetryFieldHistory {
  field_id: string;
  field_code: string;
  field_name: string;
  unit: string | null;
  data_type: FieldDataType;
  collect_mode: CollectMode;
  source_path: string | null;
  alarm_enabled: boolean;
  current_value: TelemetryValue;
  min_value: number | null;
  max_value: number | null;
  avg_value: number | null;
  sample_count: number;
  latest_quality: TelemetryQuality;
  samples: TelemetrySample[];
}

export interface TelemetryHistory {
  device_id: string;
  device_code: string;
  device_name: string;
  device_status: DeviceStatus;
  start_at: string;
  end_at: string;
  sample_interval_seconds: number;
  fields: TelemetryFieldHistory[];
}

export interface TelemetryFieldSnapshot {
  field_id: string;
  field_code: string;
  field_name: string;
  unit: string | null;
  data_type: FieldDataType;
  collect_mode: CollectMode;
  source_path: string | null;
  alarm_enabled: boolean;
  value: TelemetryValue;
  sampled_at: string;
  quality: TelemetryQuality;
  alarm_status: AlarmStatus | null;
  metadata: Record<string, unknown>;
}

export interface TelemetryDeviceSnapshot {
  device_id: string;
  device_code: string;
  device_name: string;
  device_status: DeviceStatus;
  datasource_id: string | null;
  sampled_at: string;
  open_alarm_count: number;
  fields: TelemetryFieldSnapshot[];
}

export interface TelemetryRealtime {
  collected_at: string;
  devices: TelemetryDeviceSnapshot[];
}
