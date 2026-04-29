<template>
  <section class="module-stack home-dashboard">
    <!-- 欢迎卡片 -->
    <div class="page-card welcome-card">
      <div class="welcome-left">
        <div class="welcome-avatar">
          <BaseAvatar :seed="displayName" :size="48" fallback="initials" />
        </div>
        <div class="welcome-text">
          <h2 class="welcome-greeting">{{ greeting }}，{{ displayName }}</h2>
          <p class="welcome-subtitle">{{ t('home.welcome.subtitle') }}</p>
        </div>
      </div>
      <div class="welcome-right">
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ userCount }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.users') }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ roleCount }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.roles') }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ menuCount }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.menus') }}</span>
        </div>
      </div>
    </div>

    <!-- 指标卡片 -->
    <div class="metric-grid">
      <article class="metric-card summary-card-accent">
        <Icon icon="carbon:group" width="20" height="20" class="metric-icon" />
        <span class="metric-label">{{ t('home.metrics.users') }}</span>
        <strong class="metric-value">{{ userCount }}</strong>
        <p class="metric-note">{{ t('home.metrics.usersNote') }}</p>
      </article>
      <article class="metric-card">
        <Icon icon="carbon:user-role" width="20" height="20" class="metric-icon" />
        <span class="metric-label">{{ t('home.metrics.roles') }}</span>
        <strong class="metric-value">{{ roleCount }}</strong>
        <p class="metric-note">{{ t('home.metrics.rolesNote') }}</p>
      </article>
      <article class="metric-card metric-card-alert">
        <Icon icon="carbon:menu" width="20" height="20" class="metric-icon" />
        <span class="metric-label">{{ t('home.metrics.menus') }}</span>
        <strong class="metric-value">{{ menuCount }}</strong>
        <p class="metric-note">{{ t('home.metrics.menusNote') }}</p>
      </article>
      <article class="metric-card">
        <Icon icon="carbon:settings-adjust" width="20" height="20" class="metric-icon" />
        <span class="metric-label">{{ t('home.metrics.configs') }}</span>
        <strong class="metric-value">{{ configCount }}</strong>
        <p class="metric-note">{{ t('home.metrics.configsNote') }}</p>
      </article>
    </div>

    <!-- 图表区域 -->
    <div class="content-grid">
      <section class="page-card chart-card">
        <div class="section-heading">
          <div>
            <h2>{{ t('home.charts.loginTrend') }}</h2>
            <p>{{ t('home.charts.loginTrendDescription') }}</p>
          </div>
        </div>
        <div class="chart-body">
          <v-chart class="trend-chart" :option="lineOption" autoresize />
        </div>
      </section>

      <section class="page-card chart-card">
        <div class="section-heading">
          <div>
            <h2>{{ t('home.charts.moduleDistribution') }}</h2>
            <p>{{ t('home.charts.moduleDistributionDescription') }}</p>
          </div>
        </div>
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
const configCount = 16;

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

const trendValues = [8, 12, 6, 15, 10, 18, 11];

const lineOption = computed(() => ({
  grid: { top: 16, right: 16, bottom: 24, left: 40 },
  tooltip: { trigger: "axis" },
  xAxis: {
    type: "category",
    data: trendLabels.value,
    axisLine: { lineStyle: { color: "var(--color-text-muted)" } },
    axisLabel: { color: "var(--color-text-secondary)" },
  },
  yAxis: {
    type: "value",
    splitLine: { lineStyle: { color: "var(--color-border-default)" } },
    axisLabel: { color: "var(--color-text-secondary)" },
  },
  series: [
    {
      type: "line",
      data: trendValues,
      smooth: true,
      symbol: "circle",
      symbolSize: 8,
      lineStyle: { color: "var(--color-primary)", width: 3 },
      itemStyle: { color: "var(--color-primary)" },
      areaStyle: {
        color: {
          type: "linear",
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: "color-mix(in srgb, var(--color-primary) 30%, transparent)" },
            { offset: 1, color: "color-mix(in srgb, var(--color-primary) 4%, transparent)" },
          ],
        },
      },
    },
  ],
}));

const pieOption = computed(() => ({
  tooltip: { trigger: "item" },
  legend: {
    orient: "vertical",
    right: 10,
    top: "center",
    textStyle: { color: "var(--color-text-secondary)" },
  },
  series: [
    {
      type: "pie",
      radius: ["50%", "75%"],
      center: ["35%", "50%"],
      avoidLabelOverlap: false,
      label: { show: false },
      emphasis: {
        label: { show: true, fontSize: 16, fontWeight: "bold", color: "var(--color-text-primary)" },
      },
      data: [
        { value: 8, name: t("home.modules.system"), itemStyle: { color: "var(--color-primary)" } },
        { value: 6, name: t("home.modules.monitor"), itemStyle: { color: "var(--color-success)" } },
        { value: 4, name: t("home.modules.platform"), itemStyle: { color: "var(--color-info)" } },
        { value: 2, name: t("home.modules.plugin"), itemStyle: { color: "var(--color-warning)" } },
      ],
    },
  ],
}));
</script>

<style scoped>
.home-dashboard {
  --chart-grid-color: color-mix(in srgb, var(--color-text-muted) 16%, transparent);
  --chart-line-color: var(--color-primary);
  --chart-dot-color: var(--color-primary);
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

.welcome-avatar {
  display: grid;
  place-items: center;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: var(--color-primary-soft);
  color: var(--color-primary);
}

.welcome-text {
  display: grid;
  gap: 2px;
}

.welcome-greeting {
  margin: 0;
  font-size: 20px;
  font-weight: 800;
  color: var(--color-text-primary);
}

.welcome-subtitle {
  margin: 0;
  font-size: 13px;
  color: var(--color-text-secondary);
}

.welcome-right {
  display: flex;
  gap: 24px;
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
  font-weight: 800;
  color: var(--color-text-primary);
  line-height: 1.1;
}

.welcome-stat-label {
  font-size: 12px;
  color: var(--color-text-muted);
  font-weight: 500;
}

/* 指标卡片 */
.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.metric-card {
  display: grid;
  gap: 6px;
  padding: 18px;
  border-radius: var(--radius-md, 14px);
  background: var(--color-bg-surface);
  border: 1px solid var(--color-border-default);
  position: relative;
  overflow: hidden;
}

.metric-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--color-border-default);
}

.summary-card-accent::before {
  background: var(--color-primary);
}

.metric-card-alert::before {
  background: var(--color-status-warning, #f59e0b);
}

.metric-icon {
  color: var(--color-text-muted);
  margin-bottom: 4px;
}

.metric-label {
  font-size: 13px;
  color: var(--color-text-secondary);
  font-weight: 600;
}

.metric-value {
  font-size: 28px;
  font-weight: 800;
  color: var(--color-text-primary);
  line-height: 1.1;
}

.metric-note {
  margin: 0;
  font-size: 12px;
  color: var(--color-text-muted);
}

/* 图表区域 */
.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}

.chart-card {
  padding: 20px;
}

.section-heading {
  margin-bottom: 16px;
}

.section-heading h2 {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.section-heading p {
  margin: 4px 0 0;
  font-size: 13px;
  color: var(--color-text-muted);
}

.chart-body {
  min-height: 260px;
}

.trend-chart {
  width: 100%;
  height: 260px;
}

.donut-chart-echarts {
  width: 100%;
  height: 260px;
}
</style>
