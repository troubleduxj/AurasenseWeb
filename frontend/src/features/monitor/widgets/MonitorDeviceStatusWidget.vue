<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.deviceStatus.title')"
    :description="t('dashboard.widgets.deviceStatus.description')"
    :link-label="t('dashboard.widgets.deviceStatus.linkLabel')"
    link-to="/monitor/realtime"
    :status-message="loading ? t('dashboard.widgets.deviceStatus.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="device-status-layout" :class="{ 'device-status-layout-empty': isEmptyState }">
      <section class="device-status-main">
        <div class="summary-strip">
          <article class="summary-card summary-card-accent">
            <label>{{ t("dashboard.widgets.deviceStatus.cards.online.label") }}</label>
            <strong>{{ onlineCount }}</strong>
            <p>{{ t("dashboard.widgets.deviceStatus.cards.online.note") }}</p>
          </article>
          <article class="summary-card">
            <label>{{ t("dashboard.widgets.deviceStatus.cards.offlineMaintenance.label") }}</label>
            <strong>{{ offlineAndMaintenanceCount }}</strong>
            <p>{{ t("dashboard.widgets.deviceStatus.cards.offlineMaintenance.note") }}</p>
          </article>
          <article class="summary-card base-card-warning">
            <label>{{ t("dashboard.widgets.deviceStatus.cards.risky.label") }}</label>
            <strong>{{ riskyCount }}</strong>
            <p>{{ t("dashboard.widgets.deviceStatus.cards.risky.note") }}</p>
          </article>
        </div>

        <div class="distribution-panel">
          <div class="distribution-panel__head">
            <strong>{{ t("dashboard.widgets.deviceStatus.distribution.title") }}</strong>
            <span>{{ t("dashboard.widgets.deviceStatus.distribution.rate", { rate: onlineRate.toFixed(0) }) }}</span>
          </div>
          <template v-if="hasDistributionData">
            <div class="distribution-track">
              <span class="distribution-fill distribution-fill-success" :style="{ width: `${onlineRate}%` }" />
              <span class="distribution-fill distribution-fill-warning" :style="{ width: `${warningRate}%` }" />
              <span class="distribution-fill distribution-fill-danger" :style="{ width: `${alarmRate}%` }" />
              <span class="distribution-fill distribution-fill-muted" :style="{ width: `${offlineRate}%` }" />
              <span class="distribution-fill distribution-fill-maintenance" :style="{ width: `${maintenanceRate}%` }" />
            </div>
            <div class="status-legend">
              <span v-for="item in statusLegend" :key="item.key" class="status-legend__item">
                <i :class="['status-legend__dot', `status-legend__dot-${item.key}`]" />
                <span>{{ item.label }}</span>
                <strong>{{ item.count }}</strong>
              </span>
            </div>
          </template>
          <div v-else class="device-status-empty-block">
            <BaseEmptyState
              compact
              tone="muted"
              :title="t('dashboard.widgets.deviceStatus.distribution.empty.title')"
              :message="t('dashboard.widgets.deviceStatus.distribution.empty.message')"
              :description="t('dashboard.widgets.deviceStatus.distribution.empty.description')"
            />
          </div>
        </div>
      </section>

      <aside class="trend-panel">
        <div class="trend-panel__head">
          <strong>{{ t("dashboard.widgets.deviceStatus.activity.title") }}</strong>
          <span>{{ t("dashboard.widgets.deviceStatus.activity.total", { count: totalCount }) }}</span>
        </div>
        <template v-if="hasActivityTrend">
          <v-chart class="trend-panel__chart" :option="trendOption" autoresize />
          <p class="trend-panel__hint">{{ t("dashboard.widgets.deviceStatus.activity.hint") }}</p>
        </template>
        <div v-else class="device-status-empty-block">
          <BaseEmptyState
            compact
            tone="muted"
            :title="t('dashboard.widgets.deviceStatus.activity.empty.title')"
            :message="t('dashboard.widgets.deviceStatus.activity.empty.message')"
            :description="t('dashboard.widgets.deviceStatus.activity.empty.description')"
          />
        </div>
      </aside>
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { use } from "echarts/core";
import { LineChart } from "echarts/charts";
import { GridComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import VChart from "vue-echarts";
import { useI18n } from "vue-i18n";

import { fetchWorkbenchOverview, type WorkbenchOverviewMetricPoint } from "@/api/system/workbench";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import { useMonitorChartTokens } from "./monitorChartTokens";

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent]);

const { t } = useI18n();
const chartTokens = useMonitorChartTokens();

const loading = ref(true);
const errorMessage = ref("");
const totalCount = ref(0);
const onlineCount = ref(0);
const offlineCount = ref(0);
const maintenanceCount = ref(0);
const warningCount = ref(0);
const alarmCount = ref(0);
const activityTrend = ref<WorkbenchOverviewMetricPoint[]>([]);

const riskyCount = computed(() => warningCount.value + alarmCount.value);
const offlineAndMaintenanceCount = computed(() => offlineCount.value + maintenanceCount.value);

function toPercent(value: number) {
  return totalCount.value === 0 ? 0 : (value / totalCount.value) * 100;
}

const onlineRate = computed(() => toPercent(onlineCount.value));
const warningRate = computed(() => toPercent(warningCount.value));
const alarmRate = computed(() => toPercent(alarmCount.value));
const offlineRate = computed(() => toPercent(offlineCount.value));
const maintenanceRate = computed(() => toPercent(maintenanceCount.value));
const hasDistributionData = computed(() => totalCount.value > 0);
const hasActivityTrend = computed(() => totalCount.value > 0 && activityTrend.value.length > 0);
const isEmptyState = computed(() => !hasDistributionData.value && !hasActivityTrend.value);

