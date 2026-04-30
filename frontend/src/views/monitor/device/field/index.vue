<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="监测字段"
      description="监测字段是设备类型与采集数据之间的桥梁，统一管理字段模板、采集属性和告警参与能力。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadFieldData">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateField" class="primary-button" type="button" @click="openCreateDialog">新增字段</button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="字段总数" :value="fields.length" note="统一进入监测模型的字段模板数量。" tone="accent" />
      <MonitorStatCard label="启用告警" :value="alarmEnabledCount" note="已纳入告警策略候选范围的字段数量。" />
      <MonitorStatCard label="所属类型" :value="typeCount" note="当前字段覆盖的设备类型数量。" tone="warning" />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <SchemaListSection
      :columns="tableColumns"
      :rows="fields"
      :loading="loading"
      :error-message="errorMessage"
      loading-text="正在加载监测字段..."
      empty-text="当前暂无监测字段。"
      :row-key="(field) => field.id"
      headerless
    />

    <SchemaCrudModal
      :open="modalOpen"
      :loading="submitting"
      :is-editing="isEditing"
      :model-value="form"
      :sections="formSections"
      :errors="fieldErrors"
      :error-message="submitError"
      eyebrow="监测字段"
      create-title="新增监测字段"
      edit-title="编辑监测字段"
      create-description="创建新的字段模板，用于设备类型下的测点建模。"
      edit-description="字段编码、数据类型和所属设备类型创建后固定，编辑阶段重点维护采集与告警属性。"
      create-submit-label="创建字段"
      edit-submit-label="保存修改"
      create-loading-label="正在创建字段..."
      edit-loading-label="正在保存字段..."
      @update:model-value="updateFormModel"
      @submit="submitField"
      @reset="resetFieldForm"
      @close="closeFieldDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import {
  createDeviceField,
  fetchDeviceFields,
  fetchDeviceTypes,
  updateDeviceField,
} from "@/api/monitor/catalog";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import type {
  CollectMode,
  DeviceField,
  DeviceFieldCreatePayload,
  DeviceFieldUpdatePayload,
  DeviceType,
  FieldDataType,
} from "@/types/monitor";
import { parseJsonObjectInput, stringifyJsonObject, toNumberInput, toOptionalString } from "@/utils/monitorForms";

interface FieldFormState {
  device_type_id: string;
  code: string;
  name: string;
  data_type: FieldDataType;
  unit: string;
  source_path: string;
  collect_mode: CollectMode;
  required: boolean;
  alarm_enabled: boolean;
  sort: string;
  description: string;
  field_config_text: string;
}

const dataTypeOptions: Array<{ label: string; value: FieldDataType }> = [
  { label: "整数", value: "integer" },
  { label: "浮点数", value: "float" },
  { label: "布尔值", value: "boolean" },
  { label: "文本", value: "string" },
  { label: "枚举", value: "enum" },
];

const collectModeOptions: Array<{ label: string; value: CollectMode }> = [
  { label: "轮询采集", value: "polling" },
  { label: "订阅采集", value: "subscription" },
  { label: "计算字段", value: "calculated" },
];

const dataTypeLabelMap: Record<FieldDataType, string> = Object.fromEntries(
  dataTypeOptions.map((option) => [option.value, option.label]),
) as Record<FieldDataType, string>;

const collectModeLabelMap: Record<CollectMode, string> = Object.fromEntries(
  collectModeOptions.map((option) => [option.value, option.label]),
) as Record<CollectMode, string>;

const fields = ref<DeviceField[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("monitor.device.field");

const {
  loading,
  submitting,
  modalOpen,
  errorMessage,
  submitError,
  submitSuccess,
  isEditing,
  form,
  applyFormState,
  resetForm,
  closeModal,
  startCreate,
  startEdit,
  runLoad,
  runSubmit,
} = useCrudDialog<DeviceField, FieldFormState>({
  createEmptyForm,
  mapEntityToForm(field) {
    return {
      device_type_id: field.device_type_id,
      code: field.code,
      name: field.name,
      data_type: field.data_type,
      unit: field.unit ?? "",
      source_path: field.source_path ?? "",
      collect_mode: field.collect_mode,
      required: field.required,
      alarm_enabled: field.alarm_enabled,
      sort: String(field.sort),
      description: field.description ?? "",
      field_config_text: stringifyJsonObject(field.field_config),
    };
  },
});

const alarmEnabledCount = computed(() => fields.value.filter((item) => item.alarm_enabled).length);
const typeCount = computed(() => new Set(fields.value.map((item) => item.device_type_id)).size);
const typeNameMap = computed(() => Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])));
const canCreateField = computed(() => hasPermission("monitor:device:field:create"));
const canUpdateField = computed(() => hasPermission("monitor:device:field:update"));

