import { getJson } from "@/api/http";

export interface WorkbenchNotificationDigestItem {
  id: string;
  title: string | null;
  content: string;
  priority: string;
  created_at: string;
}

export interface WorkbenchPluginDigestItem {
  name: string;
  version: string;
  description: string;
  enabled: boolean;
  migration_branch: string | null;
  dependency_count: number;
}

export interface WorkbenchMonitorAlarmDigestItem {
  id: string;
  message: string;
  level: string;
  status: string;
  device_id: string;
  device_name: string | null;
  first_triggered_at: string;
}

export interface WorkbenchOverviewMetricPoint {
  label: string;
  value: number;
}

export interface WorkbenchOverviewBreakdownItem {
  key: string;
  count: number;
}

export interface WorkbenchOverviewAlarmLevelBreakdownItem
  extends WorkbenchOverviewBreakdownItem {
  recent_count: number;
}

export interface WorkbenchOverviewHealth {
  status: "healthy" | "degraded" | "unhealthy";
  metrics_url: string;
}

export interface WorkbenchOverviewNotifications {
  unread_count: number;
  recent: WorkbenchNotificationDigestItem[];
}

export interface WorkbenchOverviewSessions {
  active_count: number;
}

export interface WorkbenchOverviewAudit {
  failed_login_count: number;
  revoked_session_count: number;
}

export interface WorkbenchOverviewPlugins {
  total_count: number;
  enabled_count: number;
  migrated_count: number;
  top_items: WorkbenchPluginDigestItem[];
}

export interface WorkbenchOverviewMonitor {
  device_total: number;
  online_count: number;
  offline_count: number;
  maintenance_count: number;
  warning_count: number;
  alarm_count: number;
  active_alarm_count: number;
  status_breakdown: WorkbenchOverviewBreakdownItem[];
  alarm_level_breakdown: WorkbenchOverviewAlarmLevelBreakdownItem[];
  device_activity_trend: WorkbenchOverviewMetricPoint[];
  alarm_trend: WorkbenchOverviewMetricPoint[];
  recent_alarms: WorkbenchMonitorAlarmDigestItem[];
}

export interface WorkbenchOverviewResponse {
  health: WorkbenchOverviewHealth;
  notifications: WorkbenchOverviewNotifications;
  sessions: WorkbenchOverviewSessions | null;
  audit: WorkbenchOverviewAudit | null;
  plugins: WorkbenchOverviewPlugins | null;
  monitor: WorkbenchOverviewMonitor | null;
}

export function fetchWorkbenchOverview(): Promise<WorkbenchOverviewResponse> {
  return getJson<WorkbenchOverviewResponse>("/api/v1/system/workbench/overview");
}
