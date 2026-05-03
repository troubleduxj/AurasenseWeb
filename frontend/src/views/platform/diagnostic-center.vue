<template>
  <section class="page-container page-stack platform-diagnostic-page">
    <MonitorPageHeader
      :title="t('platform.diagnostic.title')"
      :description="t('platform.diagnostic.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton variant="ghost" :disabled="loading" @click="void loadWorkspace()">
            {{ loading ? t("common.loading") : t("common.refresh") }}
          </BaseButton>
          <a
            class="primary-button"
            :href="metricsUrl"
            target="_blank"
            rel="noopener noreferrer"
          >
            {{ t("platform.diagnostic.viewMetrics") }}
          </a>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="summary-strip">
      <MonitorStatCard
        :label="t('platform.diagnostic.summary.health')"
        :value="healthLabel"
        :note="t('platform.diagnostic.summary.healthNote', { count: healthIssueCount })"
        :tone="healthTone as any"
      />
      <MonitorStatCard
        :label="t('platform.diagnostic.summary.plugins')"
        :value="pluginSummary"
        :note="t('platform.diagnostic.summary.pluginsNote', { count: pluginAnomalyCount })"
        tone="accent"
      />
      <MonitorStatCard
        :label="t('platform.diagnostic.summary.jobs')"
        :value="scheduledJobSummary"
        :note="t('platform.diagnostic.summary.jobsNote', { count: scheduledJobErrorCount })"
        tone="warning"
      />
      <MonitorStatCard
        :label="t('platform.diagnostic.summary.tasks')"
        :value="taskSummary"
        :note="t('platform.diagnostic.summary.tasksNote', { count: failedTaskCount })"
        :tone="failedTaskCount > 0 ? ('danger' as any) : ('success' as any)"
      />
    </div>

    <div v-if="errorMessage" class="state-banner state-banner-danger">
      {{ errorMessage }}
    </div>

    <div class="platform-diagnostic-layout">
      <BaseCard class="page-card diagnostic-card">
        <BaseSectionHeader
          :title="t('platform.diagnostic.healthSection.title')"
          :description="t('platform.diagnostic.healthSection.description')"
        />
        <div class="diagnostic-status-grid">
          <article class="diagnostic-status-item">
            <span>{{ t("platform.diagnostic.healthSection.ready") }}</span>
            <BaseStatusPill :label="readyLabel" :tone="readyTone" />
          </article>
          <article class="diagnostic-status-item">
            <span>{{ t("platform.diagnostic.healthSection.live") }}</span>
            <BaseStatusPill :label="liveLabel" :tone="liveTone" />
          </article>
          <article class="diagnostic-status-item">
            <span>{{ t("platform.diagnostic.healthSection.metrics") }}</span>
            <a :href="metricsUrl" target="_blank" rel="noopener noreferrer">{{ metricsUrl }}</a>
          </article>
        </div>
        <ul v-if="healthReasons.length" class="diagnostic-list">
          <li v-for="reason in healthReasons" :key="reason">{{ reason }}</li>
        </ul>
        <BaseEmptyState
          v-else
          tone="success"
          :message="t('platform.diagnostic.healthSection.empty')"
        />
      </BaseCard>

      <BaseCard class="page-card diagnostic-card">
        <BaseSectionHeader
          :title="t('platform.diagnostic.signalSection.title')"
          :description="t('platform.diagnostic.signalSection.description')"
        />
        <div class="diagnostic-signal-grid">
          <article
            v-for="signal in signalItems"
            :key="signal.key"
            class="diagnostic-signal-card"
          >
            <span>{{ signal.label }}</span>
            <strong>{{ signal.value }}</strong>
            <small>{{ signal.description }}</small>
          </article>
        </div>
      </BaseCard>

      <BaseCard class="page-card diagnostic-card">
        <BaseSectionHeader
          :title="t('platform.diagnostic.pluginSection.title')"
          :description="t('platform.diagnostic.pluginSection.description')"
        />
        <div class="diagnostic-table">
          <div class="diagnostic-table__row diagnostic-table__head">
            <span>{{ t("platform.diagnostic.pluginSection.name") }}</span>
            <span>{{ t("platform.diagnostic.pluginSection.status") }}</span>
            <span>{{ t("platform.diagnostic.pluginSection.migration") }}</span>
          </div>
          <div
            v-for="plugin in pluginTopItems"
            :key="plugin.name"
            class="diagnostic-table__row"
          >
            <span>{{ plugin.name }}</span>
            <BaseStatusPill
              :label="plugin.enabled ? t('common.enabled') : t('common.disabled')"
              :tone="plugin.enabled ? 'success' : 'muted'"
            />
            <span>{{ plugin.migration_branch || "—" }}</span>
          </div>
        </div>
        <BaseEmptyState
          v-if="!pluginTopItems.length"
          tone="muted"
          :message="t('platform.diagnostic.pluginSection.empty')"
        />
      </BaseCard>

      <BaseCard class="page-card diagnostic-card">
        <BaseSectionHeader
          :title="t('platform.diagnostic.queueSection.title')"
          :description="t('platform.diagnostic.queueSection.description')"
        />
        <div class="diagnostic-table">
          <div class="diagnostic-table__row diagnostic-table__head">
            <span>{{ t("platform.diagnostic.queueSection.name") }}</span>
            <span>{{ t("platform.diagnostic.queueSection.status") }}</span>
            <span>{{ t("platform.diagnostic.queueSection.time") }}</span>
          </div>
          <div
            v-for="job in scheduledJobsPreview"
            :key="job.id"
            class="diagnostic-table__row"
          >
            <span>{{ job.name }}</span>
            <BaseStatusPill
              :label="job.last_status || t('platform.diagnostic.queueSection.pending')"
              :tone="resolveJobTone(job.last_status)"
            />
            <span>{{ job.next_run_at ? formatDateTime(job.next_run_at) : "—" }}</span>
          </div>
        </div>
        <BaseEmptyState
          v-if="!scheduledJobsPreview.length"
          tone="muted"
          :message="t('platform.diagnostic.queueSection.empty')"
        />
      </BaseCard>

      <BaseCard class="page-card diagnostic-card diagnostic-card-wide">
        <BaseSectionHeader
          :title="t('platform.diagnostic.entrySection.title')"
          :description="t('platform.diagnostic.entrySection.description')"
        />
        <div class="diagnostic-entry-grid">
          <RouterLink
            v-for="entry in entryLinks"
            :key="entry.to"
            class="diagnostic-entry"
            :to="entry.to"
          >
            <strong>{{ entry.title }}</strong>
            <span>{{ entry.description }}</span>
          </RouterLink>
        </div>
      </BaseCard>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { useI18n } from "vue-i18n";

