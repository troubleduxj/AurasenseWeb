<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.monitorQuickActions.title')"
    :description="t('dashboard.widgets.monitorQuickActions.description')"
    :note="t('dashboard.widgets.monitorQuickActions.note')"
  >
    <div class="shortcut-grid">
      <RouterLink v-for="item in visibleShortcuts" :key="item.to" class="shortcut-card" :to="item.to">
        <div class="shortcut-topline">
          <Icon :icon="item.icon" width="18" height="18" />
          <strong>{{ item.title }}</strong>
        </div>
        <p>{{ item.description }}</p>
      </RouterLink>
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { RouterLink } from "vue-router";
import { Icon } from "@iconify/vue";
import { useI18n } from "vue-i18n";

import { hasPermission } from "@/features/system/access";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const { t } = useI18n();
const shortcuts = computed(() => [
  {
    to: "/monitor/realtime",
    title: t("dashboard.widgets.monitorQuickActions.items.realtime.title"),
    description: t("dashboard.widgets.monitorQuickActions.items.realtime.description"),
    icon: "carbon:activity",
    permissionCode: "monitor:realtime:view",
  },
  {
    to: "/monitor/alarm/monitoring",
    title: t("dashboard.widgets.monitorQuickActions.items.alarm.title"),
    description: t("dashboard.widgets.monitorQuickActions.items.alarm.description"),
    icon: "carbon:warning",
    permissionCode: "monitor:alarm:monitoring:view",
  },
  {
    to: "/monitor/device/list",
    title: t("dashboard.widgets.monitorQuickActions.items.device.title"),
    description: t("dashboard.widgets.monitorQuickActions.items.device.description"),
    icon: "carbon:devices",
    permissionCode: "monitor:device:list:view",
  },
  {
    to: "/monitor/datasource",
    title: t("dashboard.widgets.monitorQuickActions.items.datasource.title"),
    description: t("dashboard.widgets.monitorQuickActions.items.datasource.description"),
    icon: "carbon:data-base",
    permissionCode: "monitor:datasource:view",
  },
]);

const visibleShortcuts = computed(() =>
  shortcuts.value.filter(item => hasPermission(item.permissionCode)),
);
</script>

<style scoped>
.shortcut-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.shortcut-card {
  display: grid;
  gap: 8px;
  padding: 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
  color: inherit;
  text-decoration: none;
  transition: transform 120ms ease, border-color 120ms ease, box-shadow 120ms ease;
}

.shortcut-card:hover {
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--color-action-primary) 26%, var(--color-border-default));
  box-shadow: var(--shadow-soft);
}

.shortcut-topline {
  display: flex;
  align-items: center;
  gap: 10px;
}

.shortcut-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .shortcut-grid {
    grid-template-columns: 1fr;
  }
}
</style>
