import { computed, ref } from "vue";
import { i18n } from "@/i18n";

import {
  fetchWorkbenchOverview,
  type WorkbenchOverviewHealth,
  type WorkbenchNotificationDigestItem,
  type WorkbenchOverviewResponse,
} from "@/api/system/workbench";
import {
  clearWorkbenchCachedData,
  getWorkbenchCachedData,
} from "@/features/workbench/cache";

const CACHE_KEY = "system:workbench:overview";
const CACHE_TTL = 30_000;

const overview = ref<WorkbenchOverviewResponse | null>(null);
const loading = ref(false);
const errorMessage = ref("");

function translate(key: string, params?: Record<string, unknown>) {
  const globalI18n = (i18n as any).global as {
    t: (message: string, values?: Record<string, unknown>) => unknown;
  };
  return String(params ? globalI18n.t(key, params) : globalI18n.t(key));
}

function normalizePriority(priority: string | null | undefined) {
  const value = (priority ?? "").toLowerCase();
  if (value === "high" || value === "critical" || value === "urgent") return "high";
  if (value === "medium") return "medium";
  if (value === "low") return "low";
  return "normal";
}

function formatPriorityLabel(priority: string | null | undefined) {
  const value = normalizePriority(priority);
  if (value === "high") return translate("home.workbench.priority.high");
  if (value === "medium") return translate("home.workbench.priority.medium");
  if (value === "low") return translate("home.workbench.priority.low");
  return translate("home.workbench.priority.normal");
}

function formatHealthReason(
  reason: WorkbenchOverviewHealth["reasons"][number],
) {
  const count = Number(reason?.count ?? 0);

  switch (reason?.code) {
    case "plugin_anomaly":
      return translate("home.workbench.healthReason.pluginAnomaly", { count });
    case "failed_task":
      return translate("home.workbench.healthReason.failedTask", { count });
    case "scheduled_job_error":
      return translate("home.workbench.healthReason.scheduledJobError", { count });
    case "expiring_api_key":
      return translate("home.workbench.healthReason.expiringApiKey", { count });
    case "high_priority_notification":
      return translate("home.workbench.healthReason.highPriorityNotification", { count });
    case "failed_login":
      return translate("home.workbench.healthReason.failedLogin", { count });
    default:
      return "";
  }
}

export async function loadPlatformSignalOverview(force = false) {
  if (loading.value) {
    return overview.value;
  }

  if (force) {
    clearWorkbenchCachedData(CACHE_KEY);
  }

  loading.value = true;
  errorMessage.value = "";

  try {
    overview.value = await getWorkbenchCachedData(
      CACHE_KEY,
      CACHE_TTL,
      fetchWorkbenchOverview,
    );
    return overview.value;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : translate("home.workbench.loadError");
    throw error;
  } finally {
    loading.value = false;
  }
}

export function usePlatformSignalOverview() {
  const healthStatus = computed(() => overview.value?.health.status ?? "healthy");
  const healthLabel = computed(() => {
    if (healthStatus.value === "unhealthy") return translate("platform.diagnostic.status.unhealthy");
    if (healthStatus.value === "degraded") return translate("platform.diagnostic.status.degraded");
    return translate("platform.diagnostic.status.healthy");
  });
  const issueCount = computed(() => Number(overview.value?.health.issue_count ?? 0));
  const healthReasons = computed(() =>
    (overview.value?.health.reasons ?? [])
      .map((reason) => formatHealthReason(reason))
      .filter(Boolean),
  );
  const unreadCount = computed(() => Number(overview.value?.notifications.unread_count ?? 0));
  const highPriorityUnreadCount = computed(() =>
    Number(overview.value?.notifications.high_priority_unread_count ?? 0),
  );
  const sessionCount = computed(() => Number(overview.value?.sessions?.active_count ?? 0));
  const enabledPluginCount = computed(() => Number(overview.value?.plugins?.enabled_count ?? 0));
  const notificationItems = computed(() =>
    (overview.value?.notifications.recent ?? []).map((item: WorkbenchNotificationDigestItem) => ({
      id: item.id,
      title: item.title || "",
      content: item.content,
      read: false,
      createdAt: item.created_at,
      actionUrl: item.action_url || "/system/notification",
      priority: normalizePriority(item.priority),
      priorityLabel: formatPriorityLabel(item.priority),
      sourceLabel: item.source_label || translate("home.workbench.notificationsTitle"),
      eventType: item.event_type || "notification",
    })),
  );
  const focusStateLabel = computed(() => {
    if (highPriorityUnreadCount.value > 0) return translate("home.workbench.focusState.priority");
    if (issueCount.value > 0) return translate("home.workbench.focusState.watch");
    return translate("home.workbench.focusState.steady");
  });
  const summaryTone = computed(() => {
    if (healthStatus.value === "unhealthy") return "danger";
    if (healthStatus.value === "degraded") return "warning";
    return "success";
  });

  return {
    overview,
    loading,
    errorMessage,
    healthStatus,
    healthLabel,
    issueCount,
    healthReasons,
    unreadCount,
    highPriorityUnreadCount,
    sessionCount,
    enabledPluginCount,
    notificationItems,
    focusStateLabel,
    summaryTone,
    loadPlatformSignalOverview,
  };
}
