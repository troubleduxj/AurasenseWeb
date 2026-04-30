<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.scheduledJob.title')"
      :description="t('system.scheduledJob.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton variant="primary" :disabled="loading" @click="openCreate">
            {{ t('system.scheduledJob.action.create') }}
          </BaseButton>
          <BaseButton variant="ghost" :disabled="loading" @click="loadData">
            {{ loading ? t('common.loading') : t('system.task.action.refresh') }}
          </BaseButton>
        </div>
      </template>
    </MonitorPageHeader>

    <SchemaListSection
      :columns="tableColumns"
      :rows="jobs"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.scheduledJob.loading')"
      :empty-text="t('system.scheduledJob.empty')"
      :row-key="(item) => item.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="pageSize = $event"
      headerless
    />

    <SchemaCrudModal
      :open="modalOpen"
      :is-editing="modalMode === 'edit'"
      :create-title="t('system.scheduledJob.modal.createTitle')"
      :edit-title="t('system.scheduledJob.modal.editTitle')"
      :create-description="t('system.scheduledJob.modal.createDescription')"
      :edit-description="t('system.scheduledJob.modal.editDescription')"
      :sections="formSections"
      v-model="formValue"
      @submit="handleFormSubmit"
      @close="modalOpen = false"
    />

    <SchemaDetailModal
      :open="Boolean(detailJob)"
      :eyebrow="t('system.scheduledJob.detail.title')"
      :title="t('system.scheduledJob.detail.title')"
      :description="t('system.scheduledJob.detail.description')"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="detailJob = null"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton variant="primary" @click="handleRunNow(detailJob!)">
            {{ t('system.scheduledJob.action.runNow') }}
          </BaseButton>
          <BaseButton variant="ghost" @click="openEdit(detailJob!)">
            {{ t('system.scheduledJob.action.edit') }}
          </BaseButton>
          <BaseButton variant="danger" @click="handleDelete(detailJob!)">
            {{ t('system.scheduledJob.action.delete') }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createScheduledJob,
  deleteScheduledJob,
  fetchScheduledJobs,
  runScheduledJobNow,
  updateScheduledJob,
  type ScheduledJobEntry,
} from "@/api/system/scheduled-jobs";
import BaseButton from "@/components/common/BaseButton.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import { formatDateTime } from "@/features/monitor/formatters";

const { t } = useI18n();

const loading = ref(true);
const errorMessage = ref("");
const jobs = ref<ScheduledJobEntry[]>([]);
const page = ref(1);
const pageSize = ref(10);

const modalOpen = ref(false);
const modalMode = ref<"create" | "edit">("create");
const editingId = ref<string>("");

const detailJob = ref<ScheduledJobEntry | null>(null);

const formValue = ref<Record<string, unknown>>({
  name: "",
  description: "",
  task_name: "",
  trigger_type: "cron",
  trigger_config: "",
  args: "",
  kwargs: "",
  enabled: true,
  max_runs: "",
});

const triggerTypeOptions = computed(() => [
  { label: t("system.scheduledJob.triggerType.cron"), value: "cron" },
  { label: t("system.scheduledJob.triggerType.interval"), value: "interval" },
]);

