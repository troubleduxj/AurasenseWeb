<template>
  <section class="dashboard-page">
    <DashboardSystemSummaryWidget />

    <div class="dashboard-grid dashboard-grid-system-secondary">
      <SystemOperationsPanel />
      <DashboardPanel eyebrow="Governance" title="会话与安全治理" description="展示会话活跃、审计异常与治理风险。">
        <SystemGovernanceWidget />
      </DashboardPanel>
    </div>

    <div class="dashboard-grid dashboard-grid-system-tertiary">
      <DashboardPanel eyebrow="Message" title="通知与待处理提醒" description="聚合未读通知与最近平台消息。">
        <SystemNotificationSummaryWidget />
      </DashboardPanel>
      <DashboardPanel eyebrow="Plugin" title="插件运行状态" description="展示插件启用、迁移与基础运行摘要。">
        <PlatformPluginStatusWidget />
      </DashboardPanel>
    </div>
  </section>
</template>

<script setup lang="ts">
import DashboardSystemSummaryWidget from "@/features/dashboard/widgets/DashboardSystemSummaryWidget.vue";
import PlatformPluginStatusWidget from "@/features/platform/widgets/PlatformPluginStatusWidget.vue";
import SystemGovernanceWidget from "@/features/system/widgets/SystemGovernanceWidget.vue";
import SystemNotificationSummaryWidget from "@/features/system/widgets/SystemNotificationSummaryWidget.vue";
import DashboardPanel from "./components/DashboardPanel.vue";
import SystemOperationsPanel from "./components/SystemOperationsPanel.vue";
</script>

<style scoped>
.dashboard-page {
  display: grid;
  gap: 16px;
  padding: 12px 18px 18px;
}

.dashboard-grid {
  display: grid;
  gap: 16px;
}

.dashboard-grid-system-secondary,
.dashboard-grid-system-tertiary {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.dashboard-grid-system-secondary :deep(.dashboard-panel .widget-shell__header),
.dashboard-grid-system-tertiary :deep(.dashboard-panel .widget-shell__header) {
  display: none;
}

.dashboard-grid-system-secondary :deep(.dashboard-panel .widget-shell),
.dashboard-grid-system-tertiary :deep(.dashboard-panel .widget-shell) {
  gap: 0;
}

.dashboard-grid-system-secondary :deep(.dashboard-panel .widget-shell__body),
.dashboard-grid-system-tertiary :deep(.dashboard-panel .widget-shell__body) {
  gap: 14px;
}

@media (max-width: 1200px) {
  .dashboard-grid-system-secondary,
  .dashboard-grid-system-tertiary {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding-inline: 12px;
  }
}
</style>
