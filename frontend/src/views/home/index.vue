<template>
  <section class="home-dashboard">
    <!-- 欢迎卡片 -->
    <div class="home-card welcome-card">
      <div class="welcome-left">
        <BaseAvatar :seed="displayName" :size="56" fallback="initials" />
        <div class="welcome-text">
          <h2 class="welcome-greeting">{{ greeting }}，{{ displayName }}</h2>
          <p class="welcome-subtitle">{{ t('home.welcome.subtitle') }}</p>
        </div>
      </div>
      <div class="welcome-right">
        <div v-for="stat in welcomeStats" :key="stat.label" class="welcome-stat">
          <span class="welcome-stat-value">{{ stat.value }}</span>
          <span class="welcome-stat-label">{{ stat.label }}</span>
        </div>
      </div>
    </div>

    <!-- 彩色指标卡片 -->
    <div class="metric-grid">
      <article
        v-for="card in metricCards"
        :key="card.key"
        class="metric-card"
        :style="{ background: card.gradient }"
      >
        <div class="metric-title">{{ card.title }}</div>
        <div class="metric-body">
          <Icon :icon="card.icon" width="28" height="28" />
          <span class="metric-value">{{ card.value }}</span>
        </div>
      </article>
    </div>

    <!-- 图表区域 -->
    <div class="chart-grid">
      <section class="home-card chart-card">
        <v-chart class="trend-chart" :option="lineOption" autoresize />
      </section>
      <section class="home-card chart-card">
        <v-chart class="donut-chart-echarts" :option="pieOption" autoresize />
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { Icon } from "@iconify/vue";
import BaseAvatar from "@/components/common/BaseAvatar.vue";
import { use } from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { LineChart, PieChart } from "echarts/charts";
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
} from "echarts/components";
import VChart from "vue-echarts";
import { useAuthStore } from "@/store/auth";

use([CanvasRenderer, LineChart, PieChart, GridComponent, TooltipComponent, LegendComponent]);

const { t } = useI18n();
const authStore = useAuthStore();

const displayName = computed(() => authStore.displayName || t("common.userFallback", "用户"));

const greeting = computed(() => {
  const hour = new Date().getHours();
  if (hour < 12) return t("home.greeting.morning");
  if (hour < 18) return t("home.greeting.afternoon");
  return t("home.greeting.evening");
});

const welcomeStats = [
  { label: t("home.stats.users"), value: 12 },
  { label: t("home.stats.roles"), value: 5 },
  { label: t("home.stats.menus"), value: 28 },
];

const metricCards = [
  {
    key: "visitCount",
    title: t("home.cards.visitCount", "访问量"),
    value: "9,725",
    icon: "carbon:chart-bar",
    gradient: "linear-gradient(135deg, #ec4786 0%, #b955a4 100%)",
  },
  {
    key: "turnover",
    title: t("home.cards.turnover", "成交额"),
    value: "$1,026",
    icon: "carbon:currency-yen",
    gradient: "linear-gradient(135deg, #865ec0 0%, #5144b4 100%)",
  },
  {
    key: "downloadCount",
    title: t("home.cards.downloadCount", "下载量"),
    value: "970,925",
    icon: "carbon:document-download",
    gradient: "linear-gradient(135deg, #56cdf3 0%, #719de3 100%)",
  },
  {
    key: "dealCount",
    title: t("home.cards.dealCount", "成交量"),
    value: "9,527",
    icon: "carbon:registered-trademark",
    gradient: "linear-gradient(135deg, #fcbc25 0%, #f68057 100%)",
  },
];

// 近7天日期标签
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
      label: { backgroundColor: "#6a7985" },
    },
  },
  legend: {
    data: [t("home.charts.downloadCount", "下载量"), t("home.charts.registerCount", "注册量")],
    top: 0,
    textStyle: { color: "#64748b" },
  },
  grid: { top: 40, right: 20, bottom: 24, left: 50 },
  xAxis: {
    type: "category",
    boundaryGap: false,
    data: trendLabels.value,
    axisLine: { lineStyle: { color: "#e2e8f0" } },
    axisLabel: { color: "#94a3b8" },
  },
  yAxis: {
    type: "value",
    splitLine: { lineStyle: { color: "#f1f5f9" } },
    axisLabel: { color: "#94a3b8" },
  },
  series: [
    {
      name: t("home.charts.downloadCount", "下载量"),
      type: "line",
      smooth: true,
      stack: "Total",
      symbol: "circle",
      symbolSize: 6,
      lineStyle: { color: "#8e9dff", width: 2 },
      itemStyle: { color: "#8e9dff" },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0.25, color: "#8e9dff" },
            { offset: 1, color: "#fff" },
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
      lineStyle: { color: "#26deca", width: 2 },
      itemStyle: { color: "#26deca" },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0.25, color: "#26deca" },
            { offset: 1, color: "#fff" },
          ],
        },
      },
      emphasis: { focus: "series" },
      data: registerValues,
    },
  ],
}));

const pieOption = computed(() => ({
  tooltip: { trigger: "item" },
  legend: {
    bottom: "1%",
    left: "center",
    itemStyle: { borderWidth: 0 },
    textStyle: { color: "#64748b" },
  },
  series: [
    {
      type: "pie",
      radius: ["45%", "75%"],
      center: ["50%", "45%"],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: "#fff",
        borderWidth: 1,
      },
      label: { show: false, position: "center" },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: "bold" },
      },
      labelLine: { show: false },
      color: ["#5da8ff", "#8e9dff", "#fedc69", "#26deca"],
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
.home-dashboard {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* Soybean 风格卡片：纯白底、无 border、微圆角、淡阴影 */
.home-card {
  background: #ffffff;
  border-radius: 6px;
  padding: 20px;
  box-shadow: 0 1px 2px rgba(0, 21, 41, 0.06);
}

/* 欢迎卡片 */
.welcome-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.welcome-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.welcome-text {
  display: grid;
  gap: 4px;
}

.welcome-greeting {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #1f1f1f;
  line-height: 1.4;
}

.welcome-subtitle {
  margin: 0;
  font-size: 14px;
  color: #999;
  line-height: 1.4;
}

.welcome-right {
  display: flex;
  gap: 32px;
  flex-wrap: wrap;
}

.welcome-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  min-width: 64px;
}

.welcome-stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1f1f1f;
  line-height: 1.2;
}

.welcome-stat-label {
  font-size: 13px;
  color: #999;
  font-weight: 500;
}

/* 彩色指标卡片 */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.metric-card {
  display: flex;
  flex-direction: column;
  padding: 16px;
  border-radius: 6px;
  color: #ffffff;
  position: relative;
  overflow: hidden;
}

.metric-title {
  font-size: 14px;
  font-weight: 500;
  opacity: 0.92;
}

.metric-body {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-top: 12px;
}

.metric-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.1;
  color: #ffffff;
}

.metric-body > svg,
.metric-body :deep(svg) {
  color: #ffffff;
}

/* 图表区域 */
.chart-grid {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
}

.chart-card {
  padding: 16px 20px 20px;
}

.trend-chart {
  width: 100%;
  height: 300px;
}

.donut-chart-echarts {
  width: 100%;
  height: 300px;
}

/* 响应式 */
@media (max-width: 1024px) {
  .metric-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .chart-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 640px) {
  .welcome-card {
    flex-direction: column;
    align-items: flex-start;
  }
  .welcome-right {
    width: 100%;
    justify-content: space-around;
    gap: 16px;
  }
  .metric-grid {
    grid-template-columns: 1fr;
  }
}
</style>

