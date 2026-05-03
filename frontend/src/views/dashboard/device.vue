<template>
  <section class="dashboard-page">
    <DashboardDeviceSummaryWidget />

    <div class="dashboard-grid dashboard-grid-device">
      <MonitorAlarmTrendWidget />
      <MonitorAlarmDistributionWidget />
    </div>

    <div class="dashboard-grid dashboard-grid-device-secondary">
      <MonitorAlarmSummaryWidget />
      <MonitorDeviceStatusWidget />
    </div>

    <MonitorQuickActionsWidget />
  </section>
</template>

<script setup lang="ts">
import DashboardDeviceSummaryWidget from "@/features/dashboard/widgets/DashboardDeviceSummaryWidget.vue";
import MonitorAlarmDistributionWidget from "@/features/monitor/widgets/MonitorAlarmDistributionWidget.vue";
import MonitorAlarmSummaryWidget from "@/features/monitor/widgets/MonitorAlarmSummaryWidget.vue";
import MonitorAlarmTrendWidget from "@/features/monitor/widgets/MonitorAlarmTrendWidget.vue";
import MonitorDeviceStatusWidget from "@/features/monitor/widgets/MonitorDeviceStatusWidget.vue";
import MonitorQuickActionsWidget from "@/features/monitor/widgets/MonitorQuickActionsWidget.vue";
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

.dashboard-grid-device {
  grid-template-columns: minmax(0, 1.2fr) minmax(360px, 0.8fr);
}

.dashboard-grid-device-secondary {
  grid-template-columns: minmax(340px, 0.9fr) minmax(0, 1.1fr);
}

@media (max-width: 1200px) {
  .dashboard-grid-device,
  .dashboard-grid-device-secondary {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 768px) {
  .dashboard-page {
    padding-inline: 12px;
  }
}
</style>