import { fetchPlugins, type PluginInfo } from "@/api/platform/plugins";
import { fetchHealthLive, fetchHealthReady } from "@/api/system/health";
import { fetchSystemConfigs } from "@/api/system/operations";
import { fetchScheduledJobs, type ScheduledJobEntry } from "@/api/system/scheduled-jobs";
import { fetchTasks, type TaskRecord } from "@/api/system/tasks";
import {
  fetchWorkbenchOverview,
  type WorkbenchOverviewResponse,
} from "@/api/system/workbench";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseCard from "@/components/common/BaseCard.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";

type HealthStatus = "healthy" | "degraded" | "unhealthy";

interface DiagnosticSignalItem {
  key: string;
  label: string;
  value: number;
  description: string;
}

const { t } = useI18n();

const loading = ref(false);
const errorMessage = ref("");
const overview = ref<WorkbenchOverviewResponse | null>(null);
const readyState = ref<"ready" | "not_ready">("ready");
const liveState = ref<"alive" | "error">("alive");
const plugins = ref<PluginInfo[]>([]);
const scheduledJobs = ref<ScheduledJobEntry[]>([]);
const tasks = ref<TaskRecord[]>([]);
const configCount = ref(0);

const metricsUrl = `${window.location.origin}/api/v1/metrics`;

