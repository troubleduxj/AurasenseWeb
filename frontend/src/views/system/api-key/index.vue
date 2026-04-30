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
    />

    <MonitorModalShell
      :open="Boolean(newKeyRaw)"
      :title="t('system.apiKey.createSuccess')"
      :description="t('system.apiKey.description')"
      @close="newKeyRaw = ''"
    >
      <template #header>
        <BaseModalHeader :title="t('system.apiKey.createSuccess')" />
      </template>
      <div class="key-reveal">
        <code class="key-value">{{ newKeyRaw }}</code>
        <BaseButton variant="primary" @click="copyNewKey">
          {{ t('system.apiKey.action.copy') }}
        </BaseButton>
        <p v-if="copySuccess" class="copy-hint">{{ copySuccess }}</p>
      </div>
    </MonitorModalShell>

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
import BaseButton from "@/components/common/BaseButton.vue";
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
import MonitorModalShell from "@/features/monitor/components/MonitorModalShell.vue";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";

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

const filters = reactive<ApiKeyFilterState>({
  active: "",
  keyword: "",
});

const activeCount = computed(() => keys.value.filter((k) => k.active).length);
const revokedCount = computed(() => keys.value.filter((k) => !k.active).length);

const createForm = ref<Record<string, unknown>>({
  name: "",
  scopes: [],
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
        type: "text",
        placeholder: t("system.apiKey.form.scopesPlaceholder"),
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
    rate_limit: "",
    expires_at: "",
  };
}

async function handleCreate() {
  submitError.value = "";
  try {
    const scopes = String(createForm.value.scopes || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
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
  loadWorkspace();
});
</script>

<style scoped>
.page-toolbar {
  display: flex;
  gap: 8px;
}

.detail-toolbar {
  justify-content: flex-end;
}

.key-reveal {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
}

.key-value {
  display: block;
  padding: 12px;
  background: var(--color-surface-elevated, #f9fafb);
  border-radius: 6px;
  font-family: monospace;
  word-break: break-all;
}

.copy-hint {
  color: var(--color-success, #22c55e);
  font-size: 13px;
}

.summary-strip {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 12px;
}
</style>

