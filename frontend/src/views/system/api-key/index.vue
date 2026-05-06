<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.apiKey.title')"
      :description="t('system.apiKey.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton variant="primary" :disabled="loading" @click="openCreateDialog">
            {{ t('system.apiKey.action.create') }}
          </BaseButton>
          <BaseButton variant="ghost" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('system.task.action.refresh') }}
          </BaseButton>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard :label="t('system.apiKey.status.active')" :value="activeCount" note="" tone="accent" />
      <MonitorStatCard :label="t('system.apiKey.status.revoked')" :value="revokedCount" note="" tone="warning" />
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
      :rows="keys"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('common.loading')"
      :empty-text="t('system.apiKey.empty')"
      :row-key="(item) => item.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
      headerless
    />

    <SchemaCrudModal
      :open="showCreateModal"
      :is-editing="false"
      :create-title="t('system.apiKey.action.create')"
      :edit-title="t('system.apiKey.action.create')"
      :create-description="t('system.apiKey.description')"
      :sections="createFormSections"
      v-model="createForm"
      @submit="handleCreate"
      @close="showCreateModal = false"
    >
      <template #field-scopes>
        <div class="api-key-scope-picker">
          <div class="api-key-scope-picker__toolbar">
            <BaseInput
              :model-value="scopeSearch"
              :placeholder="t('system.apiKey.form.scopeSearchPlaceholder')"
              @update:model-value="scopeSearch = $event"
            />
            <div class="api-key-scope-picker__actions">
              <BaseButton
                variant="ghost"
                size="sm"
                :disabled="visibleScopeCodes.length === 0"
                @click="selectVisibleScopes"
              >
                {{ t("system.apiKey.form.scopeSelectVisible") }}
              </BaseButton>
              <BaseButton
                variant="ghost"
                size="sm"
                :disabled="selectedScopes.length === 0 && manualScopes.length === 0"
                @click="clearAllScopes"
              >
                {{ t("system.apiKey.form.scopeClearSelected") }}
              </BaseButton>
            </div>
          </div>

          <div class="api-key-scope-picker__summary">
            <strong>{{ t("system.apiKey.form.scopeSelectedCount", { count: selectedScopes.length + manualScopes.length }) }}</strong>
            <span>{{ t("system.apiKey.form.scopeAdvisory") }}</span>
          </div>

          <div class="api-key-scope-picker__presets">
            <button
              v-for="preset in scopePresets"
              :key="preset.key"
              class="api-key-scope-preset"
              type="button"
              @click="applyScopePreset(preset.codes)"
            >
              <strong>{{ preset.label }}</strong>
              <span>{{ t("system.apiKey.form.scopeGroupCount", { count: preset.codes.length }) }}</span>
            </button>
          </div>

          <div v-if="selectedScopes.length > 0" class="api-key-scope-picker__selected">
            <button
              v-for="scope in selectedScopeBadges"
              :key="scope.code"
              class="api-key-scope-pill api-key-scope-pill-selected"
              type="button"
              @click="toggleScope(scope.code)"
            >
              <strong>{{ scope.label }}</strong>
              <span>{{ scope.code }}</span>
            </button>
          </div>

          <div class="api-key-scope-picker__groups">
            <section
              v-for="group in filteredScopeGroups"
              :key="group.key"
              class="api-key-scope-group"
            >
              <header class="api-key-scope-group__header">
                <div>
                  <strong>{{ group.label }}</strong>
                  <p>
                    {{
                      t("system.apiKey.form.scopeGroupSelected", {
                        selected: countSelectedInGroup(group.items),
                        count: group.items.length,
                      })
                    }}
                  </p>
                </div>
                <div class="api-key-scope-group__actions">
                  <BaseButton
                    variant="ghost"
                    size="sm"
                    :disabled="group.items.length === 0"
                    @click="selectGroupScopes(group.items)"
                  >
                    {{ t("system.apiKey.form.scopeSelectGroup") }}
                  </BaseButton>
                  <BaseButton
                    variant="ghost"
                    size="sm"
                    :disabled="countSelectedInGroup(group.items) === 0"
                    @click="clearGroupScopes(group.items)"
                  >
                    {{ t("system.apiKey.form.scopeClearGroup") }}
                  </BaseButton>
                </div>
              </header>

              <div class="api-key-scope-chip-list">
                <button
                  v-for="scope in group.items"
                  :key="scope.code"
                  class="api-key-scope-pill"
                  :data-selected="selectedScopes.includes(scope.code)"
                  type="button"
                  @click="toggleScope(scope.code)"
                >
                  <strong>{{ scope.label }}</strong>
                  <span>{{ scope.description }}</span>
                </button>
              </div>
            </section>

            <div v-if="filteredScopeGroups.length === 0" class="state-banner">
              {{ t("system.apiKey.form.scopeEmpty") }}
            </div>
          </div>

          <div class="api-key-scope-picker__manual">
            <label class="form-label">{{ t("system.apiKey.form.scopeManualLabel") }}</label>
            <BaseInput
              variant="textarea"
              :model-value="readStringValue(createForm.extra_scopes)"
              :placeholder="t('system.apiKey.form.scopeManualPlaceholder')"
              :rows="3"
              @update:model-value="updateCreateFormValue('extra_scopes', $event)"
            />
          </div>
        </div>
      </template>
    </SchemaCrudModal>

    <BaseModalShell
      :open="Boolean(newKeyRaw)"
      :title="t('system.apiKey.createSuccess')"
      :description="t('system.apiKey.description')"
      @close="newKeyRaw = ''"
    >
      <template #header>
        <BaseModalHeader :title="t('system.apiKey.createSuccess')" />
      </template>
      <div class="api-key-reveal-card">
        <code class="api-key-reveal-value">{{ newKeyRaw }}</code>
        <BaseButton variant="primary" @click="copyNewKey">
          {{ t('system.apiKey.action.copy') }}
        </BaseButton>
        <p v-if="copySuccess" class="api-key-copy-hint">{{ copySuccess }}</p>
      </div>
    </BaseModalShell>

    <SchemaDetailModal
      :open="Boolean(detailKey)"
      :eyebrow="t('system.apiKey.title')"
      :title="detailKey?.name ?? ''"
      description=""
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton
            v-if="detailKey?.active"
            variant="danger"
            @click="revokeCurrentKey"
          >
            {{ t('system.apiKey.action.revoke') }}
          </BaseButton>
          <BaseButton variant="danger" @click="handleDelete(detailKey!)">
            {{ t('system.apiKey.action.delete') }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createApiKey,
  deleteApiKey,
  fetchApiKeys,
  revokeApiKey,
  type ApiKeyEntry,
} from "@/api/system/api-keys";
import { fetchSystemMenus, type SystemMenu } from "@/api/system/management";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseInput from "@/components/common/BaseInput.vue";
import BaseModalShell from "@/components/common/BaseModalShell.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import BaseModalHeader from "@/components/common/BaseModalHeader.vue";
import { dashboardPageDefinitions } from "@/features/dashboard/navigation";
import { homePageDefinitions } from "@/features/home/navigation";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";
import { monitorPageDefinitions } from "@/features/monitor/navigation";
import { platformPageDefinitions } from "@/features/platform/navigation";
import { hasPermission } from "@/features/system/access";
import { formatPermissionFallbackLabel, labelPermissionModule } from "@/features/system/permissionLabels";
import { systemPageDefinitions } from "@/features/system/navigation";

