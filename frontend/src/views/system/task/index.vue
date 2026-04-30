<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.task.title')"
      :description="t('system.task.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('system.task.action.refresh') }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard :label="t('common.itemsUnit')" :value="tasks.length" note="" tone="accent" />
      <MonitorStatCard :label="t('system.task.status.running')" :value="runningCount" note="" />
      <MonitorStatCard :label="t('system.task.status.completed')" :value="completedCount" note="" />
      <MonitorStatCard :label="t('system.task.status.failed')" :value="failedCount" note="" tone="warning" />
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
      :rows="tasks"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.task.loading')"
      :empty-text="t('system.task.empty')"
      :row-key="(item) => item.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
      headerless
    />

    <SchemaDetailModal
      :open="Boolean(detailTask)"
      :eyebrow="t('system.task.field.detail')"
      :title="t('system.task.field.detail')"
      description=""
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <button
            v-if="detailTask?.status === 'running'"
            class="danger-button"
            type="button"
            @click="cancelCurrentTask"
          >
            {{ t('system.task.action.cancel') }}
          </button>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { cancelTask, fetchTasks, type TaskRecord } from "@/api/system/tasks";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";

const { t } = useI18n();

interface TaskFilterState {
  status: string;
  keyword: string;
}

const loading = ref(true);
const errorMessage = ref("");
const tasks = ref<TaskRecord[]>([]);
const detailTask = ref<TaskRecord | null>(null);
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("system.task");

const filters = reactive<TaskFilterState>({
  status: "",
  keyword: "",
});

const runningCount = computed(() => tasks.value.filter((t) => t.status === "running").length);
const completedCount = computed(() => tasks.value.filter((t) => t.status === "completed").length);
const failedCount = computed(() => tasks.value.filter((t) => t.status === "failed").length);

const statusOptions = computed(() => [
  { label: t("system.task.status.all"), value: "" },
  { label: t("system.task.status.pending"), value: "pending" },
  { label: t("system.task.status.running"), value: "running" },
  { label: t("system.task.status.completed"), value: "completed" },
  { label: t("system.task.status.failed"), value: "failed" },
]);

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "status",
    label: t("system.task.field.status"),
    type: "select",
    options: statusOptions.value,
  },
  {
    key: "keyword",
    label: t("common.applyFilter"),
    placeholder: t("system.task.field.name"),
  },
]);

const tableColumns = computed<SchemaTableColumn<TaskRecord>[]>(() => [
  {
    key: "id",
    label: t("system.task.field.id"),
    width: "220px",
    value: (row) => row.id.slice(0, 8),
  },
  {
    key: "name",
    label: t("system.task.field.name"),
    width: "200px",
  },
  {
    key: "status",
    label: t("system.task.field.status"),
    width: "100px",
    value: (row) => statusLabel(row.status),
    tone: (row) => toneForStatus(row.status),
  },
  {
    key: "progress",
    label: t("system.task.field.progress"),
    width: "120px",
    value: (row) => `${row.progress}%`,
  },
  {
    key: "created_at",
    label: t("system.task.field.createdAt"),
    width: "160px",
    value: (row) => formatDateTime(row.created_at),
  },
  {
    key: "updated_at",
    label: t("system.task.field.updatedAt"),
    width: "160px",
    value: (row) => formatDateTime(row.updated_at),
  },
  {
    key: "actions",
    label: t("system.task.field.action"),
    width: "120px",
    kind: "actions",
    actions: [
      {
        key: "detail",
        label: t("system.task.action.detail"),
        onClick: (row) => openDetail(row),
      },
      {
        key: "cancel",
        label: t("system.task.action.cancel"),
        buttonType: "danger",
        visible: (row) => row.status === "running",
        onClick: (row) => handleCancel(row),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailTask.value) return [];
  return [
    { key: "id", label: t("system.task.field.id"), value: detailTask.value.id },
    { key: "name", label: t("system.task.field.name"), value: detailTask.value.name },
    { key: "status", label: t("system.task.field.status"), value: statusLabel(detailTask.value.status) },
    { key: "progress", label: t("system.task.field.progress"), value: `${detailTask.value.progress}%` },
    { key: "created_at", label: t("system.task.field.createdAt"), value: formatDateTime(detailTask.value.created_at) },
    { key: "updated_at", label: t("system.task.field.updatedAt"), value: formatDateTime(detailTask.value.updated_at) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailTask.value) return [];
  const sections: SchemaDetailSection[] = [];
  if (detailTask.value.result) {
    sections.push({
      key: "result",
      title: t("system.task.field.result"),
      fields: [{ key: "result", label: t("system.task.field.result"), value: detailTask.value.result }],
    });
  }
  if (detailTask.value.error) {
    sections.push({
      key: "error",
      title: t("system.task.field.error"),
      fields: [{ key: "error", label: t("system.task.field.error"), value: detailTask.value.error }],
    });
  }
  return sections;
});

function statusLabel(status: string): string {
  const map: Record<string, string> = {
    pending: t("system.task.status.pending"),
    running: t("system.task.status.running"),
    completed: t("system.task.status.completed"),
    failed: t("system.task.status.failed"),
  };
  return map[status] || status;
}

function toneForStatus(status: string): string | null {
  const map: Record<string, string> = {
    running: "info",
    completed: "success",
    failed: "danger",
  };
  return map[status] || null;
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  try {
    tasks.value = await fetchTasks({
      status: filters.status || undefined,
      keyword: filters.keyword || undefined,
    });
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.task.loadFailed");
  } finally {
    loading.value = false;
  }
}

function applyFilterState(val: Record<string, unknown>) {
  filters.status = String(val.status ?? "");
  filters.keyword = String(val.keyword ?? "");
}

function resetFilters() {
  filters.status = "";
  filters.keyword = "";
  loadWorkspace();
}

function handlePageSizeChange(size: number) {
  pageSize.value = size;
  page.value = 1;
}

function openDetail(row: TaskRecord) {
  detailTask.value = row;
}

function closeDetail() {
  detailTask.value = null;
}

async function handleCancel(row: TaskRecord) {
  try {
    await cancelTask(row.id);
    await loadWorkspace();
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.task.cancelFailed");
  }
}

async function cancelCurrentTask() {
  if (!detailTask.value) return;
  await handleCancel(detailTask.value);
  closeDetail();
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

.ghost-button {
  padding: 6px 14px;
  border: 1px solid var(--color-border, #e5e7eb);
  border-radius: 6px;
  background: transparent;
  color: var(--color-text, #374151);
  cursor: pointer;
  font-size: 13px;
}

.ghost-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.danger-button {
  padding: 6px 14px;
  border: 1px solid var(--color-danger, #ef4444);
  border-radius: 6px;
  background: var(--color-danger-50, #fef2f2);
  color: var(--color-danger, #ef4444);
  cursor: pointer;
  font-size: 13px;
}

.summary-strip {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 12px;
}
</style>

