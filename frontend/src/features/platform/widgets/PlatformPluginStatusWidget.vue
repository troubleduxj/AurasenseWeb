<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.pluginStatus.title')"
    :description="t('dashboard.widgets.pluginStatus.description')"
    :link-label="t('dashboard.widgets.pluginStatus.linkLabel')"
    link-to="/platform/plugin"
    :status-message="loading ? t('dashboard.widgets.pluginStatus.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
      <div class="summary-strip plugin-summary-strip">
        <article class="summary-card summary-card-accent">
          <label>{{ t("dashboard.widgets.pluginStatus.cards.enabled.label") }}</label>
          <strong>{{ enabledCount }}</strong>
          <p>{{ t("dashboard.widgets.pluginStatus.cards.enabled.note") }}</p>
        </article>
        <article class="summary-card">
          <label>{{ t("dashboard.widgets.pluginStatus.cards.migrated.label") }}</label>
          <strong>{{ migratedCount }}</strong>
          <p>{{ t("dashboard.widgets.pluginStatus.cards.migrated.note") }}</p>
        </article>
      </div>

      <div class="plugin-layout">
        <div class="widget-list">
          <article v-for="plugin in topPlugins" :key="plugin.name" class="widget-list-item">
            <div class="widget-list-topline">
              <strong>{{ plugin.name }}</strong>
              <span class="status-pill" :class="plugin.enabled ? 'status-pill-online' : 'status-pill-offline'">
                {{ plugin.enabled ? t("dashboard.widgets.pluginStatus.status.active") : t("dashboard.widgets.pluginStatus.status.inactive") }}
              </span>
            </div>
            <p>{{ plugin.description || t("dashboard.widgets.pluginStatus.noDescription") }}</p>
            <span class="widget-meta">{{ t("dashboard.widgets.pluginStatus.dependencies", { version: plugin.version, count: plugin.dependency_count.toLocaleString(locale.value) }) }}</span>
          </article>
        </div>

        <div class="plugin-highlight">
          <strong>{{ t("dashboard.widgets.pluginStatus.tipTitle") }}</strong>
          <p>{{ t("dashboard.widgets.pluginStatus.tipDescription") }}</p>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchWorkbenchOverview, type WorkbenchPluginDigestItem } from "@/api/system/workbench";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const { t, locale } = useI18n();
const loading = ref(true);
const errorMessage = ref("");
const plugins = ref<WorkbenchPluginDigestItem[]>([]);
const enabledCount = ref(0);
const migratedCount = ref(0);

const topPlugins = computed(() => plugins.value.slice(0, 4));

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    plugins.value = overview.plugins?.top_items ?? [];
    enabledCount.value = overview.plugins?.enabled_count ?? 0;
    migratedCount.value = overview.plugins?.migrated_count ?? 0;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.pluginStatus.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.plugin-summary-strip {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.plugin-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(240px, 0.9fr);
  gap: 14px;
  align-items: stretch;
}

.widget-list {
  display: grid;
  gap: 12px;
}

.plugin-highlight {
  display: grid;
  align-content: start;
  gap: 10px;
  padding: 16px 18px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background:
    linear-gradient(135deg, color-mix(in srgb, var(--color-action-primary-soft) 68%, white), transparent),
    color-mix(in srgb, var(--panel-soft-bg) 80%, transparent);
}

.plugin-highlight strong {
  color: var(--color-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.plugin-highlight p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.widget-list-item {
  display: grid;
  gap: 6px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.widget-list-item p,
.widget-meta {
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

.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 68px;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.status-pill-online {
  background: color-mix(in srgb, var(--color-status-success) 16%, transparent);
  color: var(--color-status-success);
}

.status-pill-offline {
  background: color-mix(in srgb, var(--color-border-default) 68%, transparent);
  color: var(--color-text-secondary);
}

@media (max-width: 1024px) {
  .plugin-summary-strip,
  .plugin-layout {
    grid-template-columns: 1fr;
  }
}
</style>
