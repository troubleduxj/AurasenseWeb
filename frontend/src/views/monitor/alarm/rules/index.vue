<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="告警规则"
      description="定义阈值、比较器和持续时间，让设备异常识别从“有数据”走向“有判断”。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadRuleWorkspace">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateAlarmRule" class="primary-button" type="button" @click="openCreateDialog">新增规则</button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="规则总数" :value="rules.length" note="当前已纳入告警引擎的规则模板数量。" tone="accent" />
      <MonitorStatCard label="已启用" :value="enabledCount" note="当前实际参与告警判定的规则数量。" />
      <MonitorStatCard label="严重规则" :value="criticalCount" note="级别为“严重”的规则数量。" tone="warning" />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <SchemaListSection
      :columns="tableColumns"
      :rows="rules"
      :loading="loading"
      :error-message="errorMessage"
      loading-text="正在加载告警规则..."
      empty-text="当前暂无告警规则。"
      :row-key="(item) => item.id"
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
      eyebrow="告警规则"
      create-title="新增告警规则"
      edit-title="编辑告警规则"
      create-description="创建新的告警规则，绑定监测对象并定义触发条件。"
      edit-description="规则编码和作用对象创建后固定，编辑阶段重点维护阈值、等级和启停状态。"
      create-submit-label="创建规则"
      edit-submit-label="保存修改"
      create-loading-label="正在创建规则..."
      edit-loading-label="正在保存规则..."
      @update:model-value="updateFormModel"
      @submit="submitRule"
      @reset="resetRuleForm"
      @close="closeRuleDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import {
  createAlarmRule,
  fetchAlarmRules,
  fetchDeviceFields,
  fetchDevices,
  fetchDeviceTypes,
  updateAlarmRule,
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
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type {
  AlarmComparator,
  AlarmLevel,
  AlarmRule,
  AlarmRuleCreatePayload,
  AlarmRuleUpdatePayload,
  Device,
  DeviceField,
  DeviceType,
} from "@/types/monitor";
import {
  parseJsonObjectInput,
  stringifyJsonObject,
  toNumberInput,
  toOptionalString,
} from "@/utils/monitorForms";

interface AlarmRuleFormState {
  code: string;
  name: string;
  device_type_id: string;
  device_id: string;
  field_id: string;
  level: AlarmLevel;
  comparator: AlarmComparator;
  threshold_value: string;
  recovery_value: string;
  duration_seconds: string;
  enabled: boolean;
  message_template: string;
  rule_config_text: string;
}

const fallbackAlarmLevelOptions: Array<DictionaryOption<AlarmLevel>> = [
  { label: "提示", value: "info" },
  { label: "预警", value: "warning" },
  { label: "严重", value: "critical" },
];

const comparatorOptions: Array<{ label: string; value: AlarmComparator }> = [
  { label: "大于", value: "gt" },
  { label: "大于等于", value: "gte" },
  { label: "小于", value: "lt" },
  { label: "小于等于", value: "lte" },
  { label: "等于", value: "eq" },
  { label: "不等于", value: "ne" },
  { label: "区间", value: "range" },
  { label: "变化率", value: "change_rate" },
];

const comparatorLabelMap: Record<AlarmComparator, string> = Object.fromEntries(
  comparatorOptions.map((option) => [option.value, option.label]),
) as Record<AlarmComparator, string>;

const rules = ref<AlarmRule[]>([]);
const devices = ref<Device[]>([]);
const fields = ref<DeviceField[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const alarmLevelOptions = ref<Array<DictionaryOption<AlarmLevel>>>(fallbackAlarmLevelOptions);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("monitor.alarm.rules");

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
} = useCrudDialog<AlarmRule, AlarmRuleFormState>({
  createEmptyForm,
  mapEntityToForm(rule) {
    return {
      code: rule.code,
      name: rule.name,
      device_type_id: rule.device_type_id ?? "",
      device_id: rule.device_id ?? "",
      field_id: rule.field_id ?? "",
      level: rule.level,
      comparator: rule.comparator,
      threshold_value: rule.threshold_value === null ? "" : String(rule.threshold_value),
      recovery_value: rule.recovery_value === null ? "" : String(rule.recovery_value),
      duration_seconds: String(rule.duration_seconds),
      enabled: rule.enabled,
      message_template: rule.message_template ?? "",
      rule_config_text: stringifyJsonObject(rule.rule_config),
    };
  },
});

const enabledCount = computed(() => rules.value.filter((item) => item.enabled).length);
const criticalCount = computed(() => rules.value.filter((item) => item.level === "critical").length);
const typeNameMap = computed(() => Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])));
const deviceNameMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item.name])));
const fieldNameMap = computed(() => Object.fromEntries(fields.value.map((item) => [item.id, item.name])));
const alarmLevelLabelMap = computed(() => createDictionaryLabelMap(alarmLevelOptions.value));
const canCreateAlarmRule = computed(() => hasPermission("monitor:alarm:rules:create"));
const canUpdateAlarmRule = computed(() => hasPermission("monitor:alarm:rules:update"));

