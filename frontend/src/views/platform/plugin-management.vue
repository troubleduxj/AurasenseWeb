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

      <template #cell-migration_version="{ row }">
        <div class="plugin-migration-cell">
          <span
            class="status-pill"
            :class="isPluginMigrated(row) ? 'status-pill-online' : 'status-pill-offline'"
          >
            {{
              isPluginMigrated(row)
                ? t("platform.pluginManagement.migrationUpToDate")
                : t("platform.pluginManagement.migrationPending")
            }}
          </span>
          <span class="plugin-migration-version">
            {{ row.migration_version || "—" }}
          </span>
        </div>
      </template>
    </SchemaListSection>

    <div v-if="actionFeedback" class="state-banner state-banner-success">
      {{ actionFeedback }}
    </div>

    <BaseModalShell
      :open="Boolean(pendingAction)"
      :title="pendingAction ? pendingAction.title : ''"
      :description="pendingAction ? pendingAction.description : ''"
      width="default"
      @close="closePendingAction"
    >
      <div class="plugin-action-modal">
        <p class="plugin-action-modal__hint">
          {{ pendingAction?.hint }}
        </p>
        <div class="plugin-action-modal__actions">
          <BaseButton variant="ghost" @click="closePendingAction">
            {{ t("common.cancel") }}
          </BaseButton>
          <BaseButton
            :variant="pendingAction?.confirmVariant ?? 'primary'"
            :loading="pendingAction ? isPendingActionLoading(pendingAction) : false"
            @click="confirmPendingAction"
          >
            {{ pendingAction?.confirmLabel }}
          </BaseButton>
        </div>
      </div>
    </BaseModalShell>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { hasPermission } from "@/features/system/access";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseModalShell from "@/components/common/BaseModalShell.vue";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import {
  disablePlugin,
  enablePlugin,
  fetchPlugins,
  migratePlugin,
  type PluginInfo,
} from "@/api/platform/plugins";

interface PluginFilterState {
  keyword: string;
  status: string;
}

interface PendingPluginAction {
  plugin: PluginInfo;
  type: "enable" | "disable" | "migrate";
  title: string;
  description: string;
  hint: string;
  confirmLabel: string;
  confirmVariant: "primary" | "secondary" | "danger";
}

