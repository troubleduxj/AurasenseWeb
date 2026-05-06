<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.deviceSummary.title')"
    :description="t('dashboard.widgets.deviceSummary.description')"
    :link-label="t('dashboard.widgets.deviceSummary.linkLabel')"
    link-to="/monitor/realtime"
    :status-message="loading ? t('dashboard.widgets.deviceSummary.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="device-summary-grid">
      <article
        v-for="card in cards"
        :key="card.key"
        class="device-summary-card"
        :class="`device-summary-card-${card.tone}`"
      >
        <div class="device-summary-card__topline">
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
import { computed, onMounted, ref } from "vue";
import { Icon } from "@iconify/vue";
import { useI18n } from "vue-i18n";

import { fetchWorkbenchOverview } from "@/api/system/workbench";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const { t, locale } = useI18n();
const loading = ref(true);
const errorMessage = ref("");
const totalCount = ref(0);
const onlineCount = ref(0);
const offlineCount = ref(0);
const alarmCount = ref(0);

const cards = computed(() => [
  {
    key: "total",
    label: t("dashboard.widgets.deviceSummary.cards.total.label"),
    value: totalCount.value.toLocaleString(locale.value),
    note: t("dashboard.widgets.deviceSummary.cards.total.note"),
    icon: "carbon:application-web",
    tone: "primary",
  },
  {
    key: "online",
    label: t("dashboard.widgets.deviceSummary.cards.online.label"),
    value: onlineCount.value.toLocaleString(locale.value),
    note: t("dashboard.widgets.deviceSummary.cards.online.note"),
    icon: "carbon:checkmark-filled",
    tone: "success",
  },
  {
    key: "offline",
    label: t("dashboard.widgets.deviceSummary.cards.offline.label"),
    value: offlineCount.value.toLocaleString(locale.value),
    note: t("dashboard.widgets.deviceSummary.cards.offline.note"),
    icon: "carbon:dot-mark",
    tone: "muted",
  },
  {
    key: "alarm",
    label: t("dashboard.widgets.deviceSummary.cards.alarm.label"),
    value: alarmCount.value.toLocaleString(locale.value),
    note: t("dashboard.widgets.deviceSummary.cards.alarm.note"),
    icon: "carbon:warning-alt-filled",
    tone: "warning",
  },
]);

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    totalCount.value = Number(overview.monitor?.device_total ?? 0);
    onlineCount.value = Number(overview.monitor?.online_count ?? 0);
    offlineCount.value = Number(overview.monitor?.offline_count ?? 0);
    alarmCount.value = Number(overview.monitor?.alarm_count ?? 0);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.deviceSummary.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.device-summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.device-summary-card {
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

.device-summary-card__topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: var(--color-text-secondary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.device-summary-card strong {
  color: var(--color-text-primary);
  font-size: clamp(28px, 2.4vw, 34px);
  line-height: 1.05;
}

.device-summary-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.55;
}

.device-summary-card-primary {
  border-color: color-mix(in srgb, var(--color-action-primary) 20%, var(--color-border-default));
}

.device-summary-card-primary strong,
.device-summary-card-primary :deep(svg) {
  color: var(--color-action-primary);
}

.device-summary-card-success strong,
.device-summary-card-success :deep(svg) {
  color: var(--color-status-success);
}

.device-summary-card-muted strong,
.device-summary-card-muted :deep(svg) {
  color: var(--color-text-muted);
}

.device-summary-card-warning strong,
.device-summary-card-warning :deep(svg) {
  color: var(--color-status-warning);
}

@media (max-width: 1200px) {
  .device-summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 720px) {
  .device-summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
