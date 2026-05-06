import { getJson } from "@/api/http";

export interface WorkbenchNotificationDigestItem {
  id: string;
  title: string | null;
  content: string;
  priority: string;
  created_at: string;
  event_type?: string | null;
  source?: string | null;
  source_label?: string | null;
  action_url?: string | null;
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
  issue_count: number;
  reasons: Array<{
    code: string;
    count: number;
  }>;
  signals: {
    plugin_anomaly_count: number;
    failed_task_count: number;
    scheduled_job_error_count: number;
    high_priority_notification_count: number;
    expiring_api_key_count: number;
    failed_login_count: number;
  };
}

export interface WorkbenchOverviewNotifications {
  unread_count: number;
  high_priority_unread_count: number;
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

export interface WorkbenchOverviewSystemApiKeys {
  total_count: number;
  active_count: number;
  inactive_count: number;
  expiring_count: number;
}

export interface WorkbenchOverviewSystemScheduledJobs {
  total_count: number;
  enabled_count: number;
  error_count: number;
  running_count: number;
}

export interface WorkbenchOverviewSystemWorkflows {
  definition_count: number;
  enabled_definition_count: number;
  instance_count: number;
  completed_instance_count: number;
}

export interface WorkbenchOverviewSystemTasks {
  total_count: number;
  pending_count: number;
  running_count: number;
  success_count: number;
  failed_count: number;
}

export interface WorkbenchOverviewSystemPlugins {
  anomaly_count: number;
}

export interface WorkbenchOverviewSystem {
  api_keys: WorkbenchOverviewSystemApiKeys;
  scheduled_jobs: WorkbenchOverviewSystemScheduledJobs;
  workflows: WorkbenchOverviewSystemWorkflows;
  tasks: WorkbenchOverviewSystemTasks;
  plugins: WorkbenchOverviewSystemPlugins;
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
  system: WorkbenchOverviewSystem | null;
  monitor: WorkbenchOverviewMonitor | null;
}

export function fetchWorkbenchOverview(): Promise<WorkbenchOverviewResponse> {
  return getJson<WorkbenchOverviewResponse>("/api/v1/system/workbench/overview");
}
