<template>
  <WorkbenchWidgetShell
    eyebrow="Platform"
    title="系统监控摘要"
    description="承接平台级健康检查、插件启用情况和指标出口状态。"
    link-label="进入系统监控"
    link-to="/platform/monitor"
    :status-message="loading ? '正在加载系统监控数据...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
      <div class="summary-strip platform-summary-strip">
        <article class="summary-card" :class="healthToneClass">
          <label>健康状态</label>
          <strong>{{ healthStatusText }}</strong>
          <p>当前平台健康检查与基础监控概览。</p>
        </article>
        <article class="summary-card">
          <label>已注册插件</label>
          <strong>{{ pluginTotalCount }}</strong>
          <p>当前纳入平台注册表的插件数量。</p>
        </article>
        <article class="summary-card summary-card-accent">
          <label>Metrics</label>
          <strong>Open</strong>
          <p>Prometheus 指标接口已对外提供。</p>
        </article>
      </div>

      <div class="monitor-layout">
        <div class="monitor-list">
          <div class="monitor-row">
            <strong>健康检查</strong>
            <span>{{ healthStatusText }}</span>
          </div>
          <div class="monitor-row">
            <strong>启用插件</strong>
            <span>{{ enabledPluginCount }} / {{ pluginTotalCount }}</span>
          </div>
          <div class="monitor-row">
            <strong>指标地址</strong>
            <span>{{ metricsUrl }}</span>
          </div>
        </div>

        <div class="monitor-highlight">
          <strong>平台状态概览</strong>
          <p>工作台已聚合平台健康、插件启用和 Metrics 暴露状态，适合承接后续监控明细入口。</p>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { fetchWorkbenchOverview, type WorkbenchOverviewResponse } from "@/api/system/workbench";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const loading = ref(true);
const errorMessage = ref("");
const overview = ref<WorkbenchOverviewResponse | null>(null);

const metricsUrl = computed(() => overview.value?.health.metrics_url ?? `${window.location.origin}/api/v1/metrics`);
const enabledPluginCount = computed(() => overview.value?.plugins?.enabled_count ?? 0);
const pluginTotalCount = computed(() => overview.value?.plugins?.total_count ?? 0);
const healthStatusText = computed(() => {
  const labelMap = {
    healthy: "健康",
    degraded: "降级",
    unhealthy: "异常",
  } as const;

  return labelMap[overview.value?.health.status ?? "healthy"];
});

const healthToneClass = computed(() => {
  const status = overview.value?.health.status ?? "healthy";
  if (status === "unhealthy") return "base-card-danger";
  if (status === "degraded") return "base-card-warning";
  return "base-card-success";
});

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    overview.value = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载系统监控摘要失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.platform-summary-strip {
  grid-template-columns: repeat(3, minmax(0, 1fr));
}

.monitor-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(260px, 0.8fr);
  gap: 14px;
  align-items: stretch;
}

.monitor-list {
  display: grid;
  gap: 12px;
}

.monitor-highlight {
  display: grid;
  align-content: start;
  gap: 10px;
  padding: 16px 18px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background:
    radial-gradient(circle at top right, var(--workbench-highlight-bg, rgba(47, 108, 174, 0.12)), transparent 34%),
    color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.monitor-highlight strong {
  color: var(--color-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.monitor-highlight p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.monitor-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.monitor-row strong {
  color: var(--color-text-primary);
}

.monitor-row span {
  color: var(--color-text-secondary);
  font-size: 13px;
}

@media (max-width: 1024px) {
  .platform-summary-strip,
  .monitor-layout {
    grid-template-columns: 1fr;
  }
}
</style>
