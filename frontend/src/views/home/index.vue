<template>
  <section class="module-stack home-dashboard">
    <!-- 欢迎卡片 -->
    <div class="page-card welcome-card">
      <div class="welcome-left">
        <div class="welcome-avatar">
          <Icon icon="carbon:user-avatar-filled" width="32" height="32" />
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
          <svg class="line-chart" viewBox="0 0 400 180" preserveAspectRatio="none">
            <!-- 网格线 -->
            <g class="chart-grid">
              <line x1="0" y1="0" x2="400" y2="0" />
              <line x1="0" y1="45" x2="400" y2="45" />
              <line x1="0" y1="90" x2="400" y2="90" />
              <line x1="0" y1="135" x2="400" y2="135" />
              <line x1="0" y1="180" x2="400" y2="180" />
            </g>
            <!-- 折线 -->
            <polyline
              class="line-chart-line"
              fill="none"
              stroke-width="2.5"
              stroke-linecap="round"
              stroke-linejoin="round"
              :points="loginTrendPoints"
            />
            <!-- 数据点 -->
            <circle
              v-for="(point, index) in loginTrendPointsList"
              :key="index"
              class="line-chart-dot"
              :cx="point.x"
              :cy="point.y"
              r="3.5"
            />
            <!-- X轴标签 -->
            <g class="chart-labels">
              <text
                v-for="(label, index) in loginTrendLabels"
                :key="index"
                class="chart-label"
                :x="(index / (loginTrendLabels.length - 1)) * 380 + 10"
                y="176"
                text-anchor="middle"
              >{{ label }}</text>
            </g>
          </svg>
        </div>
      </section>

      <section class="page-card chart-card">
        <div class="section-heading">
          <div>
            <h2>{{ t('home.charts.moduleDistribution') }}</h2>
            <p>{{ t('home.charts.moduleDistributionDescription') }}</p>
          </div>
        </div>
        <div class="chart-body donut-chart-body">
          <svg class="donut-chart" viewBox="0 0 160 160">
            <!-- 背景圆环 -->
            <circle
              cx="80"
              cy="80"
              r="60"
              fill="none"
              stroke="currentColor"
              stroke-width="20"
              opacity="0.08"
            />
            <!-- 各状态段 -->
            <circle
              v-for="(segment, index) in donutSegments"
              :key="index"
              cx="80"
              cy="80"
              r="60"
              fill="none"
              :stroke="segment.color"
              stroke-width="20"
              :stroke-dasharray="segment.dashArray"
              :stroke-dashoffset="segment.dashOffset"
              transform="rotate(-90 80 80)"
            />
            <!-- 中心文字 -->
            <text x="80" y="74" text-anchor="middle" class="donut-center-value">{{ totalModules }}</text>
            <text x="80" y="94" text-anchor="middle" class="donut-center-label">{{ t('home.charts.total') }}</text>
          </svg>
          <div class="donut-legend">
            <div v-for="(item, index) in donutLegend" :key="index" class="donut-legend-item">
              <span class="donut-legend-dot" :style="{ background: item.color }" />
              <span class="donut-legend-label">{{ item.label }}</span>
              <span class="donut-legend-value">{{ item.value }}</span>
            </div>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { Icon } from "@iconify/vue";
import { useAuthStore } from "@/store/auth";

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
const totalModules = 4;

// 近7天登录趋势（通用框架级模拟数据）
const loginTrendData = [8, 12, 6, 15, 10, 18, 11];
const loginTrendLabels = computed(() => {
  const days: string[] = [];
  for (let i = 6; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    days.push(`${d.getMonth() + 1}/${d.getDate()}`);
  }
  return days;
});

const loginTrendPointsList = computed(() => {
  const max = Math.max(...loginTrendData, 1);
  const width = 400;
  const height = 180;
  const paddingX = 10;
  const chartWidth = width - paddingX * 2;
  const chartHeight = height - 20;

  return loginTrendData.map((value, index) => {
    const x = paddingX + (index / (loginTrendData.length - 1)) * chartWidth;
    const y = chartHeight - (value / max) * chartHeight + 2;
    return { x, y };
  });
});

const loginTrendPoints = computed(() =>
  loginTrendPointsList.value.map((p) => `${p.x},${p.y}`).join(" "),
);

// 环形图数据（系统模块分布 - 通用框架级）
const moduleDistributionData = [
  { label: t("home.modules.system"), value: 8, color: "var(--color-primary)" },
  { label: t("home.modules.monitor"), value: 6, color: "var(--color-success)" },
  { label: t("home.modules.platform"), value: 4, color: "var(--color-info)" },
  { label: t("home.modules.plugin"), value: 2, color: "var(--color-warning)" },
];

const totalDistribution = moduleDistributionData.reduce((sum, item) => sum + item.value, 0);
const circumference = 2 * Math.PI * 60;

const donutSegments = computed(() => {
  let offset = 0;
  return moduleDistributionData.map((item) => {
    const ratio = item.value / totalDistribution;
    const dashArray = `${circumference * ratio} ${circumference * (1 - ratio)}`;
    const dashOffset = -offset;
    offset += circumference * ratio;
    return { dashArray, dashOffset, color: item.color };
  });
});

const donutLegend = computed(() =>
  moduleDistributionData.map((item) => ({
    label: item.label,
    value: item.value,
    color: item.color,
  })),
);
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
  min-height: 200px;
}

/* 折线图 */
.line-chart {
  width: 100%;
  height: 200px;
  overflow: visible;
}

.chart-grid line {
  stroke: var(--chart-grid-color);
  stroke-width: 1;
}

.line-chart-line {
  stroke: var(--chart-line-color);
}

.line-chart-dot {
  fill: var(--chart-dot-color);
  stroke: var(--color-bg-surface);
  stroke-width: 2;
}

.chart-label {
  fill: var(--color-text-muted);
  font-size: 11px;
}

/* 环形图 */
.donut-chart-body {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}

.donut-chart {
  width: 160px;
  height: 160px;
  flex-shrink: 0;
}

.donut-center-value {
  fill: var(--color-text-primary);
  font-size: 22px;
  font-weight: 800;
}

.donut-center-label {
  fill: var(--color-text-muted);
  font-size: 11px;
  font-weight: 600;
}

.donut-legend {
  display: grid;
  gap: 10px;
  min-width: 140px;
}

.donut-legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}

.donut-legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 3px;
  flex-shrink: 0;
}

.donut-legend-label {
  color: var(--color-text-secondary);
  flex: 1;
}

.donut-legend-value {
  color: var(--color-text-primary);
  font-weight: 700;
}
</style>
