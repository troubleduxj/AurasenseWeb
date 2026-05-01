<template>
  <WorkbenchWidgetShell
    eyebrow="Monitor"
    title="告警摘要"
    description="聚焦当前告警压力和最近异常事件，作为运维角色的第一观察点。"
    link-label="进入告警中心"
    link-to="/monitor/alarm/monitoring"
    :status-message="loading ? '正在加载告警数据...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
      <div class="alarm-summary-layout">
      <div class="summary-strip">
        <article class="summary-card summary-card-accent">
          <label>活动告警</label>
          <strong>{{ activeCount }}</strong>
          <p>当前仍处于活动中的告警记录。</p>
        </article>
        <article class="summary-card base-card-warning">
          <label>严重告警</label>
          <strong>{{ criticalCount }}</strong>
          <p>需要优先处理的严重级事件。</p>
        </article>
      </div>

      <div class="widget-list">
        <article v-for="alarm in recentAlarms" :key="alarm.id" class="widget-list-item">
          <div class="widget-list-topline">
            <strong>{{ alarm.message }}</strong>
            <span class="alarm-badge" :data-level="alarm.level">{{ alarmLevelMap[alarm.level] ?? alarm.level }}</span>
          </div>
          <p>{{ alarm.device_name || alarm.device_id }} · {{ formatDateTime(alarm.first_triggered_at) }}</p>
        </article>
        <div v-if="recentAlarms.length === 0" class="empty-list-state">
          <span>当前暂无可展示的告警记录。</span>
        </div>
      </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";

import {
  fetchWorkbenchOverview,
  type WorkbenchMonitorAlarmDigestItem,
} from "@/api/system/workbench";
import { formatDateTime } from "@/features/monitor/formatters";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const alarmLevelMap: Record<string, string> = {
  info: "提示",
  warning: "预警",
  critical: "严重",
};

const loading = ref(true);
const errorMessage = ref("");
const activeCount = ref(0);
const criticalCount = ref(0);
const recentAlarms = ref<WorkbenchMonitorAlarmDigestItem[]>([]);

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    activeCount.value = Number(overview.monitor?.active_alarm_count ?? 0);
    criticalCount.value = Number(
      overview.monitor?.alarm_level_breakdown?.find(item => item.key === "critical")?.count ?? 0,
    );
    recentAlarms.value = overview.monitor?.recent_alarms ?? [];
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载告警摘要失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.alarm-summary-layout {
  display: grid;
  gap: 14px;
}

.widget-list {
  display: grid;
  gap: 12px;
}

.widget-list-item {
  display: grid;
  gap: 6px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.widget-list-item strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.widget-list-item p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.widget-list-topline {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}

.alarm-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 52px;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.alarm-badge[data-level="critical"] {
  background: color-mix(in srgb, var(--color-status-danger) 16%, transparent);
  color: var(--color-status-danger);
}

.alarm-badge[data-level="warning"] {
  background: color-mix(in srgb, var(--color-status-warning) 18%, transparent);
  color: var(--color-status-warning);
}

.alarm-badge[data-level="info"] {
  background: color-mix(in srgb, var(--color-status-info) 16%, transparent);
  color: var(--color-status-info);
}

.empty-list-state {
  display: grid;
  place-items: center;
  min-height: 92px;
  padding: 14px 16px;
  border: 1px dashed var(--color-border-default);
  border-radius: 14px;
  color: var(--color-text-muted);
  font-size: 13px;
  background: color-mix(in srgb, var(--panel-soft-bg) 72%, transparent);
}
</style>