const healthStatus = computed<HealthStatus>(() => overview.value?.health.status ?? "healthy");
const healthIssueCount = computed(() => Number(overview.value?.health.issue_count ?? 0));
const healthReasons = computed(() => overview.value?.health.reasons ?? []);
const pluginAnomalyCount = computed(
  () => Number(overview.value?.health.signals.plugin_anomaly_count ?? 0),
);
const failedTaskCount = computed(
  () => Number(overview.value?.health.signals.failed_task_count ?? 0),
);
const scheduledJobErrorCount = computed(
  () => Number(overview.value?.health.signals.scheduled_job_error_count ?? 0),
);

const healthLabel = computed(() => {
  if (healthStatus.value === "unhealthy") return t("platform.diagnostic.status.unhealthy");
  if (healthStatus.value === "degraded") return t("platform.diagnostic.status.degraded");
  return t("platform.diagnostic.status.healthy");
});

const healthTone = computed(() => {
  if (healthStatus.value === "unhealthy") return "danger";
  if (healthStatus.value === "degraded") return "warning";
  return "success";
});

const pluginSummary = computed(
  () =>
    `${overview.value?.plugins?.enabled_count ?? 0} / ${overview.value?.plugins?.total_count ?? plugins.value.length}`,
);

const scheduledJobSummary = computed(
  () =>
    `${overview.value?.system?.scheduled_jobs.enabled_count ?? 0} / ${overview.value?.system?.scheduled_jobs.total_count ?? scheduledJobs.value.length}`,
);

const taskSummary = computed(
  () =>
    `${overview.value?.system?.tasks.running_count ?? 0} / ${overview.value?.system?.tasks.total_count ?? tasks.value.length}`,
);

const readyLabel = computed(() =>
  readyState.value === "ready"
    ? t("platform.diagnostic.healthSection.readyOk")
    : t("platform.diagnostic.healthSection.readyFail"),
);

const readyTone = computed(() => (readyState.value === "ready" ? "success" : "danger"));
const liveLabel = computed(() =>
  liveState.value === "alive"
    ? t("platform.diagnostic.healthSection.liveOk")
    : t("platform.diagnostic.healthSection.liveFail"),
);
const liveTone = computed(() => (liveState.value === "alive" ? "success" : "danger"));

const signalItems = computed<DiagnosticSignalItem[]>(() => [
  {
    key: "config",
    label: t("platform.diagnostic.signals.configs"),
    value: configCount.value,
    description: t("platform.diagnostic.signals.configsNote"),
  },
  {
    key: "workflow",
    label: t("platform.diagnostic.signals.workflows"),
    value: Number(overview.value?.system?.workflows.definition_count ?? 0),
    description: t("platform.diagnostic.signals.workflowsNote"),
  },
  {
    key: "api-key",
    label: t("platform.diagnostic.signals.apiKeys"),
    value: Number(overview.value?.system?.api_keys.active_count ?? 0),
    description: t("platform.diagnostic.signals.apiKeysNote"),
  },
  {
    key: "notification",
    label: t("platform.diagnostic.signals.notifications"),
    value: Number(overview.value?.notifications.unread_count ?? 0),
    description: t("platform.diagnostic.signals.notificationsNote"),
  },
]);

const pluginTopItems = computed(() => overview.value?.plugins?.top_items ?? plugins.value.slice(0, 5));
const scheduledJobsPreview = computed(() => scheduledJobs.value.slice(0, 5));

const entryLinks = computed(() => [
  {
    to: "/platform/plugin",
    title: t("platform.diagnostic.entries.plugin.title"),
    description: t("platform.diagnostic.entries.plugin.description"),
  },
  {
    to: "/system/scheduled-job",
    title: t("platform.diagnostic.entries.scheduledJob.title"),
    description: t("platform.diagnostic.entries.scheduledJob.description"),
  },
  {
    to: "/system/task",
    title: t("platform.diagnostic.entries.task.title"),
    description: t("platform.diagnostic.entries.task.description"),
  },
  {
    to: "/system/workflow",
    title: t("platform.diagnostic.entries.workflow.title"),
    description: t("platform.diagnostic.entries.workflow.description"),
  },
  {
    to: "/platform/config",
    title: t("platform.diagnostic.entries.config.title"),
    description: t("platform.diagnostic.entries.config.description"),
  },
  {
    to: "/platform/monitor",
    title: t("platform.diagnostic.entries.monitor.title"),
    description: t("platform.diagnostic.entries.monitor.description"),
  },
]);

