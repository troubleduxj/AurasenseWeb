<template>
  <section class="home-chart-widget">
    <header class="home-chart-widget__header">
      <div>
        <p class="home-chart-widget__eyebrow">Insight</p>
        <h3 class="home-chart-widget__title">趋势分析</h3>
        <p class="home-chart-widget__description">展示最近 7 天的趋势变化，可替换为设备采集量、告警量或业务增长曲线。</p>
      </div>
    </header>
    <v-chart class="home-chart-widget__canvas home-chart-widget__canvas-line" :option="lineOption" autoresize />
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useThemeContext } from "@monitor-platform/ui";
import { use } from "echarts/core";
import { LineChart } from "echarts/charts";
import { GridComponent, LegendComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import VChart from "vue-echarts";

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent]);

const { t } = useI18n();
const { preset, isDark } = useThemeContext();

const isIndustrialTheme = computed(() => preset.value === "industrial-blue");

const chartTokens = computed(() => {
  if (isIndustrialTheme.value) {
    if (isDark.value) {
      return {
        legendText: "#9db4cb",
        axisLine: "rgba(143, 191, 240, 0.18)",
        axisLabel: "#7f95aa",
        splitLine: "rgba(143, 191, 240, 0.08)",
        pointerLabel: "#17324b",
        series: [
          { line: "#6ca3e1", areaStart: "rgba(108, 163, 225, 0.36)", areaEnd: "rgba(108, 163, 225, 0.02)" },
          { line: "#46b39d", areaStart: "rgba(70, 179, 157, 0.30)", areaEnd: "rgba(70, 179, 157, 0.02)" },
        ],
      };
    }

    return {
      legendText: "#597087",
      axisLine: "rgba(47, 108, 174, 0.18)",
      axisLabel: "#7a8fa4",
      splitLine: "rgba(47, 108, 174, 0.10)",
      pointerLabel: "#365c84",
      series: [
        { line: "#3c84cf", areaStart: "rgba(60, 132, 207, 0.32)", areaEnd: "rgba(60, 132, 207, 0.03)" },
        { line: "#35a091", areaStart: "rgba(53, 160, 145, 0.28)", areaEnd: "rgba(53, 160, 145, 0.03)" },
      ],
    };
  }

  return {
    legendText: "#64748b",
    axisLine: "#e2e8f0",
    axisLabel: "#94a3b8",
    splitLine: "#f1f5f9",
    pointerLabel: "#6a7985",
    series: [
      { line: "#8e9dff", areaStart: "#8e9dff", areaEnd: "#fff" },
      { line: "#26deca", areaStart: "#26deca", areaEnd: "#fff" },
    ],
  };
});

const trendLabels = computed(() => {
  const days: string[] = [];
  for (let i = 6; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    days.push(`${d.getMonth() + 1}/${d.getDate()}`);
  }
  return days;
});

const downloadValues = [4500, 6200, 5800, 7200, 4900, 6300, 7100];
const registerValues = [6800, 8200, 9300, 8600, 7200, 7800, 8500];

const lineOption = computed(() => ({
  tooltip: {
    trigger: "axis",
    axisPointer: {
      type: "cross",
      label: { backgroundColor: chartTokens.value.pointerLabel },
    },
  },
  legend: {
    data: [t("home.charts.downloadCount", "下载量"), t("home.charts.registerCount", "注册量")],
    top: 0,
    textStyle: { color: chartTokens.value.legendText },
  },
  grid: { top: 48, right: 16, bottom: 20, left: 40 },
  xAxis: {
    type: "category",
    boundaryGap: false,
    data: trendLabels.value,
    axisLine: { lineStyle: { color: chartTokens.value.axisLine } },
    axisLabel: { color: chartTokens.value.axisLabel },
  },
  yAxis: {
    type: "value",
    splitLine: { lineStyle: { color: chartTokens.value.splitLine } },
    axisLabel: { color: chartTokens.value.axisLabel },
  },
  series: [
    {
      name: t("home.charts.downloadCount", "下载量"),
      type: "line",
      smooth: true,
      stack: "Total",
      symbol: "circle",
      symbolSize: 6,
      lineStyle: { color: chartTokens.value.series[0].line, width: 2 },
      itemStyle: { color: chartTokens.value.series[0].line },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0.12, color: chartTokens.value.series[0].areaStart },
            { offset: 1, color: chartTokens.value.series[0].areaEnd },
          ],
        },
      },
      emphasis: { focus: "series" },
      data: downloadValues,
    },
    {
      name: t("home.charts.registerCount", "注册量"),
      type: "line",
      smooth: true,
      stack: "Total",
      symbol: "circle",
      symbolSize: 6,
      lineStyle: { color: chartTokens.value.series[1].line, width: 2 },
      itemStyle: { color: chartTokens.value.series[1].line },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0.12, color: chartTokens.value.series[1].areaStart },
            { offset: 1, color: chartTokens.value.series[1].areaEnd },
          ],
        },
      },
      emphasis: { focus: "series" },
      data: registerValues,
    },
  ],
}));
</script>

<style scoped>
.home-chart-widget {
  display: grid;
  gap: 16px;
  height: 100%;
  padding: 20px 22px 16px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: var(--workbench-widget-radius, 22px);
  background: var(--workbench-widget-bg, var(--color-bg-surface));
  box-shadow: var(--workbench-widget-shadow, var(--panel-shadow));
}

.home-chart-widget__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.home-chart-widget__eyebrow {
  margin: 0 0 4px;
  color: var(--workbench-accent-color, var(--color-action-primary));
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.home-chart-widget__title {
  margin: 0;
  color: var(--color-text-primary);
  font-size: 18px;
}

.home-chart-widget__description {
  margin: 6px 0 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.home-chart-widget__canvas {
  width: 100%;
  min-height: 300px;
}

:global(:root[data-theme="enterprise-pro"] .home-chart-widget) {
  gap: 12px;
  padding: 18px 20px 14px;
  border-color: rgba(206, 218, 232, 0.72);
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(249, 251, 255, 0.98) 100%);
  box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
}

:global(:root[data-theme="enterprise-pro"] .home-chart-widget__eyebrow) {
  display: inline-flex;
  align-items: center;
  min-height: 22px;
  padding: 0 10px;
  border: 1px solid rgba(198, 214, 241, 0.9);
  border-radius: 999px;
  background: rgba(244, 248, 255, 0.98);
  letter-spacing: 0.12em;
}

:global(:root[data-theme="enterprise-pro"] .home-chart-widget__title) {
  font-size: 17px;
  font-weight: 800;
}

:global(:root[data-theme="enterprise-pro"] .home-chart-widget__description) {
  margin-top: 6px;
  font-size: 12px;
}

:global(:root[data-theme="enterprise-pro"] .home-chart-widget__canvas) {
  min-height: 248px;
}
</style>
