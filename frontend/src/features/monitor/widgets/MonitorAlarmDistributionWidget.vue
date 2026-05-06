<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.deviceAlarmDistribution.title')"
    :description="t('dashboard.widgets.deviceAlarmDistribution.description')"
    :link-label="t('dashboard.widgets.deviceAlarmDistribution.linkLabel')"
    link-to="/monitor/alarm/monitoring"
    :status-message="loading ? t('dashboard.widgets.deviceAlarmDistribution.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="alarm-distribution-layout">
      <template v-if="hasDistributionData">
        <v-chart class="alarm-distribution-chart" :option="pieOption" autoresize />
        <div class="alarm-distribution-meta">
          <span>{{ t("dashboard.widgets.deviceAlarmDistribution.activeCount", { count: totalCount }) }}</span>
          <span>{{ dominantLabel }}</span>
        </div>
      </template>
      <BaseEmptyState
        v-else
        compact
        tone="muted"
        :title="t('dashboard.widgets.deviceAlarmDistribution.empty.title')"
        :message="t('dashboard.widgets.deviceAlarmDistribution.empty.message')"
        :description="t('dashboard.widgets.deviceAlarmDistribution.empty.description')"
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
import { useI18n } from "vue-i18n";

import {
  fetchWorkbenchOverview,
  type WorkbenchOverviewAlarmLevelBreakdownItem,
} from "@/api/system/workbench";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import { useMonitorChartTokens } from "./monitorChartTokens";

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent]);

const { t } = useI18n();
const chartTokens = useMonitorChartTokens();

const loading = ref(true);
const errorMessage = ref("");
const distribution = ref<WorkbenchOverviewAlarmLevelBreakdownItem[]>([]);

const levelLabelMap: Record<string, string> = {
  critical: t("dashboard.widgets.deviceAlarmDistribution.levels.critical"),
  warning: t("dashboard.widgets.deviceAlarmDistribution.levels.warning"),
  info: t("dashboard.widgets.deviceAlarmDistribution.levels.info"),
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

  return dominant
    ? t("dashboard.widgets.deviceAlarmDistribution.dominant", { label: dominant.label })
    : t("dashboard.widgets.deviceAlarmDistribution.noData");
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
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.deviceAlarmDistribution.loadError");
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