const effectiveTypeId = computed(() => {
  if (form.device_type_id) {
    return form.device_type_id;
  }

  if (form.device_id) {
    return devices.value.find((item) => item.id === form.device_id)?.device_type_id ?? "";
  }

  return "";
});

const filteredDevices = computed(() => {
  if (!form.device_type_id) {
    return devices.value;
  }

  return devices.value.filter((item) => item.device_type_id === form.device_type_id);
});

const filteredFields = computed(() => {
  if (!effectiveTypeId.value) {
    return fields.value;
  }

  return fields.value.filter((item) => item.device_type_id === effectiveTypeId.value);
});

const tableColumns = computed<SchemaTableColumn<AlarmRule>[]>(() => [
  {
    key: "name",
    label: "规则",
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => item.code,
    width: "18%",
  },
  {
    key: "scope",
    label: "作用范围",
    value: (item) => scopeLabel(item),
    width: "18%",
  },
  {
    key: "level",
    label: "等级",
    kind: "tag",
    value: (item) => alarmLevelLabelMap.value[item.level] ?? item.level,
    align: "center",
    width: "100px",
  },
  {
    key: "comparator",
    label: "比较器",
    value: (item) => comparatorLabelMap[item.comparator] ?? item.comparator,
    align: "center",
    width: "110px",
  },
  {
    key: "threshold_value",
    label: "阈值",
    value: (item) => item.threshold_value ?? "-",
    align: "center",
    width: "100px",
  },
  {
    key: "recovery_value",
    label: "恢复值",
    value: (item) => item.recovery_value ?? "-",
    align: "center",
    width: "100px",
  },
  {
    key: "duration_seconds",
    label: "持续时长",
    value: (item) => `${item.duration_seconds} 秒`,
    align: "center",
    width: "110px",
  },
  {
    key: "enabled",
    label: "状态",
    kind: "status",
    value: (item) => (item.enabled ? "启用" : "停用"),
    tone: (item) => (item.enabled ? "online" : "offline"),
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
        visible: () => canUpdateAlarmRule.value,
        onClick: (item) => openEditDialog(item),
      },
    ],
  },
]);

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "identity",
    title: "规则身份",
    description: "绑定规则编码、名称与监测对象范围。",
    fields: [
      {
        key: "code",
        label: "规则编码",
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: "规则名称",
        disabled: submitting.value,
        required: true,
      },
      {
        key: "device_type_id",
        label: "设备类型",
        type: "select",
        disabled: isEditing.value || submitting.value,
        options: [{ label: "不限设备类型", value: "" }, ...deviceTypes.value.map((item) => ({ label: item.name, value: item.id }))],
      },
      {
        key: "device_id",
        label: "设备",
        type: "select",
        disabled: isEditing.value || submitting.value,
        options: [{ label: "不限设备", value: "" }, ...filteredDevices.value.map((item) => ({ label: item.name, value: item.id }))],
      },
      {
        key: "field_id",
        label: "字段",
        type: "select",
        disabled: isEditing.value || submitting.value,
        options: [{ label: "不限字段", value: "" }, ...filteredFields.value.map((item) => ({ label: item.name, value: item.id }))],
      },
    ],
  },
  {
    key: "trigger",
    title: "触发条件",
    description: "维护等级、比较方式、阈值与持续时间。",
    fields: [
      {
        key: "level",
        label: "等级",
        type: "select",
        disabled: submitting.value,
        options: alarmLevelOptions.value,
      },
      {
        key: "comparator",
        label: "比较器",
        type: "select",
        disabled: submitting.value,
        options: comparatorOptions,
      },
      {
        key: "threshold_value",
        label: "阈值",
        type: "number",
        disabled: submitting.value,
        step: 0.1,
      },
      {
        key: "recovery_value",
        label: "恢复值",
        type: "number",
        disabled: submitting.value,
        step: 0.1,
      },
      {
        key: "duration_seconds",
        label: "持续秒数",
        type: "number",
        disabled: submitting.value,
        min: 0,
        step: 1,
        required: true,
      },
      {
        key: "enabled",
        label: "启用",
        type: "checkbox",
        disabled: submitting.value,
        hint: "关闭后规则保留配置，但不参与实时判定。",
      },
    ],
  },
  {
    key: "payload",
    title: "通知与扩展",
    description: "维护告警消息模板和规则附加配置。",
    fields: [
      {
        key: "message_template",
        label: "消息模板",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
      {
        key: "rule_config_text",
        label: "规则配置",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 7,
        variant: "code",
      },
    ],
  },
]);

