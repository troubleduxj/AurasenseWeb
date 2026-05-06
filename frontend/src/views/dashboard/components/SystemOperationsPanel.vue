<template>
  <DashboardPanel
    :title="t('dashboard.widgets.systemOperations.title')"
    :description="t('dashboard.widgets.systemOperations.description')"
  >
    <template #actions>
      <button type="button" class="base-button base-button-ghost" :disabled="loading" @click="loadPanel">
        {{ loading ? t("dashboard.widgets.systemOperations.refreshing") : t("dashboard.widgets.systemOperations.refresh") }}
      </button>
    </template>

    <div class="ops-health-grid">
      <section class="ops-health-strip">
        <article class="ops-health-inline-card">
          <strong>{{ t("dashboard.widgets.systemOperations.healthCards.health.title") }}</strong>
          <BaseStatusPill :label="healthLabel" :tone="healthTone" />
          <p>{{ t("dashboard.widgets.systemOperations.healthCards.health.description") }}</p>
        </article>

        <article class="ops-health-inline-card">
          <strong>{{ t("dashboard.widgets.systemOperations.healthCards.ready.title") }}</strong>
          <BaseStatusPill :label="readyLabel" :tone="readyTone" />
          <p>{{ t("dashboard.widgets.systemOperations.healthCards.ready.description") }}</p>
        </article>

        <article class="ops-health-inline-card">
          <strong>{{ t("dashboard.widgets.systemOperations.healthCards.live.title") }}</strong>
          <BaseStatusPill :label="liveLabel" :tone="liveTone" />
          <p>{{ t("dashboard.widgets.systemOperations.healthCards.live.description") }}</p>
        </article>

        <article class="ops-health-inline-card ops-health-inline-card-metrics">
          <strong>{{ t("dashboard.widgets.systemOperations.healthCards.metrics.title") }}</strong>
          <BaseStatusPill :label="t('dashboard.widgets.systemOperations.open')" tone="online" />
          <a class="ops-link-line" :href="metricsUrl" target="_blank" rel="noreferrer noopener">
            {{ metricsUrl }}
          </a>
        </article>
      </section>
    </div>

    <div class="ops-main-grid">
      <section class="ops-list-card">
        <header class="ops-list-card__header">
          <strong>{{ t("dashboard.widgets.systemOperations.summaryTitle") }}</strong>
          <span>{{ t("dashboard.widgets.systemOperations.summaryDescription") }}</span>
        </header>

        <div class="ops-row-list">
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.health") }}</label>
            <span>{{ healthLabel }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.database") }}</label>
            <span>{{ databaseLabel }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.pluginsEnabled") }}</label>
            <span>{{ enabledPluginCount }} / {{ pluginTotalCount }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.pluginAnomaly") }}</label>
            <span>{{ pluginAnomalyCount }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.tasks") }}</label>
            <span>{{ t("dashboard.widgets.systemOperations.values.tasks", { total: taskTotalCount, failed: taskFailedCount }) }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.apiKey") }}</label>
            <span>{{ t("dashboard.widgets.systemOperations.values.apiKey", { active: apiKeyActiveCount, total: apiKeyTotalCount, expiring: expiringApiKeyCount }) }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.scheduledJobs") }}</label>
            <span>{{ t("dashboard.widgets.systemOperations.values.scheduledJobs", { enabled: scheduledJobEnabledCount, total: scheduledJobTotalCount, error: scheduledJobErrorCount }) }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.workflowInstances") }}</label>
            <span>{{ t("dashboard.widgets.systemOperations.values.workflowInstances", { total: workflowInstanceCount, completed: workflowCompletedCount }) }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.notifications") }}</label>
            <span>{{ t("dashboard.widgets.systemOperations.values.notifications", { unread: unreadCount, highPriority: highPriorityUnreadCount }) }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.activeSessions") }}</label>
            <span>{{ activeSessionCount }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.failedLogins") }}</label>
            <span>{{ failedLoginCount }}</span>
          </div>
          <div class="ops-row">
            <label>{{ t("dashboard.widgets.systemOperations.rows.issues") }}</label>
            <span>{{ healthIssueCount }}</span>
          </div>
        </div>
      </section>

      <section class="ops-highlight-card">
        <strong>{{ t("dashboard.widgets.systemOperations.highlightTitle") }}</strong>
        <p>{{ t("dashboard.widgets.systemOperations.highlightDescription") }}</p>
        <ul v-if="healthReasons.length" class="ops-health-reasons">
          <li v-for="reason in healthReasons" :key="reason">{{ reason }}</li>
        </ul>
        <div class="ops-highlight-actions">
          <RouterLink class="ops-link" to="/platform/monitor">{{ t("dashboard.widgets.systemOperations.links.systemMonitor") }}</RouterLink>
          <RouterLink class="ops-link" to="/platform/plugin">{{ t("dashboard.widgets.systemOperations.links.pluginManagement") }}</RouterLink>
          <RouterLink class="ops-link" to="/system/session">{{ t("dashboard.widgets.systemOperations.links.sessionManagement") }}</RouterLink>
        </div>
      </section>
    </div>
  </DashboardPanel>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

import { fetchHealthLive, fetchHealthReady } from "@/api/system/health";
import {
  fetchWorkbenchOverview,
  type WorkbenchOverviewHealth,
} from "@/api/system/workbench";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import DashboardPanel from "./DashboardPanel.vue";

const { t } = useI18n();
const loading = ref(true);
const healthStatus = ref<"healthy" | "degraded" | "unhealthy">("healthy");
const readyStatus = ref<"ready" | "not_ready">("ready");
const liveStatus = ref<"alive" | "unknown">("unknown");
const databaseReady = ref(false);
const metricsUrl = ref(`${window.location.origin}/api/v1/metrics`);
const enabledPluginCount = ref(0);
const pluginTotalCount = ref(0);
const pluginAnomalyCount = ref(0);
const taskTotalCount = ref(0);
const taskFailedCount = ref(0);
const apiKeyTotalCount = ref(0);
const apiKeyActiveCount = ref(0);
const expiringApiKeyCount = ref(0);
const scheduledJobTotalCount = ref(0);
const scheduledJobEnabledCount = ref(0);
const scheduledJobErrorCount = ref(0);
const workflowInstanceCount = ref(0);
const workflowCompletedCount = ref(0);
const unreadCount = ref(0);
const highPriorityUnreadCount = ref(0);
const activeSessionCount = ref(0);
const failedLoginCount = ref(0);
const healthIssueCount = ref(0);
const healthReasons = ref<string[]>([]);

const healthLabel = computed(() => {
  if (healthStatus.value === "unhealthy") return t("platform.diagnostic.status.unhealthy");
  if (healthStatus.value === "degraded") return t("platform.diagnostic.status.degraded");
  return t("platform.diagnostic.status.healthy");
});
const healthTone = computed(() => {
  if (healthStatus.value === "unhealthy") return "alarm";
  if (healthStatus.value === "degraded") return "warning";
  return "online";
});

const readyLabel = computed(() =>
  readyStatus.value === "ready"
    ? t("dashboard.widgets.systemOperations.status.ready")
    : t("dashboard.widgets.systemOperations.status.notReady"),
);
const readyTone = computed(() => readyStatus.value === "ready" ? "online" : "alarm");

const liveLabel = computed(() =>
  liveStatus.value === "alive"
    ? t("dashboard.widgets.systemOperations.status.alive")
    : t("dashboard.widgets.systemOperations.status.unknown"),
);
const liveTone = computed(() => liveStatus.value === "alive" ? "online" : "warning");

const databaseLabel = computed(() =>
  databaseReady.value
    ? t("dashboard.widgets.systemOperations.status.databaseReady")
    : t("dashboard.widgets.systemOperations.status.databaseError"),
);

function formatHealthReason(reason: WorkbenchOverviewHealth["reasons"][number]) {
  const count = Number(reason?.count ?? 0);
  switch (reason?.code) {
    case "plugin_anomaly":
      return t("home.workbench.healthReason.pluginAnomaly", { count });
    case "failed_task":
      return t("home.workbench.healthReason.failedTask", { count });
    case "scheduled_job_error":
      return t("home.workbench.healthReason.scheduledJobError", { count });
    case "expiring_api_key":
      return t("home.workbench.healthReason.expiringApiKey", { count });
    case "high_priority_notification":
      return t("home.workbench.healthReason.highPriorityNotification", { count });
    case "failed_login":
      return t("home.workbench.healthReason.failedLogin", { count });
    default:
      return "";
  }
}

async function loadPanel() {
  loading.value = true;

  try {
    const [overview, ready, live] = await Promise.all([
      getWorkbenchCachedData("system:workbench:overview", 30_000, fetchWorkbenchOverview),
      fetchHealthReady(),
      fetchHealthLive(),
    ]);

    healthStatus.value = overview.health.status;
    metricsUrl.value = overview.health.metrics_url;
    enabledPluginCount.value = Number(overview.plugins?.enabled_count ?? 0);
    pluginTotalCount.value = Number(overview.plugins?.total_count ?? 0);
    pluginAnomalyCount.value = Number(overview.system?.plugins.anomaly_count ?? 0);
    taskTotalCount.value = Number(overview.system?.tasks.total_count ?? 0);
    taskFailedCount.value = Number(overview.system?.tasks.failed_count ?? 0);
    apiKeyTotalCount.value = Number(overview.system?.api_keys.total_count ?? 0);
    apiKeyActiveCount.value = Number(overview.system?.api_keys.active_count ?? 0);
    expiringApiKeyCount.value = Number(overview.system?.api_keys.expiring_count ?? 0);
    scheduledJobTotalCount.value = Number(overview.system?.scheduled_jobs.total_count ?? 0);
    scheduledJobEnabledCount.value = Number(overview.system?.scheduled_jobs.enabled_count ?? 0);
    scheduledJobErrorCount.value = Number(overview.system?.scheduled_jobs.error_count ?? 0);
    workflowInstanceCount.value = Number(overview.system?.workflows.instance_count ?? 0);
    workflowCompletedCount.value = Number(overview.system?.workflows.completed_instance_count ?? 0);
    unreadCount.value = Number(overview.notifications.unread_count ?? 0);
    highPriorityUnreadCount.value = Number(overview.notifications.high_priority_unread_count ?? 0);
    activeSessionCount.value = Number(overview.sessions?.active_count ?? 0);
    failedLoginCount.value = Number(overview.audit?.failed_login_count ?? 0);
    healthIssueCount.value = Number(overview.health.issue_count ?? 0);
    healthReasons.value = (overview.health.reasons ?? []).map(formatHealthReason).filter(Boolean);

    readyStatus.value = ready.status;
    databaseReady.value = ready.database;
    liveStatus.value = live.status;
  } catch {
    healthStatus.value = "unhealthy";
    readyStatus.value = "not_ready";
    databaseReady.value = false;
    liveStatus.value = "unknown";
    enabledPluginCount.value = 0;
    pluginTotalCount.value = 0;
    pluginAnomalyCount.value = 0;
    taskTotalCount.value = 0;
    taskFailedCount.value = 0;
    apiKeyTotalCount.value = 0;
    apiKeyActiveCount.value = 0;
    expiringApiKeyCount.value = 0;
    scheduledJobTotalCount.value = 0;
    scheduledJobEnabledCount.value = 0;
    scheduledJobErrorCount.value = 0;
    workflowInstanceCount.value = 0;
    workflowCompletedCount.value = 0;
    unreadCount.value = 0;
    highPriorityUnreadCount.value = 0;
    activeSessionCount.value = 0;
    failedLoginCount.value = 0;
    healthIssueCount.value = 0;
    healthReasons.value = [];
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadPanel();
});
</script>

<style scoped>
.ops-health-grid {
  display: block;
}

.ops-health-strip {
  display: grid;
  gap: 12px;
}

.ops-health-inline-card,
.ops-health-card,
.ops-list-card,
.ops-highlight-card {
  display: grid;
  gap: 12px;
  padding: 16px 18px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.ops-health-inline-card {
  grid-template-columns: minmax(96px, 132px) auto minmax(0, 1fr);
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
}

.ops-health-inline-card-metrics {
  grid-template-columns: minmax(96px, 132px) auto minmax(0, 1.4fr);
}

.ops-health-card__topline,
.ops-list-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.ops-health-card__topline strong,
.ops-health-inline-card strong,
.ops-list-card__header strong,
.ops-highlight-card strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.ops-health-card p,
.ops-list-card__header span,
.ops-highlight-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

.ops-health-inline-card p {
  margin: 0;
  min-width: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
}

.ops-link-line {
  display: block;
  margin: 0;
  color: var(--color-action-primary);
  font-size: 12px;
  line-height: 1.5;
  font-family: "Consolas", "SFMono-Regular", "Liberation Mono", monospace;
  text-decoration: none;
  word-break: break-word;
  overflow-wrap: anywhere;
}

.ops-link-line:hover {
  text-decoration: underline;
}

.ops-main-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(280px, 0.85fr);
  gap: 14px;
}

.ops-row-list {
  display: grid;
  gap: 10px;
}

.ops-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  border: 1px solid var(--color-border-default);
  border-radius: 12px;
  background: var(--color-bg-surface);
}

.ops-row label {
  color: var(--color-text-secondary);
  font-size: 13px;
}

.ops-row span {
  color: var(--color-text-primary);
  font-size: 13px;
  font-weight: 600;
}

.ops-highlight-card {
  align-content: start;
  background:
    radial-gradient(circle at top right, rgba(47, 108, 174, 0.12), transparent 38%),
    color-mix(in srgb, var(--panel-soft-bg) 84%, transparent);
}

.ops-highlight-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.ops-health-reasons {
  display: grid;
  gap: 8px;
  margin: 0;
  padding-left: 18px;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.ops-link {
  color: var(--color-action-primary);
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
}

@media (max-width: 1200px) {
  .ops-main-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .ops-health-inline-card {
    grid-template-columns: 1fr;
    align-items: start;
  }
}
</style>