const triggerHelpMap = computed<Record<string, string>>(() => ({
  cron: t("system.scheduledJob.hint.triggerConfigCron"),
  interval: t("system.scheduledJob.hint.triggerConfigInterval"),
}));

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.scheduledJob.section.basic"),
    fields: [
      { key: "name", label: t("system.scheduledJob.field.name"), type: "text", required: true },
      { key: "description", label: t("system.scheduledJob.field.description"), type: "textarea" },
      { key: "task_name", label: t("system.scheduledJob.field.taskName"), type: "text", required: true, hint: t("system.scheduledJob.hint.taskName") },
      { key: "enabled", label: t("system.scheduledJob.field.status"), type: "checkbox" },
    ],
  },
  {
    key: "trigger",
    title: t("system.scheduledJob.section.trigger"),
    fields: [
      { key: "trigger_type", label: t("system.scheduledJob.field.triggerType"), type: "select", options: triggerTypeOptions.value, required: true },
      { key: "trigger_config", label: t("system.scheduledJob.field.triggerConfig"), type: "textarea", required: true, hint: triggerHelpMap.value[String(formValue.value.trigger_type ?? "cron")] },
      { key: "max_runs", label: t("system.scheduledJob.field.maxRuns"), type: "number", hint: t("system.scheduledJob.hint.maxRuns") },
    ],
  },
  {
    key: "params",
    title: t("system.scheduledJob.section.params"),
    fields: [
      { key: "args", label: t("system.scheduledJob.field.args"), type: "textarea", hint: t("system.scheduledJob.hint.args") },
      { key: "kwargs", label: t("system.scheduledJob.field.kwargs"), type: "textarea", hint: t("system.scheduledJob.hint.kwargs") },
    ],
  },
]);

