<template>
  <section class="home-chart-widget">
    <header class="home-chart-widget__header">
      <div>
        <p class="home-chart-widget__eyebrow">Insight</p>
        <h3 class="home-chart-widget__title">来源分布</h3>
        <p class="home-chart-widget__description">适合作为告警来源、设备类别、渠道贡献等分布型业务指标容器。</p>
      </div>
    </header>
    <v-chart class="home-chart-widget__canvas home-chart-widget__canvas-pie" :option="pieOption" autoresize />
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useThemeContext } from "@monitor-platform/ui";
import { use } from "echarts/core";
import { PieChart } from "echarts/charts";
import { LegendComponent, TooltipComponent } from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import VChart from "vue-echarts";

use([CanvasRenderer, PieChart, TooltipComponent, LegendComponent]);

const { t } = useI18n();
const { preset, isDark } = useThemeContext();

const isIndustrialTheme = computed(() => preset.value === "industrial-blue");

const pieTokens = computed(() => {
  if (isIndustrialTheme.value) {
    return isDark.value
      ? {
          legendText: "#9db4cb",
          pieColors: ["#6ca3e1", "#4a8fd4", "#46b39d", "#e2a646"],
          pieBorder: "#102132",
        }
      : {
          legendText: "#597087",
          pieColors: ["#3c84cf", "#5f9fde", "#35a091", "#dba548"],
          pieBorder: "#f4f8fc",
        };
  }

  return {
    legendText: "#64748b",
    pieColors: ["#5da8ff", "#8e9dff", "#fedc69", "#26deca"],
    pieBorder: "#fff",
  };
});

const pieOption = computed(() => ({
  tooltip: { trigger: "item" },
  legend: {
    bottom: "0%",
    left: "center",
    itemStyle: { borderWidth: 0 },
    textStyle: { color: pieTokens.value.legendText },
  },
  series: [
    {
      type: "pie",
      radius: ["48%", "76%"],
      center: ["50%", "42%"],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: pieTokens.value.pieBorder,
        borderWidth: 1,
      },
      label: { show: false, position: "center" },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: "bold" },
      },
      labelLine: { show: false },
      color: pieTokens.value.pieColors,
      data: [
        { value: 1048, name: t("home.pie.searchEngine", "搜索引擎") },
        { value: 735, name: t("home.pie.directAccess", "直接访问") },
        { value: 580, name: t("home.pie.emailMarketing", "邮件营销") },
        { value: 484, name: t("home.pie.affiliateAd", "联盟广告") },
      ],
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