function resolveJobTone(status: string | null) {
  if (status === "failed") return "danger";
  if (status === "running") return "warning";
  if (status === "completed") return "success";
  return "muted";
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [
      overviewPayload,
      readyPayload,
      livePayload,
      pluginRows,
      scheduledJobRows,
      taskRows,
      configRows,
    ] = await Promise.all([
      fetchWorkbenchOverview(),
      fetchHealthReady(),
      fetchHealthLive(),
      fetchPlugins(),
      fetchScheduledJobs(),
      fetchTasks(),
      fetchSystemConfigs(),
    ]);

    overview.value = overviewPayload;
    readyState.value = readyPayload.status;
    liveState.value = livePayload.status;
    plugins.value = pluginRows;
    scheduledJobs.value = scheduledJobRows;
    tasks.value = taskRows;
    configCount.value = configRows.length;
  } catch (error) {
    errorMessage.value =
      error instanceof Error
        ? error.message
        : t("platform.diagnostic.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWorkspace();
});
</script>

<style scoped>
.platform-diagnostic-page {
  display: grid;
  gap: 20px;
}

.platform-diagnostic-layout {
  display: grid;
  gap: 20px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.diagnostic-card {
  display: grid;
  gap: 16px;
}

.diagnostic-card-wide {
  grid-column: 1 / -1;
}

.diagnostic-status-grid {
  display: grid;
  gap: 12px;
}

.diagnostic-status-item {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
  padding: 14px 16px;
  border-radius: 14px;
  border: 1px solid var(--color-border-default);
  background: var(--color-bg-surface);
}

.diagnostic-status-item a {
  color: var(--color-primary-600);
  font-size: 13px;
  word-break: break-all;
}

.diagnostic-list {
  margin: 0;
  padding-left: 18px;
  color: var(--color-text-secondary);
  display: grid;
  gap: 8px;
}

.diagnostic-signal-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.diagnostic-signal-card {
  display: grid;
  gap: 6px;
  padding: 16px;
  border-radius: 16px;
  border: 1px solid var(--color-border-default);
  background: color-mix(in srgb, var(--color-bg-surface) 94%, var(--color-primary-100) 6%);
}

.diagnostic-signal-card span,
.diagnostic-signal-card small {
  color: var(--color-text-secondary);
}

.diagnostic-signal-card strong {
  font-size: 24px;
  color: var(--color-text-primary);
}

.diagnostic-table {
  display: grid;
  gap: 8px;
}

.diagnostic-table__row {
  display: grid;
  grid-template-columns: minmax(0, 1.4fr) minmax(120px, 0.8fr) minmax(0, 1fr);
  gap: 12px;
  align-items: center;
  padding: 12px 14px;
  border-radius: 14px;
  background: var(--color-bg-surface);
  border: 1px solid var(--color-border-default);
}

.diagnostic-table__head {
  background: color-mix(in srgb, var(--color-bg-surface) 88%, var(--color-primary-100) 12%);
  color: var(--color-text-secondary);
  font-size: 13px;
}

.diagnostic-entry-grid {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.diagnostic-entry {
  display: grid;
  gap: 6px;
  padding: 16px 18px;
  border-radius: 16px;
  border: 1px solid var(--color-border-default);
  background: color-mix(in srgb, var(--color-bg-surface) 94%, var(--color-primary-100) 6%);
  text-decoration: none;
}

.diagnostic-entry strong {
  color: var(--color-text-primary);
}

.diagnostic-entry span {
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

@media (max-width: 1080px) {
  .platform-diagnostic-layout,
  .diagnostic-entry-grid {
    grid-template-columns: minmax(0, 1fr);
  }

  .diagnostic-signal-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
