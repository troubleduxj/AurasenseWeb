<template>
  <WorkbenchWidgetShell
    eyebrow="System"
    title="系统运行总览"
    description="展示平台健康、会话、通知和插件运行情况，作为系统看板首屏指标层。"
    link-label="进入系统监控"
    link-to="/platform/monitor"
    :status-message="loading ? '正在加载系统指标...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="system-summary-grid">
      <article
        v-for="card in cards"
        :key="card.key"
        class="system-summary-card"
        :class="`system-summary-card-${card.tone}`"
      >
        <div class="system-summary-card__topline">
          <span>{{ card.label }}</span>
          <Icon :icon="card.icon" width="18" height="18" />
        </div>
        <strong>{{ card.value }}</strong>
        <p>{{ card.note }}</p>
      </article>
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { Icon } from "@iconify/vue";

import { usePlatformSignalOverview } from "@/features/system/composables/usePlatformSignalOverview";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const {
  loading,
  errorMessage,
  healthStatus,
  healthLabel,
  sessionCount,
  unreadCount,
  highPriorityUnreadCount,
  enabledPluginCount,
  issueCount,
  loadPlatformSignalOverview,
} = usePlatformSignalOverview();

const cards = computed(() => [
  {
    key: "health",
    label: "平台健康",
    value: healthLabel.value,
    note: `当前平台存在 ${issueCount.value} 项风险信号。`,
    icon: "carbon:activity",
    tone: healthStatus.value === "healthy" ? "success" : healthStatus.value === "degraded" ? "warning" : "danger",
  },
  {
    key: "session",
    label: "活动会话",
    value: sessionCount.value.toLocaleString("zh-CN"),
    note: "当前仍处于活动中的用户会话数量。",
    icon: "carbon:laptop",
    tone: "primary",
  },
  {
    key: "notification",
    label: "未读通知",
    value: unreadCount.value.toLocaleString("zh-CN"),
    note: `其中 ${highPriorityUnreadCount.value.toLocaleString("zh-CN")} 条为高优先级待处理。`,
    icon: "carbon:notification",
    tone: "accent",
  },
  {
    key: "plugin",
    label: "启用插件",
    value: enabledPluginCount.value.toLocaleString("zh-CN"),
    note: "当前处于启用状态的插件数量。",
    icon: "carbon:plug",
    tone: "muted",
  },
]);

onMounted(() => {
  void loadPlatformSignalOverview();
});
</script>

<style scoped>
.system-summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.system-summary-card {
  display: grid;
  gap: 12px;
  min-height: 150px;
  padding: 18px 18px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 18px;
  background:
    linear-gradient(180deg, color-mix(in srgb, var(--color-bg-surface) 92%, white) 0%, var(--color-bg-surface) 100%);
  box-shadow: 0 14px 28px rgba(15, 23, 42, 0.06);
}

.system-summary-card__topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: var(--color-text-secondary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.system-summary-card strong {
  color: var(--color-text-primary);
  font-size: clamp(28px, 2.4vw, 34px);
  line-height: 1.05;
}

.system-summary-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.55;
}

.system-summary-card-primary strong,
.system-summary-card-primary :deep(svg) {
  color: var(--color-action-primary);
}

.system-summary-card-success strong,
.system-summary-card-success :deep(svg) {
  color: var(--color-status-success);
}

.system-summary-card-warning strong,
.system-summary-card-warning :deep(svg) {
  color: var(--color-status-warning);
}

.system-summary-card-danger strong,
.system-summary-card-danger :deep(svg) {
  color: var(--color-status-danger);
}

.system-summary-card-accent strong,
.system-summary-card-accent :deep(svg) {
  color: color-mix(in srgb, var(--color-action-primary) 78%, #7c3aed);
}

.system-summary-card-muted strong,
.system-summary-card-muted :deep(svg) {
  color: var(--color-text-muted);
}

@media (max-width: 1200px) {
  .system-summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .system-summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
