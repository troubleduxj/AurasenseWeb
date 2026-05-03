<template>
  <WorkbenchWidgetShell
    eyebrow="Insight"
    title="设备在线率曲线"
    description="按近 7 天活跃设备与总设备比例绘制在线率曲线，用于观察整体运行稳定性。"
    link-label="查看实时监测"
    link-to="/monitor/realtime"
    :status-message="loading ? '正在加载在线率趋势...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="trend-widget">
      <template v-if="hasTrendData">
        <div class="trend-widget__meta">
          <span>当前在线率 {{ currentRateLabel }}</span>
          <span>{{ peakLabel ? `峰值 ${peakValueLabel} · ${peakLabel}` : `峰值 ${peakValueLabel}` }}</span>
        </div>
        <v-chart class="trend-widget__chart" :option="trendOption" autoresize />
      </template>
      <BaseEmptyState
        v-else
        compact
        tone="muted"
        title="暂无在线率数据"
        message="当前还没有可绘制的设备活跃趋势。"
        description="接入设备在线记录后，这里会展示近 7 天在线率曲线。"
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

import { fetchWorkbenchOverview, type WorkbenchOverviewMetricPoint } from "@/api/system/workbench";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import { useMonitorChartTokens } from "./monitorChartTokens";

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent]);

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
    data: ["在线率"],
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
      name: "在线率",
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
    errorMessage.value = error instanceof Error ? error.message : "加载在线率趋势失败。";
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