const tableColumns = computed<SchemaTableColumn<ScheduledJobEntry>[]>(() => [
  { key: "name", label: t("system.scheduledJob.field.name"), width: "180px" },
  { key: "task_name", label: t("system.scheduledJob.field.taskName"), width: "160px" },
  { key: "trigger_type", label: t("system.scheduledJob.field.triggerType"), width: "100px", value: (row) => (row.trigger_type === "cron" ? t("system.scheduledJob.triggerType.cron") : t("system.scheduledJob.triggerType.interval")) },
  { key: "enabled", label: t("system.scheduledJob.field.status"), width: "80px", value: (row) => (row.enabled ? t("system.scheduledJob.status.enabled") : t("system.scheduledJob.status.disabled")), tone: (row) => (row.enabled ? "success" : "neutral") },
  { key: "last_run_at", label: t("system.scheduledJob.field.lastRun"), width: "160px", value: (row) => (row.last_run_at ? formatDateTime(row.last_run_at) : "—") },
  { key: "last_status", label: t("system.scheduledJob.field.lastStatus"), width: "100px", value: (row) => row.last_status ?? "—", tone: (row) => {
    if (row.last_status === "success") return "success";
    if (row.last_status === "failed") return "danger";
    return "neutral";
  } },
  { key: "run_count", label: t("system.scheduledJob.field.runCount"), width: "90px" },
  {
    key: "actions",
    label: t("system.task.field.action"),
    width: "200px",
    kind: "actions",
    actions: [
      { key: "detail", label: t("system.task.action.detail"), onClick: (row) => { detailJob.value = row; } },
      { key: "edit", label: t("system.scheduledJob.action.edit"), onClick: (row) => openEdit(row) },
      { key: "run", label: t("system.scheduledJob.action.runNow"), onClick: (row) => handleRunNow(row) },
      { key: "delete", label: t("system.scheduledJob.action.delete"), buttonType: "danger", onClick: (row) => handleDelete(row) },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailJob.value) return [];
  const j = detailJob.value;
  return [
    { key: "name", label: t("system.scheduledJob.field.name"), value: j.name },
    { key: "task_name", label: t("system.scheduledJob.field.taskName"), value: j.task_name },
    { key: "trigger", label: t("system.scheduledJob.field.triggerType"), value: `${j.trigger_type}: ${JSON.stringify(j.trigger_config)}` },
    { key: "enabled", label: t("system.scheduledJob.field.status"), value: j.enabled ? t("system.scheduledJob.status.enabled") : t("system.scheduledJob.status.disabled") },
    { key: "run_count", label: t("system.scheduledJob.field.runCount"), value: String(j.run_count) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailJob.value) return [];
  const j = detailJob.value;
  return [
    {
      key: "history",
      title: t("system.scheduledJob.detail.history"),
      fields: [
        { key: "last_run_at", label: t("system.scheduledJob.field.lastRun"), value: j.last_run_at ? formatDateTime(j.last_run_at) : "—" },
        { key: "last_status", label: t("system.scheduledJob.field.lastStatus"), value: j.last_status ?? "—" },
        { key: "last_error", label: t("system.scheduledJob.field.lastError"), value: j.last_error ?? "—" },
        { key: "next_run_at", label: t("system.scheduledJob.field.nextRun"), value: j.next_run_at ? formatDateTime(j.next_run_at) : "—" },
      ],
    },
    {
      key: "params",
      title: t("system.scheduledJob.detail.params"),
      fields: [
        { key: "args", label: t("system.scheduledJob.field.args"), value: JSON.stringify(j.args) },
        { key: "kwargs", label: t("system.scheduledJob.field.kwargs"), value: JSON.stringify(j.kwargs) },
      ],
    },
  ];
});

async function loadData() {
  loading.value = true;
  errorMessage.value = "";
  try {
    jobs.value = await fetchScheduledJobs();
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.scheduledJob.loadFailed");
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  modalMode.value = "create";
  editingId.value = "";
  formValue.value = {
    name: "",
    description: "",
    task_name: "",
    trigger_type: "cron",
    trigger_config: "",
    args: "",
    kwargs: "",
    enabled: true,
    max_runs: "",
  };
  modalOpen.value = true;
}

function openEdit(row: ScheduledJobEntry) {
  modalMode.value = "edit";
  editingId.value = row.id;
  formValue.value = {
    name: row.name,
    description: row.description ?? "",
    task_name: row.task_name,
    trigger_type: row.trigger_type,
    trigger_config: JSON.stringify(row.trigger_config, null, 2),
    args: JSON.stringify(row.args, null, 2),
    kwargs: JSON.stringify(row.kwargs, null, 2),
    enabled: row.enabled,
    max_runs: row.max_runs ?? "",
  };
  modalOpen.value = true;
}

async function handleFormSubmit() {
  const v = { ...formValue.value };
  try {
    if (v.trigger_config && typeof v.trigger_config === "string" && String(v.trigger_config).trim()) {
      v.trigger_config = JSON.parse(v.trigger_config as string);
    }
    if (v.args && typeof v.args === "string" && String(v.args).trim()) {
      v.args = JSON.parse(v.args as string);
    } else {
      v.args = [];
    }
    if (v.kwargs && typeof v.kwargs === "string" && String(v.kwargs).trim()) {
      v.kwargs = JSON.parse(v.kwargs as string);
    } else {
      v.kwargs = {};
    }
    if (v.max_runs === "" || v.max_runs === null || v.max_runs === undefined) {
      v.max_runs = null;
    } else {
      v.max_runs = Number(v.max_runs);
    }
  } catch {
    errorMessage.value = t("system.scheduledJob.jsonError");
    return;
  }

  try {
    if (modalMode.value === "create") {
      await createScheduledJob(v as unknown as Parameters<typeof createScheduledJob>[0]);
    } else {
      await updateScheduledJob(editingId.value, v as unknown as Parameters<typeof updateScheduledJob>[1]);
    }
    modalOpen.value = false;
    await loadData();
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.scheduledJob.saveFailed");
  }
}

async function handleDelete(row: ScheduledJobEntry) {
  if (!confirm(t("system.scheduledJob.confirmDelete", { name: row.name }))) return;
  try {
    await deleteScheduledJob(row.id);
    detailJob.value = null;
    await loadData();
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.scheduledJob.deleteFailed");
  }
}

async function handleRunNow(row: ScheduledJobEntry) {
  try {
    const res = await runScheduledJobNow(row.id);
    alert(t("system.scheduledJob.runNowSuccess", { taskId: res.task_id }));
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.scheduledJob.runFailed");
  }
}

loadData();
</script>

<style scoped>
.page-toolbar {
  display: flex;
  gap: 8px;
  align-items: center;
}
.detail-toolbar {
  flex-wrap: wrap;
}
</style>

