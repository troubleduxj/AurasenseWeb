<template>
  <WorkbenchWidgetShell
    eyebrow="Insight"
    title="设备告警分类"
    description="用饼形图观察当前告警级别构成，便于快速识别高风险设备告警占比。"
    link-label="进入告警中心"
    link-to="/monitor/alarm/monitoring"
    :status-message="loading ? '正在加载告警分类...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="alarm-distribution-layout">
      <template v-if="hasDistributionData">
        <v-chart class="alarm-distribution-chart" :option="pieOption" autoresize />
        <div class="alarm-distribution-meta">
          <span>活动告警 {{ totalCount }}</span>
          <span>{{ dominantLabel }}</span>
        </div>
      </template>
      <BaseEmptyState
        v-else
        compact
        tone="muted"
        title="暂无告警分类数据"
        message="当前没有可统计的活动告警。"
        description="当系统产生不同级别的设备告警后，这里会自动汇总为分类分布图。"
      />
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { use } from "echarts/core";
import { PieChart } from "echarts/charts";
import { LegendComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import VChart from "vue-echarts";

import {
  fetchWorkbenchOverview,
  type WorkbenchOverviewAlarmLevelBreakdownItem,
} from "@/api/system/workbench";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import { useMonitorChartTokens } from "./monitorChartTokens";

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent]);

const chartTokens = useMonitorChartTokens();

const loading = ref(true);
const errorMessage = ref("");
const distribution = ref<WorkbenchOverviewAlarmLevelBreakdownItem[]>([]);

const levelLabelMap: Record<string, string> = {
  critical: "严重告警",
  warning: "预警告警",
  info: "提示告警",
};

const distributionItems = computed(() =>
  distribution.value.map((item, index) => ({
    key: item.key,
    label: levelLabelMap[item.key] ?? item.key,
    count: item.count,
    recentCount: item.recent_count,
    color: chartTokens.value.pieColors[index] ?? chartTokens.value.pieColors[0],
  })),
);

const totalCount = computed(() =>
  distributionItems.value.reduce((sum, item) => sum + item.count, 0),
);
const hasDistributionData = computed(() => distributionItems.value.length > 0 && totalCount.value > 0);

const dominantLabel = computed(() => {
  const dominant = distributionItems.value.reduce<(typeof distributionItems.value)[number] | null>(
    (peak, item) => {
      if (!peak || item.count > peak.count) {
        return item;
      }
      return peak;
    },
    null,
  );

  return dominant ? `主要类型 ${dominant.label}` : "暂无分类数据";
});

const pieOption = computed(() => ({
  tooltip: { trigger: "item" },
  legend: {
    bottom: "0%",
    left: "center",
    itemStyle: { borderWidth: 0 },
    textStyle: { color: chartTokens.value.legendText },
  },
  series: [
    {
      type: "pie",
      radius: ["50%", "76%"],
      center: ["50%", "42%"],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: chartTokens.value.border,
        borderWidth: 1,
      },
      label: { show: false, position: "center" },
      emphasis: {
        label: {
          show: true,
          fontSize: 14,
          fontWeight: "bold",
          formatter: ({ name, value }: { name: string; value: number }) => `${name}\n${value}`,
        },
      },
      labelLine: { show: false },
      color: chartTokens.value.pieColors,
      data: distributionItems.value.map(item => ({
        value: item.count,
        name: item.label,
      })),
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
    distribution.value = overview.monitor?.alarm_level_breakdown ?? [];
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载告警分类失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.alarm-distribution-layout {
  display: grid;
  gap: 10px;
  align-items: stretch;
}

.alarm-distribution-chart {
  width: 100%;
  min-height: 320px;
}

.alarm-distribution-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  color: var(--color-text-secondary);
  font-size: 12px;
  font-weight: 600;
}

.alarm-distribution-layout :deep(.base-empty-state) {
  min-height: 156px;
  padding-block: 22px;
}
</style>
