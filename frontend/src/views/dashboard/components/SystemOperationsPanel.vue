<template>
  <DashboardPanel
    eyebrow="Ops"
    title="平台运行监测"
    description="围绕健康检查、就绪状态、指标出口与插件运行构建的系统底座监测面板。"
  >
    <template #actions>
      <button type="button" class="base-button base-button-ghost" :disabled="loading" @click="loadPanel">
        {{ loading ? "刷新中..." : "刷新监测" }}
      </button>
    </template>

    <div class="ops-health-grid">
      <article class="ops-health-card">
        <div class="ops-health-card__topline">
          <strong>服务健康</strong>
          <BaseStatusPill :label="healthLabel" :tone="healthTone" />
        </div>
        <p>基础健康检查用于确认后端服务当前是否可正常响应。</p>
      </article>

      <article class="ops-health-card">
        <div class="ops-health-card__topline">
          <strong>服务就绪</strong>
          <BaseStatusPill :label="readyLabel" :tone="readyTone" />
        </div>
        <p>就绪探针包含数据库连通性检查，可反映当前是否适合继续承接请求。</p>
      </article>

      <article class="ops-health-card">
        <div class="ops-health-card__topline">
          <strong>存活状态</strong>
          <BaseStatusPill :label="liveLabel" :tone="liveTone" />
        </div>
        <p>存活探针用于确认应用进程当前仍处于正常运行中。</p>
      </article>

      <article class="ops-health-card">
        <div class="ops-health-card__topline">
          <strong>指标出口</strong>
          <BaseStatusPill label="Open" tone="online" />
        </div>
        <p class="ops-link-line">{{ metricsUrl }}</p>
      </article>
    </div>

    <div class="ops-main-grid">
      <section class="ops-list-card">
        <header class="ops-list-card__header">
          <strong>运行状态摘要</strong>
          <span>聚合当前底座运行关键面</span>
        </header>

        <div class="ops-row-list">
          <div class="ops-row">
            <label>健康状态</label>
            <span>{{ healthLabel }}</span>
          </div>
          <div class="ops-row">
            <label>数据库就绪</label>
            <span>{{ databaseLabel }}</span>
          </div>
          <div class="ops-row">
            <label>启用插件</label>
            <span>{{ enabledPluginCount }} / {{ pluginTotalCount }}</span>
          </div>
          <div class="ops-row">
            <label>插件异常</label>
            <span>{{ pluginAnomalyCount }}</span>
          </div>
          <div class="ops-row">
            <label>任务执行</label>
            <span>{{ taskTotalCount }} / 失败 {{ taskFailedCount }}</span>
          </div>
          <div class="ops-row">
            <label>API Key</label>
            <span>{{ apiKeyActiveCount }} / {{ apiKeyTotalCount }} · 临期 {{ expiringApiKeyCount }}</span>
          </div>
          <div class="ops-row">
            <label>调度任务</label>
            <span>{{ scheduledJobEnabledCount }} / {{ scheduledJobTotalCount }} · 异常 {{ scheduledJobErrorCount }}</span>
          </div>
          <div class="ops-row">
            <label>工作流实例</label>
            <span>{{ workflowInstanceCount }} / 完成 {{ workflowCompletedCount }}</span>
          </div>
          <div class="ops-row">
            <label>未读通知</label>
            <span>{{ unreadCount }} / 高优先级 {{ highPriorityUnreadCount }}</span>
          </div>
          <div class="ops-row">
            <label>活动会话</label>
            <span>{{ activeSessionCount }}</span>
          </div>
          <div class="ops-row">
            <label>失败登录</label>
            <span>{{ failedLoginCount }}</span>
          </div>
          <div class="ops-row">
            <label>风险项</label>
            <span>{{ healthIssueCount }}</span>
          </div>
        </div>
      </section>

      <section class="ops-highlight-card">
        <strong>系统看板定位</strong>
        <p>当前页面聚焦平台底座自身的运行状态，而不是设备业务数据。设备运行态势、告警分类和在线率趋势已统一归到“设备看板”。</p>
        <ul v-if="healthReasons.length" class="ops-health-reasons">
          <li v-for="reason in healthReasons" :key="reason">{{ reason }}</li>
        </ul>
        <div class="ops-highlight-actions">
          <RouterLink class="ops-link" to="/platform/monitor">系统监控页</RouterLink>
          <RouterLink class="ops-link" to="/platform/plugin">插件管理</RouterLink>
          <RouterLink class="ops-link" to="/system/session">会话管理</RouterLink>
        </div>
      </section>
    </div>
  </DashboardPanel>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";

import { fetchHealthLive, fetchHealthReady } from "@/api/system/health";
import { fetchWorkbenchOverview } from "@/api/system/workbench";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import DashboardPanel from "./DashboardPanel.vue";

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
  if (healthStatus.value === "unhealthy") return "异常";
  if (healthStatus.value === "degraded") return "降级";
  return "健康";
});
const healthTone = computed(() => {
  if (healthStatus.value === "unhealthy") return "alarm";
  if (healthStatus.value === "degraded") return "warning";
  return "online";
});

const readyLabel = computed(() => readyStatus.value === "ready" ? "已就绪" : "未就绪");
const readyTone = computed(() => readyStatus.value === "ready" ? "online" : "alarm");

const liveLabel = computed(() => liveStatus.value === "alive" ? "运行中" : "未知");
const liveTone = computed(() => liveStatus.value === "alive" ? "online" : "warning");

const databaseLabel = computed(() => databaseReady.value ? "连接正常" : "连接异常");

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
    healthReasons.value = overview.health.reasons ?? [];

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
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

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

.ops-health-card__topline,
.ops-list-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}

.ops-health-card__topline strong,
.ops-list-card__header strong,
.ops-highlight-card strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.ops-health-card p,
.ops-list-card__header span,
.ops-highlight-card p,
.ops-link-line {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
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
  .ops-health-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .ops-main-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .ops-health-grid {
    grid-template-columns: 1fr;
  }
}
</style>
