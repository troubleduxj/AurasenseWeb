<template>
  <section class="dashboard-page">
    <DashboardSystemSummaryWidget />

    <div class="dashboard-grid dashboard-grid-system-secondary">
      <SystemOperationsPanel />
      <DashboardPanel
        :title="t('dashboard.widgets.systemGovernance.panelTitle')"
        :description="t('dashboard.widgets.systemGovernance.panelDescription')"
      >
        <SystemGovernanceWidget />
      </DashboardPanel>
    </div>

    <div class="dashboard-grid dashboard-grid-system-tertiary">
      <DashboardPanel
        :title="t('dashboard.widgets.notificationPanel.title')"
        :description="t('dashboard.widgets.notificationPanel.description')"
      >
        <SystemNotificationSummaryWidget />
      </DashboardPanel>
      <DashboardPanel
        :title="t('dashboard.widgets.pluginPanel.title')"
        :description="t('dashboard.widgets.pluginPanel.description')"
      >
        <PlatformPluginStatusWidget />
      </DashboardPanel>
    </div>
  </section>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n";

import DashboardSystemSummaryWidget from "@/features/dashboard/widgets/DashboardSystemSummaryWidget.vue";
import PlatformPluginStatusWidget from "@/features/platform/widgets/PlatformPluginStatusWidget.vue";
import SystemGovernanceWidget from "@/features/system/widgets/SystemGovernanceWidget.vue";
import SystemNotificationSummaryWidget from "@/features/system/widgets/SystemNotificationSummaryWidget.vue";
import DashboardPanel from "./components/DashboardPanel.vue";
import SystemOperationsPanel from "./components/SystemOperationsPanel.vue";

const { t } = useI18n();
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
