<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('platform.pluginManagement.title')"
      :description="t('platform.pluginManagement.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t("common.loading") : t("common.refresh") }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        :label="t('platform.pluginManagement.totalPlugins')"
        :value="plugins.length"
        :note="t('platform.pluginManagement.totalPluginsNote')"
        tone="accent"
      />
      <MonitorStatCard
        :label="t('platform.pluginManagement.enabledPlugins')"
        :value="enabledCount"
        :note="t('platform.pluginManagement.enabledPluginsNote')"
      />
      <MonitorStatCard
        :label="t('platform.pluginManagement.migratedPlugins')"
        :value="migratedCount"
        :note="t('platform.pluginManagement.migratedPluginsNote')"
        tone="warning"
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
      :rows="filteredPlugins"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('platform.pluginManagement.loading')"
      :empty-text="t('platform.pluginManagement.empty')"
      :row-key="(item) => item.name"
      headerless
    >
      <template #cell-name="{ row }">
        <div class="plugin-name-cell">
          <strong>{{ row.name }}</strong>
          <span class="plugin-version">v{{ row.version }}</span>
        </div>
      </template>

      <template #cell-description="{ row }">
        <span class="text-muted">{{ row.description || t("platform.pluginManagement.noDescription") }}</span>
      </template>

      <template #cell-dependencies="{ row }">
        <span v-if="row.dependencies?.length" class="plugin-deps">{{ row.dependencies.join(", ") }}</span>
        <span v-else class="text-muted">—</span>
      </template>

      <template #cell-status="{ row }">
        <span
          class="status-pill"
          :class="row.enabled ? 'status-pill-online' : 'status-pill-offline'"
        >
          {{ row.enabled ? t("platform.pluginManagement.active") : t("platform.pluginManagement.inactive") }}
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

interface PluginFilterState {
  keyword: string;
  status: string;
}

const { t } = useI18n();
const showSummaryCards = useSummaryCardVisibility("platform.plugin");

const filters = reactive<PluginFilterState>({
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

const isEnabledFilter = computed<boolean | null>(() => {
  if (filters.status === "") return null;
  return filters.status === "true";
});

const filteredPlugins = computed(() => {
  return plugins.value.filter((p) => {
    const matchKeyword =
      !filters.keyword ||
      p.name.toLowerCase().includes(filters.keyword.toLowerCase()) ||
      (p.description ?? "").toLowerCase().includes(filters.keyword.toLowerCase());
    const matchStatus = isEnabledFilter.value == null || p.enabled === isEnabledFilter.value;
    return matchKeyword && matchStatus;
  });
});

const enabledCount = computed(() => plugins.value.filter((p) => p.enabled).length);
const migratedCount = computed(() => plugins.value.filter((p) => p.migration_branch).length);

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("common.search"),
    placeholder: t("platform.pluginManagement.searchPlaceholder"),
  },
  {
    key: "status",
    label: t("common.status"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("platform.pluginManagement.active"), value: "true" },
      { label: t("platform.pluginManagement.inactive"), value: "false" },
    ],
  },
]);

const tableColumns = computed<SchemaTableColumn<PluginInfo>[]>(() => [
  {
    key: "name",
    label: t("platform.pluginManagement.name"),
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => `v${item.version}`,
    width: "20%",
  },
  {
    key: "description",
    label: t("platform.pluginManagement.description"),
    value: (item) => item.description || t("platform.pluginManagement.noDescription"),
    width: "25%",
  },
  {
    key: "dependencies",
    label: t("platform.pluginManagement.dependencies"),
    value: (item) => item.dependencies?.join(", ") || "—",
    width: "20%",
  },
  {
    key: "migration_branch",
    label: t("platform.pluginManagement.migrationBranch"),
    value: (item) => item.migration_branch || "—",
    width: "15%",
  },
  {
    key: "status",
    label: t("common.status"),
    kind: "status",
    value: (item) => (item.enabled ? t("platform.pluginManagement.active") : t("platform.pluginManagement.inactive")),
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
  }, t("platform.pluginManagement.loadError"));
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
.plugin-deps {
  font-size: 13px;
  color: var(--text-secondary);
}
.text-muted {
  color: var(--text-tertiary);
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