interface RecommendedScopeOption {
  code: string;
  label: string;
  description: string;
  groupKey: string;
  groupLabel: string;
}

const { t } = useI18n();

interface ApiKeyFilterState {
  active: string;
  keyword: string;
}

const loading = ref(true);
const errorMessage = ref("");
const submitError = ref("");
const copySuccess = ref("");
const keys = ref<ApiKeyEntry[]>([]);
const detailKey = ref<ApiKeyEntry | null>(null);
const showCreateModal = ref(false);
const newKeyRaw = ref("");
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("system.api_key");
const scopeSearch = ref("");
const dynamicScopeOptions = ref<RecommendedScopeOption[]>([]);

const filters = reactive<ApiKeyFilterState>({
  active: "",
  keyword: "",
});

const activeCount = computed(() => keys.value.filter((k) => k.active).length);
const revokedCount = computed(() => keys.value.filter((k) => !k.active).length);

const createForm = ref<Record<string, unknown>>({
  name: "",
  scopes: [],
  extra_scopes: "",
  rate_limit: "",
  expires_at: "",
});

const activeOptions = computed(() => [
  { label: t("system.apiKey.status.all"), value: "" },
  { label: t("system.apiKey.status.active"), value: "true" },
  { label: t("system.apiKey.status.revoked"), value: "false" },
]);

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "active",
    label: t("system.apiKey.field.status"),
    type: "select",
    options: activeOptions.value,
  },
  {
    key: "keyword",
    label: t("common.applyFilter"),
    placeholder: t("system.apiKey.field.name"),
  },
]);

const createFormSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.apiKey.action.create"),
    fields: [
      {
        key: "name",
        label: t("system.apiKey.field.name"),
        type: "text",
        required: true,
        placeholder: t("system.apiKey.form.namePlaceholder"),
      },
      {
        key: "scopes",
        label: t("system.apiKey.field.scopes"),
        type: "custom",
        fullWidth: true,
        hint: t("system.apiKey.form.scopesPlaceholder"),
      },
      {
        key: "rate_limit",
        label: t("system.apiKey.field.rateLimit"),
        type: "text",
        placeholder: t("system.apiKey.form.rateLimitPlaceholder"),
      },
      {
        key: "expires_at",
        label: t("system.apiKey.field.expiresAt"),
        type: "text",
        placeholder: t("system.apiKey.form.expiresAtPlaceholder"),
      },
    ],
  },
]);

const fallbackScopeOptions = computed<RecommendedScopeOption[]>(() =>
  dedupeScopeOptions(
    [
      ...homePageDefinitions,
      ...dashboardPageDefinitions,
      ...monitorPageDefinitions,
      ...systemPageDefinitions,
      ...platformPageDefinitions,
    ].map((item) => {
      const groupKey = item.permissionCode.split(":")[0] || "system";
      return {
        code: item.permissionCode,
        label: t(item.navTitleKey),
        description: `${t("system.apiKey.form.scopeTypePage")} · ${item.permissionCode}`,
        groupKey,
        groupLabel: labelPermissionModule(groupKey),
      };
    }),
  ),
);

const recommendedScopeOptions = computed<RecommendedScopeOption[]>(() =>
  dedupeScopeOptions([...fallbackScopeOptions.value, ...dynamicScopeOptions.value]),
);

const selectedScopes = computed<string[]>(() => normalizeScopeList(createForm.value.scopes));
const manualScopes = computed<string[]>(() => parseManualScopes(readStringValue(createForm.value.extra_scopes)));
const visibleScopeCodes = computed<string[]>(() =>
  filteredScopeGroups.value.flatMap((group) => group.items.map((item) => item.code)),
);
const selectedScopeBadges = computed<RecommendedScopeOption[]>(() => {
  const optionMap = new Map(recommendedScopeOptions.value.map((item) => [item.code, item]));
  return selectedScopes.value.map((code) => {
    const matched = optionMap.get(code);
    return (
      matched ?? {
        code,
        label: formatPermissionFallbackLabel(code),
        description: code,
        groupKey: code.split(":")[0] || "custom",
        groupLabel: labelPermissionModule(code.split(":")[0] || "custom"),
      }
    );
  });
});
const filteredScopeGroups = computed(() => {
  const keyword = scopeSearch.value.trim().toLowerCase();
  const filtered = recommendedScopeOptions.value.filter((item) => {
    if (!keyword) {
      return true;
    }

    return [item.label, item.description, item.code, item.groupLabel].some((value) =>
      value.toLowerCase().includes(keyword),
    );
  });

  const groups = new Map<string, { key: string; label: string; items: RecommendedScopeOption[] }>();
  filtered.forEach((item) => {
    const existing = groups.get(item.groupKey);
    if (existing) {
      existing.items.push(item);
      return;
    }

    groups.set(item.groupKey, {
      key: item.groupKey,
      label: item.groupLabel,
      items: [item],
    });
  });

  return Array.from(groups.values())
    .map((group) => ({
      ...group,
      items: group.items.sort((left, right) => left.code.localeCompare(right.code)),
    }))
    .sort((left, right) => left.label.localeCompare(right.label));
});
const scopePresets = computed(() => [
  {
    key: "read-only",
    label: t("system.apiKey.form.scopePresetReadOnly"),
    codes: recommendedScopeOptions.value
      .filter((item) => item.code.endsWith(":view"))
      .map((item) => item.code),
  },
  {
    key: "monitor",
    label: t("system.apiKey.form.scopePresetMonitor"),
    codes: recommendedScopeOptions.value
      .filter((item) => item.code.startsWith("monitor:"))
      .map((item) => item.code),
  },
  {
    key: "system",
    label: t("system.apiKey.form.scopePresetSystem"),
    codes: recommendedScopeOptions.value
      .filter((item) => item.code.startsWith("system:"))
      .map((item) => item.code),
  },
  {
    key: "all",
    label: t("system.apiKey.form.scopePresetAll"),
    codes: recommendedScopeOptions.value.map((item) => item.code),
  },
]);

