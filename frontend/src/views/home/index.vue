<template>
  <section class="module-stack home-dashboard">
    <!-- 欢迎卡片 -->
    <div class="page-card welcome-card">
      <div class="welcome-left">
        <div class="welcome-avatar">
          <svg viewBox="0 0 48 48" width="48" height="48" fill="none">
            <circle cx="24" cy="24" r="23" stroke="currentColor" stroke-width="1.5" opacity="0.2" />
            <circle cx="24" cy="18" r="8" fill="currentColor" opacity="0.12" />
            <path d="M10 40c0-7.7 6.3-14 14-14s14 6.3 14 14" stroke="currentColor" stroke-width="1.5" opacity="0.2" />
          </svg>
        </div>
        <div class="welcome-text">
          <h2 class="welcome-greeting">{{ greeting }}，{{ displayName }}</h2>
          <p class="welcome-subtitle">{{ t('home.welcome.subtitle') }}</p>
        </div>
      </div>
      <div class="welcome-right">
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ onlineDevices }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.onlineDevices') }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ pendingAlarms }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.pendingAlarms') }}</span>
        </div>
        <div class="welcome-stat">
          <span class="welcome-stat-value">{{ uptimeDays }}</span>
          <span class="welcome-stat-label">{{ t('home.stats.uptimeDays') }}</span>
        </div>
      </div>
    </div>

    <!-- 指标卡片 -->
    <div class="metric-grid">
      <article class="metric-card summary-card-accent">
        <span class="metric-label">{{ t('home.metrics.totalDevices') }}</span>
        <strong class="metric-value">{{ totalDevices }}</strong>
        <p class="metric-note">{{ t('home.metrics.totalDevicesNote') }}</p>
      </article>
      <article class="metric-card">
        <span class="metric-label">{{ t('home.metrics.onlineDevices') }}</span>
        <strong class="metric-value">{{ onlineDevices }}</strong>
        <p class="metric-note">{{ t('home.metrics.onlineDevicesNote') }}</p>
      </article>
      <article class="metric-card metric-card-alert">
        <span class="metric-label">{{ t('home.metrics.todayAlarms') }}</span>
        <strong class="metric-value">{{ todayAlarms }}</strong>
        <p class="metric-note">{{ t('home.metrics.todayAlarmsNote') }}</p>
      </article>
      <article class="metric-card">
        <span class="metric-label">{{ t('home.metrics.datasources') }}</span>
        <strong class="metric-value">{{ datasourceCount }}</strong>
        <p class="metric-note">{{ t('home.metrics.datasourcesNote') }}</p>
      </article>
    </div>

    <!-- 图表区域 -->
    <div class="content-grid">
      <section class="page-card chart-card">
        <div class="section-heading">
          <div>
            <h2>{{ t('home.charts.alarmTrend') }}</h2>
            <p>{{ t('home.charts.alarmTrendDescription') }}</p>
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
              :points="alarmTrendPoints"
            />
            <!-- 数据点 -->
            <circle
              v-for="(point, index) in alarmTrendPointsList"
              :key="index"
              class="line-chart-dot"
              :cx="point.x"
              :cy="point.y"
              r="3.5"
            />
            <!-- X轴标签 -->
            <g class="chart-labels">
              <text
                v-for="(label, index) in alarmTrendLabels"
                :key="index"
                class="chart-label"
                :x="(index / (alarmTrendLabels.length - 1)) * 380 + 10"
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
            <h2>{{ t('home.charts.deviceStatus') }}</h2>
            <p>{{ t('home.charts.deviceStatusDescription') }}</p>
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
            <text x="80" y="74" text-anchor="middle" class="donut-center-value">{{ totalDevices }}</text>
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

// 模拟数据
const totalDevices = 128;
const onlineDevices = 112;
const todayAlarms = 7;
const datasourceCount = 24;
const pendingAlarms = 3;
const uptimeDays = 89;

// 近7天告警趋势（模拟数据）
const alarmTrendData = [12, 8, 15, 6, 10, 18, 7];
const alarmTrendLabels = computed(() => {
  const days: string[] = [];
  for (let i = 6; i >= 0; i--) {
    const d = new Date();
    d.setDate(d.getDate() - i);
    days.push(`${d.getMonth() + 1}/${d.getDate()}`);
  }
  return days;
});

const alarmTrendPointsList = computed(() => {
  const max = Math.max(...alarmTrendData, 1);
  const width = 400;
  const height = 180;
  const paddingX = 10;
  const chartWidth = width - paddingX * 2;
  const chartHeight = height - 20;

  return alarmTrendData.map((value, index) => {
    const x = paddingX + (index / (alarmTrendData.length - 1)) * chartWidth;
    const y = chartHeight - (value / max) * chartHeight + 2;
    return { x, y };
  });
});

const alarmTrendPoints = computed(() =>
  alarmTrendPointsList.value.map((p) => `${p.x},${p.y}`).join(" "),
);

// 环形图数据（设备状态分布）
const deviceStatusData = [
  { label: t("home.status.online"), value: 112, color: "var(--color-success)" },
  { label: t("home.status.offline"), value: 8, color: "var(--color-text-muted)" },
  { label: t("home.status.maintenance"), value: 5, color: "var(--color-warning)" },
  { label: t("home.status.alarm"), value: 3, color: "var(--color-danger)" },
];

const totalStatus = deviceStatusData.reduce((sum, item) => sum + item.value, 0);
const circumference = 2 * Math.PI * 60;

const donutSegments = computed(() => {
  let offset = 0;
  return deviceStatusData.map((item) => {
    const ratio = item.value / totalStatus;
    const dashArray = `${circumference * ratio} ${circumference * (1 - ratio)}`;
    const dashOffset = -offset;
    offset += circumference * ratio;
    return { dashArray, dashOffset, color: item.color };
  });
});

const donutLegend = computed(() =>
  deviceStatusData.map((item) => ({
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
  text-align: right;
}

.welcome-stat-value {
  font-size: 22px;
  font-weight: 800;
  color: var(--color-text-primary);
  line-height: 1.2;
}

.welcome-stat-label {
  font-size: 12px;
  color: var(--color-text-muted);
  font-weight: 600;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.content-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 18px;
}

.chart-card {
  min-width: 0;
}

.chart-body {
  margin-top: 16px;
}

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
  fill: var(--color-surface);
  stroke: var(--chart-dot-color);
  stroke-width: 2;
}

.chart-label {
  fill: var(--color-text-muted);
  font-size: 11px;
  font-weight: 600;
}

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
  font-size: 28px;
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
  flex: 1;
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
  border-radius: 50%;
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

@media (max-width: 640px) {
  .welcome-card {
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-right {
    width: 100%;
    justify-content: space-between;
  }

  .welcome-stat {
    text-align: left;
  }

  .donut-chart-body {
    flex-direction: column;
    align-items: center;
  }
}
</style>