function createEmptyForm(): AlarmRuleFormState {
  return {
    code: "",
    name: "",
    device_type_id: "",
    device_id: "",
    field_id: "",
    level: "warning",
    comparator: "gte",
    threshold_value: "",
    recovery_value: "",
    duration_seconds: "0",
    enabled: true,
    message_template: "",
    rule_config_text: '{\n  "notify_channels": ["ui"]\n}',
  };
}

function scopeLabel(rule: AlarmRule): string {
  if (rule.device_id) {
    return deviceNameMap.value[rule.device_id] || "设备范围";
  }

  if (rule.field_id) {
    return fieldNameMap.value[rule.field_id] || "字段范围";
  }

  if (rule.device_type_id) {
    return typeNameMap.value[rule.device_type_id] || "类型范围";
  }

  return "全局";
}

function toOptionalNumber(value: string): number | null {
  const trimmed = value.trim();
  return trimmed === "" ? null : toNumberInput(trimmed);
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: AlarmRule) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeRuleDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetRuleForm() {
  fieldErrors.value = {};
  resetForm();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof AlarmRuleFormState] !== next[key]);
  const nextForm = { ...(next as AlarmRuleFormState) };

  if (changedKeys.includes("device_type_id") && nextForm.device_type_id) {
    const nextDevice = devices.value.find((item) => item.id === nextForm.device_id);
    const nextField = fields.value.find((item) => item.id === nextForm.field_id);

    if (nextDevice && nextDevice.device_type_id !== nextForm.device_type_id) {
      nextForm.device_id = "";
    }

    if (nextField && nextField.device_type_id !== nextForm.device_type_id) {
      nextForm.field_id = "";
    }
  }

  if (changedKeys.includes("device_id")) {
    const nextDevice = devices.value.find((item) => item.id === nextForm.device_id);
    if (nextDevice) {
      nextForm.device_type_id = nextDevice.device_type_id;

      const nextField = fields.value.find((item) => item.id === nextForm.field_id);
      if (nextField && nextField.device_type_id !== nextDevice.device_type_id) {
        nextForm.field_id = "";
      }
    }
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

  if (!isEditing.value && !form.code.trim()) {
    nextErrors.code = "请输入规则编码。";
  }

  if (!form.name.trim()) {
    nextErrors.name = "请输入规则名称。";
  }

  if (!form.duration_seconds.trim()) {
    nextErrors.duration_seconds = "请输入持续秒数。";
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadRuleWorkspace() {
  await runLoad(async () => {
    const [ruleList, typeList, deviceList, fieldList, dictionaryAlarmLevelOptions] = await Promise.all([
      fetchAlarmRules(),
      fetchDeviceTypes(),
      fetchDevices(),
      fetchDeviceFields(),
      loadDictionaryOptions<AlarmLevel>("alarm_level", fallbackAlarmLevelOptions),
    ]);

    rules.value = ruleList;
    deviceTypes.value = typeList;
    devices.value = deviceList;
    fields.value = fieldList;
    alarmLevelOptions.value = dictionaryAlarmLevelOptions;
  }, "加载告警规则失败。");
}

async function submitRule() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: async () => {
      const payload: AlarmRuleCreatePayload = {
        code: form.code.trim(),
        name: form.name.trim(),
        device_type_id: toOptionalString(form.device_type_id),
        device_id: toOptionalString(form.device_id),
        field_id: toOptionalString(form.field_id),
        level: form.level,
        comparator: form.comparator,
        threshold_value: toOptionalNumber(form.threshold_value),
        recovery_value: toOptionalNumber(form.recovery_value),
        duration_seconds: toNumberInput(form.duration_seconds),
        enabled: form.enabled,
        message_template: toOptionalString(form.message_template),
        rule_config: parseJsonObjectInput("规则配置", form.rule_config_text),
      };

      return createAlarmRule(payload);
    },
    update: async (ruleId) => {
      const payload: AlarmRuleUpdatePayload = {
        name: form.name.trim(),
        level: form.level,
        comparator: form.comparator,
        threshold_value: toOptionalNumber(form.threshold_value),
        recovery_value: toOptionalNumber(form.recovery_value),
        duration_seconds: toNumberInput(form.duration_seconds),
        enabled: form.enabled,
        message_template: toOptionalString(form.message_template),
        rule_config: parseJsonObjectInput("规则配置", form.rule_config_text),
      };

      return updateAlarmRule(ruleId, payload);
    },
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadRuleWorkspace();
    },
    getSuccessMessage: (rule, mode) =>
      mode === "create" ? `告警规则“${rule.name}”已创建。` : `告警规则“${rule.name}”已更新。`,
    errorMessage: "保存告警规则失败。",
  });
}

onMounted(() => {
  void loadRuleWorkspace();
});
</script>