const tableColumns = computed<SchemaTableColumn<DeviceField>[]>(() => [
  {
    key: "name",
    label: "字段",
    kind: "meta",
    value: (field) => field.name,
    meta: (field) => field.code,
    width: "22%",
  },
  {
    key: "device_type_id",
    label: "设备类型",
    value: (field) => typeNameMap.value[field.device_type_id] || field.device_type_id,
  },
  {
    key: "data_type",
    label: "数据类型",
    value: (field) => dataTypeLabelMap[field.data_type] ?? field.data_type,
  },
  {
    key: "collect_mode",
    label: "采集方式",
    value: (field) => collectModeLabelMap[field.collect_mode] ?? field.collect_mode,
  },
  {
    key: "unit",
    label: "单位",
    value: (field) => field.unit || "-",
  },
  {
    key: "source_path",
    label: "来源路径",
    value: (field) => field.source_path || "-",
  },
  {
    key: "alarm_enabled",
    label: "告警",
    kind: "status",
    value: (field) => (field.alarm_enabled ? "启用" : "关闭"),
    tone: (field) => (field.alarm_enabled ? "warning" : "offline"),
    align: "center",
    width: "100px",
  },
  {
    key: "actions",
    label: "操作",
    kind: "actions",
    width: "120px",
    actions: [
      {
        key: "edit",
        label: "编辑",
        visible: () => canUpdateField.value,
        onClick: (field) => openEditDialog(field),
      },
    ],
  },
]);

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "identity",
    title: "字段身份",
    description: "定义字段编码、名称、所属设备类型和数据类型。",
    fields: [
      {
        key: "code",
        label: "字段编码",
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: "字段名称",
        disabled: submitting.value,
        required: true,
      },
      {
        key: "device_type_id",
        label: "设备类型",
        type: "select",
        disabled: isEditing.value || submitting.value,
        required: true,
        options: [
          { label: "请选择设备类型", value: "" },
          ...deviceTypes.value.map((item) => ({ label: item.name, value: item.id })),
        ],
      },
      {
        key: "data_type",
        label: "数据类型",
        type: "select",
        disabled: isEditing.value || submitting.value,
        required: true,
        options: dataTypeOptions,
      },
    ],
  },
  {
    key: "collection",
    title: "采集属性",
    description: "定义字段如何被采集、排序展示，以及与实时采集路径的关系。",
    fields: [
      {
        key: "collect_mode",
        label: "采集方式",
        type: "select",
        disabled: submitting.value,
        options: collectModeOptions,
      },
      {
        key: "sort",
        label: "排序",
        type: "number",
        disabled: submitting.value,
        min: 0,
        step: 1,
        required: true,
      },
      {
        key: "unit",
        label: "单位",
        disabled: submitting.value,
      },
      {
        key: "source_path",
        label: "来源路径",
        disabled: submitting.value,
        visibleWhen: { key: "collect_mode", notEquals: "calculated" },
        hint: "计算字段无需填写来源路径，由公式或后处理逻辑生成。",
      },
    ],
  },
  {
    key: "governance",
    title: "治理配置",
    description: "维护字段说明、扩展配置以及是否参与建模与告警。",
    fields: [
      {
        key: "description",
        label: "说明",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
      {
        key: "field_config_text",
        label: "字段配置",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 7,
        variant: "code",
      },
      {
        key: "required",
        label: "必填",
        type: "checkbox",
        disabled: submitting.value,
        hint: "用于标记建模时该字段是否必须配置。",
      },
      {
        key: "alarm_enabled",
        label: "启用告警",
        type: "checkbox",
        disabled: submitting.value,
        hint: "启用后该字段可作为告警规则的候选测点。",
      },
    ],
  },
]);

function createEmptyForm(): FieldFormState {
  return {
    device_type_id: "",
    code: "",
    name: "",
    data_type: "float",
    unit: "",
    source_path: "",
    collect_mode: "polling",
    required: false,
    alarm_enabled: false,
    sort: "0",
    description: "",
    field_config_text: "{}",
  };
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(field: DeviceField) {
  fieldErrors.value = {};
  startEdit(field);
}

function closeFieldDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetFieldForm() {
  fieldErrors.value = {};
  resetForm();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof FieldFormState] !== next[key]);
  const nextForm = { ...(next as FieldFormState) };

  if (changedKeys.includes("collect_mode") && nextForm.collect_mode === "calculated") {
    nextForm.source_path = "";
  }

  applyFormState(nextForm);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...fieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  fieldErrors.value = nextErrors;
}

function validateForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!form.code.trim()) {
    nextErrors.code = "请输入字段编码。";
  }

  if (!form.name.trim()) {
    nextErrors.name = "请输入字段名称。";
  }

  if (!form.device_type_id) {
    nextErrors.device_type_id = "请选择设备类型。";
  }

  if (!form.sort.trim()) {
    nextErrors.sort = "请输入排序值。";
  }

  if (form.collect_mode !== "calculated" && !form.source_path.trim()) {
    nextErrors.source_path = "轮询或订阅采集字段必须填写来源路径。";
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadFieldData() {
  await runLoad(async () => {
    const [fieldList, typeList] = await Promise.all([fetchDeviceFields(), fetchDeviceTypes()]);
    fields.value = fieldList;
    deviceTypes.value = typeList;
  }, "加载监测字段失败。");
}

async function submitField() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: async () => {
      const payload: DeviceFieldCreatePayload = {
        device_type_id: form.device_type_id,
        code: form.code.trim(),
        name: form.name.trim(),
        data_type: form.data_type,
        unit: toOptionalString(form.unit),
        source_path: toOptionalString(form.source_path),
        collect_mode: form.collect_mode,
        required: form.required,
        alarm_enabled: form.alarm_enabled,
        sort: toNumberInput(form.sort),
        description: toOptionalString(form.description),
        field_config: parseJsonObjectInput("字段配置", form.field_config_text),
      };

      return createDeviceField(payload);
    },
    update: async (fieldId) => {
      const payload: DeviceFieldUpdatePayload = {
        name: form.name.trim(),
        unit: toOptionalString(form.unit),
        source_path: toOptionalString(form.source_path),
        collect_mode: form.collect_mode,
        required: form.required,
        alarm_enabled: form.alarm_enabled,
        sort: toNumberInput(form.sort),
        description: toOptionalString(form.description),
        field_config: parseJsonObjectInput("字段配置", form.field_config_text),
      };

      return updateDeviceField(fieldId, payload);
    },
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadFieldData();
    },
    getSuccessMessage: (field, mode) =>
      mode === "create" ? `字段“${field.name}”已创建。` : `字段“${field.name}”已更新。`,
    errorMessage: "保存监测字段失败。",
  });
}

onMounted(() => {
  void loadFieldData();
});
</script>

