<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.deviceAlarmTrend.title')"
    :description="t('dashboard.widgets.deviceAlarmTrend.description')"
    :link-label="t('dashboard.widgets.deviceAlarmTrend.linkLabel')"
    link-to="/monitor/realtime"
    :status-message="loading ? t('dashboard.widgets.deviceAlarmTrend.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="trend-widget">
      <template v-if="hasTrendData">
        <div class="trend-widget__meta">
          <span>{{ t("dashboard.widgets.deviceAlarmTrend.currentRate", { rate: currentRateLabel }) }}</span>
          <span>{{ peakLabel ? t("dashboard.widgets.deviceAlarmTrend.peakWithLabel", { value: peakValueLabel, label: peakLabel }) : t("dashboard.widgets.deviceAlarmTrend.peak", { value: peakValueLabel }) }}</span>
        </div>
        <v-chart class="trend-widget__chart" :option="trendOption" autoresize />
      </template>
      <BaseEmptyState
        v-else
        compact
        tone="muted"
        :title="t('dashboard.widgets.deviceAlarmTrend.empty.title')"
        :message="t('dashboard.widgets.deviceAlarmTrend.empty.message')"
        :description="t('dashboard.widgets.deviceAlarmTrend.empty.description')"
      />
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { use } from "echarts/core";
import { LineChart } from "echarts/charts";
import { GridComponent, LegendComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import VChart from "vue-echarts";
import { useI18n } from "vue-i18n";

import { fetchWorkbenchOverview, type WorkbenchOverviewMetricPoint } from "@/api/system/workbench";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import { useMonitorChartTokens } from "./monitorChartTokens";

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent]);

const { t } = useI18n();
const chartTokens = useMonitorChartTokens();

const loading = ref(true);
const errorMessage = ref("");
const trend = ref<WorkbenchOverviewMetricPoint[]>([]);
const totalCount = ref(0);

const rateTrend = computed(() =>
  trend.value.map(item => ({
    ...item,
    rate: totalCount.value > 0 ? Number(((item.value / totalCount.value) * 100).toFixed(1)) : 0,
  })),
);

const peakPoint = computed(() =>
  rateTrend.value.reduce<{ label: string; rate: number } | null>((peak, item) => {
    if (!peak || item.rate > peak.rate) {
      return item;
    }
    return peak;
  }, null),
);

const currentRate = computed(() =>
  totalCount.value > 0 ? Number(((trend.value.at(-1)?.value ?? 0) / totalCount.value * 100).toFixed(1)) : 0,
);
const hasTrendData = computed(() => totalCount.value > 0 && rateTrend.value.length > 0);
const currentRateLabel = computed(() => `${currentRate.value}%`);
const peakValueLabel = computed(() => `${peakPoint.value?.rate ?? 0}%`);
const peakLabel = computed(() => peakPoint.value?.label ?? "");

const trendOption = computed(() => ({
  tooltip: {
    trigger: "axis",
    axisPointer: {
      type: "cross",
      label: { backgroundColor: chartTokens.value.pointerLabel },
    },
  },
  legend: {
    top: 0,
    right: 0,
    textStyle: { color: chartTokens.value.legendText },
    data: [t("dashboard.widgets.deviceAlarmTrend.legend")],
  },
  grid: { top: 44, right: 10, bottom: 18, left: 36 },
  xAxis: {
    type: "category",
    boundaryGap: false,
    data: rateTrend.value.map(item => item.label),
    axisLine: { lineStyle: { color: chartTokens.value.axisLine } },
    axisLabel: { color: chartTokens.value.axisLabel },
  },
  yAxis: {
    type: "value",
    min: 0,
    max: 100,
    splitNumber: 4,
    axisLabel: {
      color: chartTokens.value.axisLabel,
      formatter: "{value}%",
    },
    splitLine: { lineStyle: { color: chartTokens.value.splitLine } },
  },
  series: [
    {
      name: t("dashboard.widgets.deviceAlarmTrend.legend"),
      type: "line",
      smooth: true,
      symbol: "circle",
      symbolSize: 6,
      data: rateTrend.value.map(item => item.rate),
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
    trend.value = overview.monitor?.device_activity_trend ?? [];
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.deviceAlarmTrend.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.trend-widget {
  display: grid;
  gap: 10px;
}

.trend-widget__meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  color: var(--color-text-secondary);
  font-size: 12px;
  font-weight: 600;
}

.trend-widget__chart {
  width: 100%;
  min-height: 320px;
}

.trend-widget :deep(.base-empty-state) {
  min-height: 156px;
  padding-block: 22px;
}
</style>
