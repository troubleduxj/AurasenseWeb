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
    >
      <template #field-trigger_config>
        <div class="scheduled-job-builder scheduled-job-trigger-panel">
          <div class="scheduled-job-builder__header">
            <div>
              <strong>{{ t("system.scheduledJob.form.triggerBuilderTitle") }}</strong>
              <p>
                {{
                  formValue.trigger_type === "cron"
                    ? t("system.scheduledJob.form.triggerBuilderCronDescription")
                    : t("system.scheduledJob.form.triggerBuilderIntervalDescription")
                }}
              </p>
            </div>
            <span class="scheduled-job-trigger-badge">
              {{
                formValue.trigger_type === "cron"
                  ? t("system.scheduledJob.form.badgeCron")
                  : t("system.scheduledJob.form.badgeInterval")
              }}
            </span>
          </div>

          <div v-if="formValue.trigger_type === 'cron'" class="scheduled-job-grid">
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.minute')">
              <BaseInput
                :model-value="readStringField('cron_minute')"
                :placeholder="t('system.scheduledJob.form.cron.minutePlaceholder')"
                @update:model-value="updateField('cron_minute', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.hour')">
              <BaseInput
                :model-value="readStringField('cron_hour')"
                :placeholder="t('system.scheduledJob.form.cron.hourPlaceholder')"
                @update:model-value="updateField('cron_hour', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.day')">
              <BaseInput
                :model-value="readStringField('cron_day')"
                :placeholder="t('system.scheduledJob.form.cron.dayPlaceholder')"
                @update:model-value="updateField('cron_day', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.month')">
              <BaseInput
                :model-value="readStringField('cron_month')"
                :placeholder="t('system.scheduledJob.form.cron.monthPlaceholder')"
                @update:model-value="updateField('cron_month', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.dayOfWeek')">
              <BaseInput
                :model-value="readStringField('cron_day_of_week')"
                :placeholder="t('system.scheduledJob.form.cron.dayOfWeekPlaceholder')"
                @update:model-value="updateField('cron_day_of_week', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.cron.timezone')">
              <BaseInput
                :model-value="readStringField('cron_timezone')"
                :placeholder="t('system.scheduledJob.form.cron.timezonePlaceholder')"
                @update:model-value="updateField('cron_timezone', $event)"
              />
            </BaseFieldShell>
          </div>

          <div v-else class="scheduled-job-grid">
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.weeks')">
              <BaseInput
                type="number"
                min="0"
                :model-value="readStringField('interval_weeks')"
                :placeholder="t('system.scheduledJob.form.interval.numberPlaceholder')"
                @update:model-value="updateField('interval_weeks', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.days')">
              <BaseInput
                type="number"
                min="0"
                :model-value="readStringField('interval_days')"
                :placeholder="t('system.scheduledJob.form.interval.numberPlaceholder')"
                @update:model-value="updateField('interval_days', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.hours')">
              <BaseInput
                type="number"
                min="0"
                :model-value="readStringField('interval_hours')"
                :placeholder="t('system.scheduledJob.form.interval.numberPlaceholder')"
                @update:model-value="updateField('interval_hours', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.minutes')">
              <BaseInput
                type="number"
                min="0"
                :model-value="readStringField('interval_minutes')"
                :placeholder="t('system.scheduledJob.form.interval.numberPlaceholder')"
                @update:model-value="updateField('interval_minutes', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.seconds')">
              <BaseInput
                type="number"
                min="0"
                :model-value="readStringField('interval_seconds')"
                :placeholder="t('system.scheduledJob.form.interval.numberPlaceholder')"
                @update:model-value="updateField('interval_seconds', $event)"
              />
            </BaseFieldShell>
            <BaseFieldShell :label="t('system.scheduledJob.form.interval.timezone')">
              <BaseInput
                :model-value="readStringField('interval_timezone')"
                :placeholder="t('system.scheduledJob.form.interval.timezonePlaceholder')"
                @update:model-value="updateField('interval_timezone', $event)"
              />
            </BaseFieldShell>
          </div>
        </div>
      </template>

      <template #field-args>
        <div class="scheduled-job-builder scheduled-job-param-card">
          <div class="scheduled-job-builder__header">
            <div>
              <strong>{{ t("system.scheduledJob.form.argsBuilderTitle") }}</strong>
              <p>{{ t("system.scheduledJob.form.argsBuilderDescription") }}</p>
            </div>
          </div>
          <BaseInput
            variant="textarea"
            class="scheduled-job-editor"
            :rows="7"
            :model-value="readStringField('args_text')"
            :placeholder="t('system.scheduledJob.form.argsTextPlaceholder')"
            @update:model-value="updateField('args_text', $event)"
          />
          <p class="scheduled-job-helper-copy">
            {{ t("system.scheduledJob.form.argsHelper") }}
          </p>
        </div>
      </template>

      <template #field-kwargs>
        <div class="scheduled-job-builder scheduled-job-param-card">
          <div class="scheduled-job-builder__header">
            <div>
              <strong>{{ t("system.scheduledJob.form.kwargsBuilderTitle") }}</strong>
              <p>{{ t("system.scheduledJob.form.kwargsBuilderDescription") }}</p>
            </div>
          </div>
          <BaseInput
            variant="textarea"
            class="scheduled-job-editor"
            :rows="7"
            :model-value="readStringField('kwargs_text')"
            :placeholder="t('system.scheduledJob.form.kwargsTextPlaceholder')"
            @update:model-value="updateField('kwargs_text', $event)"
          />
          <p class="scheduled-job-helper-copy">
            {{ t("system.scheduledJob.form.kwargsHelper") }}
          </p>
        </div>
      </template>
    </SchemaCrudModal>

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
import BaseFieldShell from "@/components/common/BaseFieldShell.vue";
import BaseInput from "@/components/common/BaseInput.vue";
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
  trigger_config: {},
  cron_minute: "0",
  cron_hour: "2",
  cron_day: "*",
  cron_month: "*",
  cron_day_of_week: "*",
  cron_timezone: "Asia/Shanghai",
  interval_weeks: "",
  interval_days: "",
  interval_hours: "",
  interval_minutes: "5",
  interval_seconds: "",
  interval_timezone: "Asia/Shanghai",
  args: [],
  args_text: "",
  kwargs: {},
  kwargs_text: "",
  enabled: true,
  max_runs: "",
});

