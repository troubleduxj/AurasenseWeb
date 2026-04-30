<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('platform.systemMonitor.title')"
      :description="t('platform.systemMonitor.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t("common.loading") : t("common.refresh") }}
          </button>
          <a
            class="primary-button"
            :href="metricsUrl"
            target="_blank"
            rel="noopener noreferrer"
          >
            {{ t("platform.systemMonitor.viewMetrics") }}
          </a>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        :label="t('platform.systemMonitor.healthStatus')"
        :value="healthStatusText"
        :note="t('platform.systemMonitor.healthNote')"
        :tone="healthTone as any"
      />
      <MonitorStatCard
        :label="t('platform.systemMonitor.pluginStatus')"
        :value="plugins.length"
        :note="t('platform.systemMonitor.pluginNote')"
      />
      <MonitorStatCard
        :label="t('platform.systemMonitor.metrics')"
        value="Open"
        :note="t('platform.systemMonitor.metricsNote')"
        tone="accent"
      />
    </div>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="loadWorkspace"
      @reset="resetFilters"
    />

    <SchemaListSection
      :columns="tableColumns"
      :rows="plugins"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('platform.systemMonitor.loading')"
      :empty-text="t('platform.systemMonitor.empty')"
      :row-key="(item) => item.name"
      headerless
    >
      <template #cell-name="{ row }">
        <div class="plugin-name-cell">
          <strong>{{ row.name }}</strong>
          <span class="plugin-version">v{{ row.version }}</span>
        </div>
      </template>

      <template #cell-status="{ row }">
        <span
          class="status-pill"
          :class="row.enabled ? 'status-pill-online' : 'status-pill-offline'"
        >
          {{ row.enabled ? t("platform.systemMonitor.active") : t("platform.systemMonitor.inactive") }}
        </span>
      </template>
    </SchemaListSection>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import { fetchPlugins, type PluginInfo } from "@/api/platform/plugins";

interface MonitorFilterState {
  keyword: string;
  status: string;
}

const { t } = useI18n();
const showSummaryCards = useSummaryCardVisibility("platform.monitor");

const filters = reactive<MonitorFilterState>({
  keyword: "",
  status: "",
});

const {
  loading,
  errorMessage,
  runLoad,
} = useCrudDialog<PluginInfo, Record<string, unknown>>({
  createEmptyForm: () => ({}),
  mapEntityToForm: () => ({}),
});

const plugins = ref<PluginInfo[]>([]);
const healthStatus = ref<"healthy" | "degraded" | "unhealthy">("healthy");

const metricsUrl = `${window.location.origin}/api/v1/metrics`;

const isEnabledFilter = computed<boolean | null>(() => {
  if (filters.status === "") return null;
  return filters.status === "true";
});

const healthStatusText = computed(() => {
  const map: Record<string, string> = {
    healthy: t("platform.systemMonitor.healthy"),
    degraded: t("platform.systemMonitor.degraded"),
    unhealthy: t("platform.systemMonitor.unhealthy"),
  };
  return map[healthStatus.value] || map.healthy;
});

const healthTone = computed(() => {
  const map: Record<string, string> = {
    healthy: "success",
    degraded: "warning",
    unhealthy: "danger",
  };
  return map[healthStatus.value] || "success";
});

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("common.search"),
    placeholder: t("platform.systemMonitor.searchPlaceholder"),
  },
  {
    key: "status",
    label: t("common.status"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("platform.systemMonitor.active"), value: "true" },
      { label: t("platform.systemMonitor.inactive"), value: "false" },
    ],
  },
]);

const tableColumns = computed<SchemaTableColumn<PluginInfo>[]>(() => [
  {
    key: "name",
    label: t("platform.systemMonitor.name"),
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => `v${item.version}`,
    width: "20%",
  },
  {
    key: "description",
    label: t("platform.systemMonitor.description"),
    value: (item) => item.description || t("platform.systemMonitor.noDescription"),
    width: "25%",
  },
  {
    key: "dependencies",
    label: t("platform.systemMonitor.dependencies"),
    value: (item) => item.dependencies?.join(", ") || "—",
    width: "20%",
  },
  {
    key: "status",
    label: t("common.status"),
    kind: "status",
    value: (item) => (item.enabled ? t("platform.systemMonitor.active") : t("platform.systemMonitor.inactive")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "100px",
  },
]);

function applyFilterState(next: Record<string, string>) {
  filters.keyword = next.keyword ?? "";
  filters.status = next.status ?? "";
}

function resetFilters() {
  filters.keyword = "";
  filters.status = "";
  void loadWorkspace();
}

async function loadWorkspace() {
  await runLoad(async () => {
    plugins.value = await fetchPlugins();
    try {
      const res = await fetch("/api/v1/health");
      if (!res.ok) healthStatus.value = "unhealthy";
    } catch {
      healthStatus.value = "unhealthy";
    }
  }, t("platform.systemMonitor.loadError"));
}

onMounted(() => {
  void loadWorkspace();
});
</script>

<style scoped>
.plugin-name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}
.plugin-version {
  font-size: 12px;
  color: var(--text-tertiary);
  background: var(--surface-muted);
  padding: 2px 8px;
  border-radius: 12px;
}
.status-pill {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}
.status-pill-online {
  background: var(--success-bg);
  color: var(--success-text);
}
.status-pill-offline {
  background: var(--surface-muted);
  color: var(--text-tertiary);
}
</style>

