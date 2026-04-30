<template>
  <section class="module-stack home-dashboard">
    <!-- 欢迎卡片 -->
    <div class="page-card welcome-card">
      <div class="welcome-left">
        <BaseAvatar :seed="displayName" :size="56" fallback="initials" />
        <div class="welcome-text">
          <h2 class="welcome-greeting">{{ greeting }}，{{ displayName }}，今天又是充满活力的一天！</h2>
          <p class="welcome-subtitle">{{ t('home.welcome.subtitle') }}</p>
        </div>
      </div>
      <div class="welcome-right">
        <div class="welcome-stat">
          <span class="welcome-stat-label">{{ t('home.stats.users') }}</span>
          <span class="welcome-stat-value">{{ userCount }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-label">{{ t('home.stats.roles') }}</span>
          <span class="welcome-stat-value">{{ roleCount }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-label">{{ t('home.stats.menus') }}</span>
          <span class="welcome-stat-value">{{ menuCount }}</span>
        </div>
      </div>
    </div>

    <!-- 彩色指标卡片 -->
    <div class="metric-grid">
      <article class="metric-card metric-card-pink">
        <div class="metric-icon-wrap">
          <Icon icon="carbon:chart-bar" width="24" height="24" />
        </div>
        <div class="metric-info">
          <span class="metric-label">访问量</span>
          <strong class="metric-value">9,725</strong>
        </div>
      </article>
      <article class="metric-card metric-card-purple">
        <div class="metric-icon-wrap">
          <Icon icon="carbon:currency-yen" width="24" height="24" />
        </div>
        <div class="metric-info">
          <span class="metric-label">成交额</span>
          <strong class="metric-value">$1,026</strong>
        </div>
      </article>
      <article class="metric-card metric-card-blue">
        <div class="metric-icon-wrap">
          <Icon icon="carbon:document-download" width="24" height="24" />
        </div>
        <div class="metric-info">
          <span class="metric-label">下载量</span>
          <strong class="metric-value">970,925</strong>
        </div>
      </article>
      <article class="metric-card metric-card-orange">
        <div class="metric-icon-wrap">
          <Icon icon="carbon:registered-trademark" width="24" height="24" />
        </div>
        <div class="metric-info">
          <span class="metric-label">成交量</span>
          <strong class="metric-value">9,527</strong>
        </div>
      </article>
    </div>

    <!-- 图表区域 -->
    <div class="content-grid">
      <section class="page-card chart-card">
        <div class="chart-body">
          <v-chart class="trend-chart" :option="lineOption" autoresize />
        </div>
      </section>

      <section class="page-card chart-card">
        <div class="chart-body">
          <v-chart class="donut-chart-echarts" :option="pieOption" autoresize />
        </div>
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

// 通用框架级模拟数据
const userCount = 12;
const roleCount = 5;
const menuCount = 28;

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
  grid: { top: 40, right: 20, bottom: 24, left: 50 },
  tooltip: { trigger: "axis" },
  legend: {
    data: ["下载量", "注册量"],
    top: 0,
    textStyle: { color: "#64748b" },
  },
  xAxis: {
    type: "category",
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
      name: "下载量",
      type: "line",
      data: downloadValues,
      smooth: true,
      symbol: "circle",
      symbolSize: 6,
      lineStyle: { color: "#818cf8", width: 2 },
      itemStyle: { color: "#818cf8" },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: "rgba(129, 140, 248, 0.35)" },
            { offset: 1, color: "rgba(129, 140, 248, 0.02)" },
          ],
        },
      },
    },
    {
      name: "注册量",
      type: "line",
      data: registerValues,
      smooth: true,
      symbol: "circle",
      symbolSize: 6,
      lineStyle: { color: "#2dd4bf", width: 2 },
      itemStyle: { color: "#2dd4bf" },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: "rgba(45, 212, 191, 0.35)" },
            { offset: 1, color: "rgba(45, 212, 191, 0.02)" },
          ],
        },
      },
    },
  ],
}));

const pieOption = computed(() => ({
  tooltip: { trigger: "item" },
  series: [
    {
      type: "pie",
      radius: ["45%", "75%"],
      center: ["50%", "50%"],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 8,
        borderColor: "#fff",
        borderWidth: 2,
      },
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 14, fontWeight: "bold" },
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: "rgba(0, 0, 0, 0.2)",
        },
      },
      data: [
        { value: 1048, name: "搜索引擎", itemStyle: { color: "#60a5fa" } },
        { value: 735, name: "直接访问", itemStyle: { color: "#2dd4bf" } },
        { value: 580, name: "邮件营销", itemStyle: { color: "#fbbf24" } },
        { value: 484, name: "联盟广告", itemStyle: { color: "#a78bfa" } },
        { value: 300, name: "视频广告", itemStyle: { color: "#f472b6" } },
      ],
    },
  ],
}));
</script>

<style scoped>
.home-dashboard {
  --chart-grid-color: #e2e8f0;
  --chart-line-color: #646cff;
  --chart-dot-color: #646cff;
}

.welcome-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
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
  font-weight: 700;
  color: var(--color-text-primary);
}

.welcome-subtitle {
  margin: 0;
  font-size: 13px;
  color: var(--color-text-secondary);
}

.welcome-right {
  display: flex;
  gap: 32px;
  flex-wrap: wrap;
}

.welcome-stat {
  display: grid;
  gap: 2px;
  text-align: center;
  min-width: 64px;
}

.welcome-stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--color-text-primary);
  line-height: 1.2;
}

.welcome-stat-label {
  font-size: 12px;
  color: var(--color-text-muted);
  font-weight: 500;
}

/* 彩色指标卡片 */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.metric-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  border-radius: var(--radius-md, 14px);
  color: #fff;
  position: relative;
  overflow: hidden;
}

.metric-card-pink {
  background: linear-gradient(135deg, #ec4899 0%, #db2777 100%);
}

.metric-card-purple {
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
}

.metric-card-blue {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.metric-card-orange {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.metric-icon-wrap {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(4px);
  flex-shrink: 0;
}

.metric-info {
  display: grid;
  gap: 4px;
}

.metric-label {
  font-size: 13px;
  opacity: 0.9;
  font-weight: 500;
}

.metric-value {
  font-size: 28px;
  font-weight: 700;
  line-height: 1.1;
}

/* 图表区域 */
.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}

.chart-card {
  padding: 16px;
}

.chart-body {
  min-height: 300px;
}

.trend-chart {
  width: 100%;
  height: 300px;
}

.donut-chart-echarts {
  width: 100%;
  height: 300px;
}
</style>