const taskNameOptions = [
  { label: "send.email", value: "send.email" },
];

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
    description: t("system.scheduledJob.form.basicDescription"),
    fields: [
      { key: "name", label: t("system.scheduledJob.field.name"), type: "text", required: true },
      { key: "description", label: t("system.scheduledJob.field.description"), type: "textarea" },
      {
        key: "task_name",
        label: t("system.scheduledJob.field.taskName"),
        type: "select",
        options: taskNameOptions,
        required: true,
        hint: t("system.scheduledJob.hint.taskName"),
      },
      { key: "enabled", label: t("system.scheduledJob.field.status"), type: "checkbox" },
    ],
  },
  {
    key: "trigger",
    title: t("system.scheduledJob.section.trigger"),
    description: t("system.scheduledJob.form.triggerSectionDescription"),
    fields: [
      { key: "trigger_type", label: t("system.scheduledJob.field.triggerType"), type: "select", options: triggerTypeOptions.value, required: true },
      {
        key: "trigger_config",
        label: t("system.scheduledJob.field.triggerConfig"),
        type: "custom",
        required: true,
        fullWidth: true,
        hint: triggerHelpMap.value[String(formValue.value.trigger_type ?? "cron")],
      },
      { key: "max_runs", label: t("system.scheduledJob.field.maxRuns"), type: "number", hint: t("system.scheduledJob.hint.maxRuns") },
    ],
  },
  {
    key: "params",
    title: t("system.scheduledJob.section.params"),
    description: t("system.scheduledJob.form.paramsSectionDescription"),
    fields: [
      { key: "args", label: t("system.scheduledJob.field.args"), type: "custom", fullWidth: true, hint: t("system.scheduledJob.hint.args") },
      { key: "kwargs", label: t("system.scheduledJob.field.kwargs"), type: "custom", fullWidth: true, hint: t("system.scheduledJob.hint.kwargs") },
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
    task_name: "send.email",
    trigger_type: "cron",
    trigger_config: {},
    cron_minute: "0",
    cron_hour: "2",
    cron_day: "*",
    cron_month: "*",
    cron_day_of_week: "*",
    cron_timezone: "Asia/Shanghai",
    interval_weeks: "",
    interval_days: "",
    interval_hours: "",
    interval_minutes: "5",
    interval_seconds: "",
    interval_timezone: "Asia/Shanghai",
    args: [],
    args_text: "",
    kwargs: {},
    kwargs_text: "",
    enabled: true,
    max_runs: "",
  };
  modalOpen.value = true;
}

function openEdit(row: ScheduledJobEntry) {
  modalMode.value = "edit";
  editingId.value = row.id;
  const triggerFields = mapTriggerConfigToForm(row.trigger_type, row.trigger_config);
  formValue.value = {
    name: row.name,
    description: row.description ?? "",
    task_name: row.task_name,
    trigger_type: row.trigger_type,
    trigger_config: row.trigger_config,
    ...triggerFields,
    args: row.args,
    args_text: stringifyArgsForEditor(row.args),
    kwargs: row.kwargs,
    kwargs_text: stringifyKwargsForEditor(row.kwargs),
    enabled: row.enabled,
    max_runs: row.max_runs ?? "",
  };
  modalOpen.value = true;
}