const statusLegend = computed(() => [
  { key: "online", label: t("dashboard.widgets.deviceStatus.legend.online"), count: onlineCount.value },
  { key: "warning", label: t("dashboard.widgets.deviceStatus.legend.warning"), count: warningCount.value },
  { key: "alarm", label: t("dashboard.widgets.deviceStatus.legend.alarm"), count: alarmCount.value },
  { key: "offline", label: t("dashboard.widgets.deviceStatus.legend.offline"), count: offlineCount.value },
  { key: "maintenance", label: t("dashboard.widgets.deviceStatus.legend.maintenance"), count: maintenanceCount.value },
]);

const trendOption = computed(() => ({
  tooltip: {
    trigger: "axis",
    axisPointer: {
      type: "line",
      label: { backgroundColor: chartTokens.value.pointerLabel },
    },
  },
  grid: { top: 14, right: 8, bottom: 18, left: 28 },
  xAxis: {
    type: "category",
    boundaryGap: false,
    data: activityTrend.value.map(item => item.label),
    axisLine: { lineStyle: { color: chartTokens.value.axisLine } },
    axisLabel: { color: chartTokens.value.axisLabel, fontSize: 11 },
  },
  yAxis: {
    type: "value",
    splitNumber: 3,
    axisLabel: { color: chartTokens.value.axisLabel, fontSize: 11 },
    splitLine: { lineStyle: { color: chartTokens.value.splitLine } },
  },
  series: [
    {
      type: "line",
      smooth: true,
      symbol: "circle",
      symbolSize: 5,
      data: activityTrend.value.map(item => item.value),
      lineStyle: { color: chartTokens.value.linePrimary, width: 2.5 },
      itemStyle: { color: chartTokens.value.linePrimary },
      areaStyle: {
        color: {
          type: "linear",
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0.08, color: chartTokens.value.linePrimaryAreaStart },
            { offset: 1, color: chartTokens.value.linePrimaryAreaEnd },
          ],
        },
      },
    },
  ],
}));

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    totalCount.value = Number(overview.monitor?.device_total ?? 0);
    onlineCount.value = Number(overview.monitor?.online_count ?? 0);
    offlineCount.value = Number(overview.monitor?.offline_count ?? 0);
    maintenanceCount.value = Number(overview.monitor?.maintenance_count ?? 0);
    warningCount.value = Number(overview.monitor?.warning_count ?? 0);
    alarmCount.value = Number(overview.monitor?.alarm_count ?? 0);
    activityTrend.value = overview.monitor?.device_activity_trend ?? [];
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.deviceStatus.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.device-status-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.65fr) minmax(300px, 0.95fr);
  gap: 16px;
  align-items: stretch;
}

.device-status-main {
  display: grid;
  gap: 14px;
  min-width: 0;
}

.distribution-panel,
.trend-panel {
  display: grid;
  gap: 12px;
  padding: 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.distribution-panel__head,
.trend-panel__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.distribution-panel__head strong,
.trend-panel__head strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.distribution-panel__head span,
.trend-panel__head span,
.trend-panel__hint {
  color: var(--color-text-secondary);
  font-size: 12px;
}

.distribution-track {
  display: flex;
  width: 100%;
  height: 14px;
  overflow: hidden;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-border-default) 48%, transparent);
}

.distribution-fill {
  height: 100%;
}

.distribution-fill-success {
  background: var(--color-status-success);
}

.distribution-fill-warning {
  background: var(--color-status-warning);
}

.distribution-fill-danger {
  background: var(--color-status-danger);
}

.distribution-fill-muted {
  background: color-mix(in srgb, var(--color-text-muted) 72%, transparent);
}

.distribution-fill-maintenance {
  background: color-mix(in srgb, var(--color-action-primary) 66%, #94a3b8);
}

.status-legend {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(92px, 1fr));
  gap: 10px 12px;
}

.status-legend__item {
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 8px;
  min-width: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
}

.status-legend__item strong {
  color: var(--color-text-primary);
  font-size: 13px;
}

.status-legend__dot {
  width: 9px;
  height: 9px;
  border-radius: 50%;
}

.status-legend__dot-online {
  background: var(--color-status-success);
}

.status-legend__dot-warning {
  background: var(--color-status-warning);
}

.status-legend__dot-alarm {
  background: var(--color-status-danger);
}

.status-legend__dot-offline {
  background: color-mix(in srgb, var(--color-text-muted) 72%, transparent);
}

.status-legend__dot-maintenance {
  background: color-mix(in srgb, var(--color-action-primary) 66%, #94a3b8);
}

.trend-panel {
  align-content: start;
}

.trend-panel__chart {
  width: 100%;
  min-height: 198px;
}

.trend-panel__hint {
  margin: 0;
  line-height: 1.5;
}

.device-status-empty-block {
  display: grid;
}

.device-status-empty-block :deep(.base-empty-state) {
  min-height: 132px;
  padding-block: 20px;
}

.device-status-layout-empty {
  grid-template-columns: 1fr;
}

.device-status-layout-empty .device-status-main {
  gap: 12px;
}

.device-status-layout-empty .summary-strip {
  margin-bottom: 0;
}

.device-status-layout-empty .distribution-panel,
.device-status-layout-empty .trend-panel {
  gap: 10px;
}

.device-status-layout-empty .trend-panel__head,
.device-status-layout-empty .distribution-panel__head {
  align-items: flex-start;
}

@media (max-width: 1180px) {
  .device-status-layout {
    grid-template-columns: 1fr;
  }
}
</style>