const { t } = useI18n();
const showSummaryCards = useSummaryCardVisibility("platform.plugin");
const canManagePlugins = computed(() => hasPermission("system:plugin:manage"));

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
const actionFeedback = ref("");
const actionLoading = reactive<Record<string, boolean>>({});
const pendingAction = ref<PendingPluginAction | null>(null);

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
    width: "14%",
  },
  {
    key: "migration_version",
    label: t("platform.pluginManagement.migrationStatus"),
    value: (item) => item.migration_version || "—",
    width: "18%",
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
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "260px",
    actions: [
      {
        key: "toggle",
        label: t("platform.pluginManagement.enable"),
        loadingLabel: t("platform.pluginManagement.enabling"),
        buttonType: "primary",
        visible: (item) => canManagePlugins.value && !item.enabled,
        loading: (item) => Boolean(actionLoading[`${item.name}:toggle`]),
        onClick: (item) => openPendingAction(item, "enable"),
      },
      {
        key: "disable",
        label: t("platform.pluginManagement.disable"),
        loadingLabel: t("platform.pluginManagement.disabling"),
        buttonType: "secondary",
        visible: (item) => canManagePlugins.value && item.enabled,
        loading: (item) => Boolean(actionLoading[`${item.name}:toggle`]),
        onClick: (item) => openPendingAction(item, "disable"),
      },
      {
        key: "migrate",
        label: t("platform.pluginManagement.migrate"),
        loadingLabel: t("platform.pluginManagement.migrating"),
        buttonType: "ghost",
        visible: () => canManagePlugins.value,
        loading: (item) => Boolean(actionLoading[`${item.name}:migrate`]),
        onClick: (item) => openPendingAction(item, "migrate"),
      },
    ],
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

function setActionLoading(pluginName: string, action: "toggle" | "migrate", value: boolean) {
  actionLoading[`${pluginName}:${action}`] = value;
}

function isPluginMigrated(plugin: PluginInfo) {
  return Boolean(plugin.migration_version && plugin.migration_version === plugin.version);
}

function openPendingAction(plugin: PluginInfo, type: PendingPluginAction["type"]) {
  if (type === "enable") {
    pendingAction.value = {
      plugin,
      type,
      title: t("platform.pluginManagement.confirm.enableTitle", { name: plugin.name }),
      description: t("platform.pluginManagement.confirm.enableDescription"),
      hint: t("platform.pluginManagement.confirm.restartHint"),
      confirmLabel: t("platform.pluginManagement.enable"),
      confirmVariant: "primary",
    };
    return;
  }

  if (type === "disable") {
    pendingAction.value = {
      plugin,
      type,
      title: t("platform.pluginManagement.confirm.disableTitle", { name: plugin.name }),
      description: t("platform.pluginManagement.confirm.disableDescription"),
      hint: t("platform.pluginManagement.confirm.restartHint"),
      confirmLabel: t("platform.pluginManagement.disable"),
      confirmVariant: "danger",
    };
    return;
  }

  pendingAction.value = {
    plugin,
    type,
    title: t("platform.pluginManagement.confirm.migrateTitle", { name: plugin.name }),
    description: t("platform.pluginManagement.confirm.migrateDescription"),
    hint: plugin.migration_branch
      ? t("platform.pluginManagement.confirm.migrateBranchHint", { branch: plugin.migration_branch })
      : t("platform.pluginManagement.confirm.migrateHint"),
    confirmLabel: t("platform.pluginManagement.migrate"),
    confirmVariant: "secondary",
  };
}

function closePendingAction() {
  pendingAction.value = null;
}

function isPendingActionLoading(action: PendingPluginAction) {
  const key = action.type === "migrate" ? "migrate" : "toggle";
  return Boolean(actionLoading[`${action.plugin.name}:${key}`]);
}

async function confirmPendingAction() {
  const current = pendingAction.value;
  if (!current) return;

  if (current.type === "enable") {
    await handleEnable(current.plugin);
  } else if (current.type === "disable") {
    await handleDisable(current.plugin);
  } else {
    await handleMigrate(current.plugin);
  }

  if (!errorMessage.value) {
    closePendingAction();
  }
}

async function handleEnable(plugin: PluginInfo) {
  errorMessage.value = "";
  actionFeedback.value = "";
  setActionLoading(plugin.name, "toggle", true);
  try {
    const result = await enablePlugin(plugin.name);
    if (result.error) {
      throw new Error(result.error);
    }
    actionFeedback.value = t("platform.pluginManagement.feedback.enabled", { name: plugin.name });
    if (result.note) {
      actionFeedback.value += ` ${t("platform.pluginManagement.restartRequired")}`;
    }
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("platform.pluginManagement.actionFailed");
  } finally {
    setActionLoading(plugin.name, "toggle", false);
  }
}

async function handleDisable(plugin: PluginInfo) {
  errorMessage.value = "";
  actionFeedback.value = "";
  setActionLoading(plugin.name, "toggle", true);
  try {
    const result = await disablePlugin(plugin.name);
    if (result.error) {
      throw new Error(result.error);
    }
    actionFeedback.value = t("platform.pluginManagement.feedback.disabled", { name: plugin.name });
    if (result.note) {
      actionFeedback.value += ` ${t("platform.pluginManagement.restartRequired")}`;
    }
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("platform.pluginManagement.actionFailed");
  } finally {
    setActionLoading(plugin.name, "toggle", false);
  }
}

async function handleMigrate(plugin: PluginInfo) {
  errorMessage.value = "";
  actionFeedback.value = "";
  setActionLoading(plugin.name, "migrate", true);
  try {
    const result = await migratePlugin(plugin.name);
    if (result.error) {
      throw new Error(result.error);
    }
    actionFeedback.value = t("platform.pluginManagement.feedback.migrated", { name: plugin.name });
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("platform.pluginManagement.actionFailed");
  } finally {
    setActionLoading(plugin.name, "migrate", false);
  }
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

.plugin-migration-cell {
  display: grid;
  gap: 0.4rem;
}

.plugin-migration-version {
  font-size: 12px;
  color: var(--text-tertiary);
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

.plugin-action-modal {
  display: grid;
  gap: 1rem;
}

.plugin-action-modal__hint {
  margin: 0;
  color: var(--text-secondary);
  line-height: 1.65;
}

.plugin-action-modal__actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}
</style>

