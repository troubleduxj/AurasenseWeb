import { getJson, postJson, putJson } from "@/api/http";
import type {
  AlarmRecord,
  AlarmRecordUpdatePayload,
  AlarmRule,
  AlarmRuleCreatePayload,
  AlarmRuleUpdatePayload,
  Datasource,
  DatasourceCreatePayload,
  DatasourceUpdatePayload,
  Device,
  DeviceCreatePayload,
  DeviceField,
  DeviceFieldCreatePayload,
  DeviceFieldUpdatePayload,
  TelemetryHistory,
  TelemetryRealtime,
  DeviceType,
  DeviceTypeCreatePayload,
  DeviceTypeUpdatePayload,
  DeviceUpdatePayload,
} from "@/types/monitor";

function withQuery(path: string, params: Record<string, string | number | undefined | null>): string {
  const query = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, String(value));
    }
  });

  const suffix = query.toString();
  return suffix ? `${path}?${suffix}` : path;
}

export function fetchDevices(): Promise<Device[]> {
  return getJson<Device[]>("/api/v1/devices");
}

export function createDevice(payload: DeviceCreatePayload): Promise<Device> {
  return postJson<Device, DeviceCreatePayload>("/api/v1/devices", payload);
}

export function updateDevice(deviceId: string, payload: DeviceUpdatePayload): Promise<Device> {
  return putJson<Device, DeviceUpdatePayload>(`/api/v1/devices/${deviceId}`, payload);
}

export function fetchDeviceTypes(): Promise<DeviceType[]> {
  return getJson<DeviceType[]>("/api/v1/device-types");
}

export function createDeviceType(payload: DeviceTypeCreatePayload): Promise<DeviceType> {
  return postJson<DeviceType, DeviceTypeCreatePayload>("/api/v1/device-types", payload);
}

export function updateDeviceType(
  deviceTypeId: string,
  payload: DeviceTypeUpdatePayload,
): Promise<DeviceType> {
  return putJson<DeviceType, DeviceTypeUpdatePayload>(`/api/v1/device-types/${deviceTypeId}`, payload);
}

export function fetchDeviceFields(): Promise<DeviceField[]> {
  return getJson<DeviceField[]>("/api/v1/device-fields");
}

export function createDeviceField(payload: DeviceFieldCreatePayload): Promise<DeviceField> {
  return postJson<DeviceField, DeviceFieldCreatePayload>("/api/v1/device-fields", payload);
}

export function updateDeviceField(
  fieldId: string,
  payload: DeviceFieldUpdatePayload,
): Promise<DeviceField> {
  return putJson<DeviceField, DeviceFieldUpdatePayload>(`/api/v1/device-fields/${fieldId}`, payload);
}

export function fetchDatasources(): Promise<Datasource[]> {
  return getJson<Datasource[]>("/api/v1/datasources");
}

export function createDatasource(payload: DatasourceCreatePayload): Promise<Datasource> {
  return postJson<Datasource, DatasourceCreatePayload>("/api/v1/datasources", payload);
}

export function updateDatasource(
  datasourceId: string,
  payload: DatasourceUpdatePayload,
): Promise<Datasource> {
  return putJson<Datasource, DatasourceUpdatePayload>(`/api/v1/datasources/${datasourceId}`, payload);
}

export function fetchAlarmRules(): Promise<AlarmRule[]> {
  return getJson<AlarmRule[]>("/api/v1/alarm-rules");
}

export function createAlarmRule(payload: AlarmRuleCreatePayload): Promise<AlarmRule> {
  return postJson<AlarmRule, AlarmRuleCreatePayload>("/api/v1/alarm-rules", payload);
}

export function updateAlarmRule(ruleId: string, payload: AlarmRuleUpdatePayload): Promise<AlarmRule> {
  return putJson<AlarmRule, AlarmRuleUpdatePayload>(`/api/v1/alarm-rules/${ruleId}`, payload);
}

export function fetchAlarmRecords(): Promise<AlarmRecord[]> {
  return getJson<AlarmRecord[]>("/api/v1/alarm-records");
}

export function updateAlarmRecord(
  recordId: string,
  payload: AlarmRecordUpdatePayload,
): Promise<AlarmRecord> {
  return putJson<AlarmRecord, AlarmRecordUpdatePayload>(`/api/v1/alarm-records/${recordId}`, payload);
}

export function fetchRealtimeTelemetry(): Promise<TelemetryRealtime> {
  return getJson<TelemetryRealtime>("/api/v1/telemetry/realtime");
}

export function fetchTelemetryHistory(params: {
  deviceId: string;
  startAt?: string;
  endAt?: string;
  fieldId?: string;
  sampleIntervalSeconds?: number;
}): Promise<TelemetryHistory> {
  return getJson<TelemetryHistory>(
    withQuery("/api/v1/telemetry/history", {
      device_id: params.deviceId,
      start_at: params.startAt,
      end_at: params.endAt,
      field_id: params.fieldId,
      sample_interval_seconds: params.sampleIntervalSeconds,
    }),
  );
}
