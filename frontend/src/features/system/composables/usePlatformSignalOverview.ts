import { computed, ref } from "vue";

import {
  fetchWorkbenchOverview,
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

function normalizePriority(priority: string | null | undefined) {
  const value = (priority ?? "").toLowerCase();
  if (value === "high" || value === "critical" || value === "urgent") return "high";
  if (value === "medium") return "medium";
  if (value === "low") return "low";
  return "normal";
}

function formatPriorityLabel(priority: string | null | undefined) {
  const value = normalizePriority(priority);
  if (value === "high") return "高";
  if (value === "medium") return "中";
  if (value === "low") return "低";
  return "普通";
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
    errorMessage.value = error instanceof Error ? error.message : "加载平台信号失败。";
    throw error;
  } finally {
    loading.value = false;
  }
}

export function usePlatformSignalOverview() {
  const healthStatus = computed(() => overview.value?.health.status ?? "healthy");
  const healthLabel = computed(() => {
    if (healthStatus.value === "unhealthy") return "异常";
    if (healthStatus.value === "degraded") return "降级";
    return "健康";
  });
  const issueCount = computed(() => Number(overview.value?.health.issue_count ?? 0));
  const healthReasons = computed(() => overview.value?.health.reasons ?? []);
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
      sourceLabel: item.source_label || "通知中心",
      eventType: item.event_type || "notification",
    })),
  );
  const focusStateLabel = computed(() => {
    if (highPriorityUnreadCount.value > 0) return "需优先处理";
    if (issueCount.value > 0) return "建议关注";
    return "状态平稳";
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
