<template>
  <section class="home-page">
    <HomeWelcomeWidget />
    <HomePersonalSummaryCards />

    <div class="home-workbench-grid">
      <div class="home-workbench-panel home-workbench-panel-main">
        <SystemNotificationSummaryWidget />
      </div>

      <div class="home-workbench-panel home-workbench-panel-side">
        <WorkbenchFavoritesWidget />
      </div>

      <div class="home-workbench-panel home-workbench-panel-full">
        <WorkbenchRecentVisitsWidget />
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import HomePersonalSummaryCards from "@/features/home/widgets/HomePersonalSummaryCards.vue";
import HomeWelcomeWidget from "@/features/home/widgets/HomeWelcomeWidget.vue";
import SystemNotificationSummaryWidget from "@/features/system/widgets/SystemNotificationSummaryWidget.vue";
import WorkbenchFavoritesWidget from "@/features/workbench/widgets/WorkbenchFavoritesWidget.vue";
import WorkbenchRecentVisitsWidget from "@/features/workbench/widgets/WorkbenchRecentVisitsWidget.vue";
</script>

<style scoped>
.home-page {
  display: grid;
  gap: 16px;
  padding: 12px 18px 18px;
}

.home-workbench-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(320px, 0.85fr);
  gap: 16px;
  align-items: start;
  grid-template-areas:
    "main side"
    "full full";
}

.home-workbench-panel {
  min-width: 0;
}

.home-workbench-panel-main {
  grid-area: main;
}

.home-workbench-panel-side {
  grid-area: side;
}

.home-workbench-panel-main :deep(.widget-shell),
.home-workbench-panel-side :deep(.widget-shell) {
  min-height: 420px;
}

.home-workbench-panel-main :deep(.widget-shell__body),
.home-workbench-panel-side :deep(.widget-shell__body) {
  min-height: 0;
}

.home-workbench-panel-full {
  grid-area: full;
}

@media (max-width: 1200px) {
  .home-workbench-grid {
    grid-template-columns: 1fr;
    grid-template-areas:
      "main"
      "side"
      "full";
  }
}

@media (max-width: 768px) {
  .home-page {
    padding-inline: 12px;
  }
}
</style>