async function handleFormSubmit() {
  const v = { ...formValue.value };
  try {
    v.trigger_config = buildTriggerConfig(v);
    v.args = parseArgsText(readStringField("args_text"));
    v.kwargs = parseKwargsText(readStringField("kwargs_text"));
    if (v.max_runs === "" || v.max_runs === null || v.max_runs === undefined) {
      v.max_runs = null;
    } else {
      v.max_runs = Number(v.max_runs);
    }
  } catch {
    errorMessage.value = t("system.scheduledJob.jsonError");
    return;
  }

  delete v.cron_minute;
  delete v.cron_hour;
  delete v.cron_day;
  delete v.cron_month;
  delete v.cron_day_of_week;
  delete v.cron_timezone;
  delete v.interval_weeks;
  delete v.interval_days;
  delete v.interval_hours;
  delete v.interval_minutes;
  delete v.interval_seconds;
  delete v.interval_timezone;
  delete v.args_text;
  delete v.kwargs_text;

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

function readStringField(key: string): string {
  const value = formValue.value[key];
  return value == null ? "" : String(value);
}

function updateField(key: string, value: unknown) {
  formValue.value = {
    ...formValue.value,
    [key]: value,
  };
}

function mapTriggerConfigToForm(triggerType: string, triggerConfig: Record<string, unknown>) {
  return {
    cron_minute: String(triggerConfig.minute ?? "0"),
    cron_hour: String(triggerConfig.hour ?? "2"),
    cron_day: String(triggerConfig.day ?? "*"),
    cron_month: String(triggerConfig.month ?? "*"),
    cron_day_of_week: String(triggerConfig.day_of_week ?? "*"),
    cron_timezone: String(triggerConfig.timezone ?? "Asia/Shanghai"),
    interval_weeks: triggerType === "interval" && triggerConfig.weeks != null ? String(triggerConfig.weeks) : "",
    interval_days: triggerType === "interval" && triggerConfig.days != null ? String(triggerConfig.days) : "",
    interval_hours: triggerType === "interval" && triggerConfig.hours != null ? String(triggerConfig.hours) : "",
    interval_minutes: triggerType === "interval" && triggerConfig.minutes != null ? String(triggerConfig.minutes) : "",
    interval_seconds: triggerType === "interval" && triggerConfig.seconds != null ? String(triggerConfig.seconds) : "",
    interval_timezone: String(triggerConfig.timezone ?? "Asia/Shanghai"),
  };
}

function buildTriggerConfig(model: Record<string, unknown>): Record<string, unknown> {
  if (model.trigger_type === "interval") {
    const intervalConfig: Record<string, unknown> = {};
    const intervalKeys = [
      ["weeks", model.interval_weeks],
      ["days", model.interval_days],
      ["hours", model.interval_hours],
      ["minutes", model.interval_minutes],
      ["seconds", model.interval_seconds],
    ] as const;

    intervalKeys.forEach(([key, value]) => {
      const normalized = String(value ?? "").trim();
      if (!normalized) {
        return;
      }
      const parsed = Number(normalized);
      if (Number.isFinite(parsed) && parsed > 0) {
        intervalConfig[key] = parsed;
      }
    });

    if (Object.keys(intervalConfig).length === 0) {
      intervalConfig.minutes = 5;
    }

    const timezone = String(model.interval_timezone ?? "").trim();
    if (timezone) {
      intervalConfig.timezone = timezone;
    }

    return intervalConfig;
  }

  return {
    minute: String(model.cron_minute ?? "*").trim() || "*",
    hour: String(model.cron_hour ?? "*").trim() || "*",
    day: String(model.cron_day ?? "*").trim() || "*",
    month: String(model.cron_month ?? "*").trim() || "*",
    day_of_week: String(model.cron_day_of_week ?? "*").trim() || "*",
    timezone: String(model.cron_timezone ?? "").trim() || "Asia/Shanghai",
  };
}

function stringifyArgsForEditor(args: unknown[]): string {
  return args.map((item) => JSON.stringify(item)).join("\n");
}

function stringifyKwargsForEditor(kwargs: Record<string, unknown>): string {
  return Object.entries(kwargs)
    .map(([key, value]) => `${key}=${JSON.stringify(value)}`)
    .join("\n");
}

function parseArgsText(value: string): unknown[] {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean)
    .map((item) => parseLooseValue(item));
}

function parseKwargsText(value: string): Record<string, unknown> {
  return value
    .split("\n")
    .map((item) => item.trim())
    .filter(Boolean)
    .reduce<Record<string, unknown>>((accumulator, line) => {
      const separatorIndex = line.indexOf("=");
      if (separatorIndex <= 0) {
        throw new Error("Invalid kwargs line");
      }
      const key = line.slice(0, separatorIndex).trim();
      const rawValue = line.slice(separatorIndex + 1).trim();
      if (!key) {
        throw new Error("Invalid kwargs key");
      }
      accumulator[key] = parseLooseValue(rawValue);
      return accumulator;
    }, {});
}

function parseLooseValue(value: string): unknown {
  const normalized = value.trim();
  if (!normalized) {
    return "";
  }

  if (
    normalized === "true" ||
    normalized === "false" ||
    normalized === "null" ||
    normalized.startsWith("{") ||
    normalized.startsWith("[") ||
    normalized.startsWith("\"")
  ) {
    return JSON.parse(normalized);
  }

  const parsedNumber = Number(normalized);
  if (!Number.isNaN(parsedNumber) && normalized !== "") {
    return parsedNumber;
  }

  return normalized;
}

loadData();
</script>