const tableColumns = computed<SchemaTableColumn<ApiKeyEntry>[]>(() => [
  {
    key: "name",
    label: t("system.apiKey.field.name"),
    width: "200px",
  },
  {
    key: "key_prefix",
    label: t("system.apiKey.field.prefix"),
    width: "140px",
    value: (row) => `${row.key_prefix}****`,
  },
  {
    key: "scopes",
    label: t("system.apiKey.field.scopes"),
    width: "240px",
    value: (row) => row.scopes.join(", ") || "-",
  },
  {
    key: "active",
    label: t("system.apiKey.field.status"),
    width: "80px",
    value: (row) => (row.active ? t("system.apiKey.status.active") : t("system.apiKey.status.revoked")),
    tone: (row) => (row.active ? "success" : "danger"),
  },
  {
    key: "last_used_at",
    label: t("system.apiKey.field.lastUsed"),
    width: "160px",
    value: (row) => (row.last_used_at ? formatDateTime(row.last_used_at) : t("system.apiKey.field.neverUsed")),
  },
  {
    key: "expires_at",
    label: t("system.apiKey.field.expiresAt"),
    width: "160px",
    value: (row) => (row.expires_at ? formatDateTime(row.expires_at) : t("system.apiKey.field.noExpire")),
  },
  {
    key: "actions",
    label: t("system.task.field.action"),
    width: "140px",
    kind: "actions",
    actions: [
      {
        key: "detail",
        label: t("system.apiKey.action.detail"),
        onClick: (row) => openDetail(row),
      },
      {
        key: "delete",
        label: t("system.apiKey.action.delete"),
        buttonType: "danger",
        onClick: (row) => handleDelete(row),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailKey.value) return [];
  return [
    { key: "id", label: "ID", value: detailKey.value.id },
    { key: "name", label: t("system.apiKey.field.name"), value: detailKey.value.name },
    { key: "prefix", label: t("system.apiKey.field.prefix"), value: detailKey.value.key_prefix },
    { key: "status", label: t("system.apiKey.field.status"), value: detailKey.value.active ? t("system.apiKey.status.active") : t("system.apiKey.status.revoked") },
    { key: "created", label: t("system.apiKey.field.createdAt"), value: formatDateTime(detailKey.value.created_at) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailKey.value) return [];
  return [
    {
      key: "scopes",
      title: t("system.apiKey.field.scopes"),
      fields: [
        { key: "scopes", label: t("system.apiKey.field.scopes"), value: detailKey.value.scopes.join(", ") || "-" },
      ],
    },
    {
      key: "limits",
      title: t("system.apiKey.field.rateLimit"),
      fields: [
        { key: "rate", label: t("system.apiKey.field.rateLimit"), value: detailKey.value.rate_limit || t("system.apiKey.field.noLimit") },
        { key: "expires", label: t("system.apiKey.field.expiresAt"), value: detailKey.value.expires_at ? formatDateTime(detailKey.value.expires_at) : t("system.apiKey.field.noExpire") },
        { key: "last_used", label: t("system.apiKey.field.lastUsed"), value: detailKey.value.last_used_at ? formatDateTime(detailKey.value.last_used_at) : t("system.apiKey.field.neverUsed") },
      ],
    },
  ];
});

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  try {
    keys.value = await fetchApiKeys({
      active: filters.active === "" ? undefined : filters.active === "true",
      keyword: filters.keyword || undefined,
    });
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.apiKey.loadFailed");
  } finally {
    loading.value = false;
  }
}

function applyFilterState(val: Record<string, unknown>) {
  filters.active = String(val.active ?? "");
  filters.keyword = String(val.keyword ?? "");
}

function resetFilters() {
  filters.active = "";
  filters.keyword = "";
  loadWorkspace();
}

function handlePageSizeChange(size: number) {
  pageSize.value = size;
  page.value = 1;
}

function openCreateDialog() {
  resetCreateForm();
  showCreateModal.value = true;
}

function resetCreateForm() {
  createForm.value = {
    name: "",
    scopes: [],
    extra_scopes: "",
    rate_limit: "",
    expires_at: "",
  };
  scopeSearch.value = "";
}

async function handleCreate() {
  submitError.value = "";
  try {
    const scopes = Array.from(new Set([...selectedScopes.value, ...manualScopes.value]));
    const res = await createApiKey({
      name: String(createForm.value.name || ""),
      scopes: scopes.length ? scopes : undefined,
      rate_limit: String(createForm.value.rate_limit || "") || null,
      expires_at: String(createForm.value.expires_at || "") || null,
    });
    newKeyRaw.value = res.raw_key;
    showCreateModal.value = false;
    await loadWorkspace();
  } catch (err) {
    submitError.value = err instanceof Error ? err.message : t("system.apiKey.createFailed");
  }
}

function normalizeScopeList(value: unknown): string[] {
  if (!Array.isArray(value)) {
    return [];
  }

  return value.map((item) => String(item).trim()).filter(Boolean);
}

function readStringValue(value: unknown): string {
  return value == null ? "" : String(value);
}

function updateCreateFormValue(key: string, value: unknown) {
  createForm.value = {
    ...createForm.value,
    [key]: value,
  };
}

function parseManualScopes(value: string): string[] {
  return value
    .split(/[\n,;]+/)
    .map((item) => item.trim())
    .filter(Boolean);
}

function toggleScope(code: string) {
  const next = new Set(selectedScopes.value);
  if (next.has(code)) {
    next.delete(code);
  } else {
    next.add(code);
  }

  updateCreateFormValue("scopes", Array.from(next));
}

function selectVisibleScopes() {
  updateCreateFormValue("scopes", Array.from(new Set([...selectedScopes.value, ...visibleScopeCodes.value])));
}

function applyScopePreset(codes: string[]) {
  updateCreateFormValue("scopes", Array.from(new Set(codes)));
}

function selectGroupScopes(items: RecommendedScopeOption[]) {
  updateCreateFormValue(
    "scopes",
    Array.from(new Set([...selectedScopes.value, ...items.map((item) => item.code)])),
  );
}

function clearGroupScopes(items: RecommendedScopeOption[]) {
  const groupCodes = new Set(items.map((item) => item.code));
  updateCreateFormValue(
    "scopes",
    selectedScopes.value.filter((code) => !groupCodes.has(code)),
  );
}

function countSelectedInGroup(items: RecommendedScopeOption[]): number {
  const selected = new Set(selectedScopes.value);
  return items.filter((item) => selected.has(item.code)).length;
}

function clearAllScopes() {
  updateCreateFormValue("scopes", []);
  updateCreateFormValue("extra_scopes", "");
}

function dedupeScopeOptions(items: RecommendedScopeOption[]): RecommendedScopeOption[] {
  const map = new Map<string, RecommendedScopeOption>();
  items.forEach((item) => {
    if (!item.code) {
      return;
    }
    map.set(item.code, item);
  });
  return Array.from(map.values());
}

function buildScopeOptionsFromMenus(menus: SystemMenu[]): RecommendedScopeOption[] {
  return menus
    .map((menu) => {
      const code = menu.permission_code?.trim();
      if (!code) {
        return null;
      }

      const groupKey = code.split(":")[0] || "system";
      const itemType =
        menu.menu_type === "button"
          ? t("system.apiKey.form.scopeTypeAction")
          : t("system.apiKey.form.scopeTypePage");

      return {
        code,
        label: menu.title || formatPermissionFallbackLabel(code),
        description: `${itemType} · ${code}`,
        groupKey,
        groupLabel: labelPermissionModule(groupKey),
      } satisfies RecommendedScopeOption;
    })
    .filter((item): item is RecommendedScopeOption => item !== null);
}

async function loadScopeOptions() {
  dynamicScopeOptions.value = [];
  if (!hasPermission("system:menu:view")) {
    return;
  }

  try {
    const menus = await fetchSystemMenus();
    dynamicScopeOptions.value = buildScopeOptionsFromMenus(menus);
  } catch {
    dynamicScopeOptions.value = [];
  }
}

function openDetail(row: ApiKeyEntry) {
  detailKey.value = row;
}

function closeDetail() {
  detailKey.value = null;
}

async function revokeCurrentKey() {
  if (!detailKey.value) return;
  try {
    await revokeApiKey(detailKey.value.id);
    closeDetail();
    await loadWorkspace();
  } catch (err) {
    submitError.value = err instanceof Error ? err.message : t("system.apiKey.revokeFailed");
  }
}

async function handleDelete(row: ApiKeyEntry) {
  if (!confirm(`${t('system.apiKey.action.delete')} "${row.name}" ?`)) return;
  try {
    await deleteApiKey(row.id);
    await loadWorkspace();
  } catch (err) {
    submitError.value = err instanceof Error ? err.message : t("system.apiKey.deleteFailed");
  }
}

function copyNewKey() {
  if (!newKeyRaw.value) return;
  navigator.clipboard.writeText(newKeyRaw.value).then(() => {
    copySuccess.value = t("system.apiKey.copySuccess");
    setTimeout(() => (copySuccess.value = ""), 3000);
  });
}

onMounted(() => {
  void loadWorkspace();
  void loadScopeOptions();
});
</script>

