import {
  fetchAlarmRecords,
  fetchAlarmRules,
  fetchDatasources,
  fetchDeviceFields,
  fetchDevices,
  fetchDeviceTypes,
  fetchRealtimeTelemetry,
} from "@/api/monitor/catalog";
import type {
  AlarmRecord,
  AlarmRule,
  Datasource,
  Device,
  DeviceField,
  DeviceType,
  TelemetryRealtime,
} from "@/types/monitor";

export interface MonitorCatalogWorkspace {
  devices: Device[];
  deviceFields: DeviceField[];
  deviceTypes: DeviceType[];
  datasources: Datasource[];
  alarmRecords: AlarmRecord[];
}

export interface MonitorRealtimeWorkspace extends MonitorCatalogWorkspace {
  realtimeTelemetry: TelemetryRealtime;
}

export interface MonitorRuleWorkspace extends MonitorCatalogWorkspace {
  alarmRules: AlarmRule[];
}

export async function fetchMonitorCatalogWorkspace(): Promise<MonitorCatalogWorkspace> {
  const [devices, deviceFields, datasources, deviceTypes, alarmRecords] = await Promise.all([
    fetchDevices(),
    fetchDeviceFields(),
    fetchDatasources(),
    fetchDeviceTypes(),
    fetchAlarmRecords(),
  ]);

  return {
    devices,
    deviceFields,
    datasources,
    deviceTypes,
    alarmRecords,
  };
}

export async function fetchMonitorRealtimeWorkspace(): Promise<MonitorRealtimeWorkspace> {
  const [catalog, realtimeTelemetry] = await Promise.all([
    fetchMonitorCatalogWorkspace(),
    fetchRealtimeTelemetry(),
  ]);

  return {
    ...catalog,
    realtimeTelemetry,
  };
}

export async function fetchMonitorRuleWorkspace(): Promise<MonitorRuleWorkspace> {
  const [catalog, alarmRules] = await Promise.all([fetchMonitorCatalogWorkspace(), fetchAlarmRules()]);

  return {
    ...catalog,
    alarmRules,
  };
}
