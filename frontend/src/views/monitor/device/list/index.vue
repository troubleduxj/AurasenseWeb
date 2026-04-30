<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="设备台账"
      description="统一维护监测设备的身份信息、类型映射、数据源归属与运行状态，作为设备监测平台的核心资产台账。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadRegistryData">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateDevice" class="primary-button" type="button" @click="openCreateDialog">
            新增设备
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        label="设备总数"
        :value="devices.length"
        note="当前已纳入监测范围的设备总量。"
        tone="accent"
      />
      <MonitorStatCard
        label="在线设备"
        :value="onlineCount"
        note="当前运行状态为在线的设备数量。"
      />
      <MonitorStatCard
        label="维护中"
        :value="maintenanceCount"
        note="当前处于维护状态的设备数量。"
        tone="warning"
      />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <SchemaListSection
      :columns="tableColumns"
      :rows="devices"
      :loading="loading"
      :error-message="errorMessage"
      loading-text="正在加载设备数据..."
      empty-text="当前暂无设备数据。"
      :row-key="(device) => device.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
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
      eyebrow="设备台账"
      create-title="新增设备"
      edit-title="编辑设备"
      create-description="建设新的监测设备档案，并绑定对应的设备类型和数据源。"
      edit-description="维护设备的运行状态、资产信息和扩展元数据，保持设备台账持续可用。"
      create-submit-label="创建设备"
      edit-submit-label="保存修改"
      create-loading-label="正在创建设备..."
      edit-loading-label="正在保存设备..."
      @update:model-value="updateFormModel"
      @submit="submitDevice"
      @reset="resetDeviceForm"
      @close="closeDeviceDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { createDevice, updateDevice } from "@/api/monitor/catalog";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { fetchMonitorCatalogWorkspace } from "@/features/monitor/workspace";
import { hasPermission } from "@/features/system/access";
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type {
  Datasource,
  Device,
  DeviceCreatePayload,
  DeviceStatus,
  DeviceType,
  DeviceUpdatePayload,
} from "@/types/monitor";
import {
  parseJsonObjectInput,
  stringifyJsonObject,
  toDateInputValue,
  toDateTimeLocalValue,
  toOptionalString,
} from "@/utils/monitorForms";

interface DeviceFormState {
  code: string;
  name: string;
  serial_number: string;
  model: string;
  location: string;
  description: string;
  device_type_id: string;
  datasource_id: string;
  status: DeviceStatus;
  enabled: boolean;
  install_date: string;
  last_online_at: string;
  metadata_config_text: string;
}

const fallbackStatusOptions: Array<DictionaryOption<DeviceStatus>> = [
  { label: "离线", value: "offline" },
  { label: "在线", value: "online" },
  { label: "预警", value: "warning" },
  { label: "告警", value: "alarm" },
  { label: "维护", value: "maintenance" },
];

const devices = ref<Device[]>([]);
const deviceTypes = ref<DeviceType[]>([]);
const datasources = ref<Datasource[]>([]);
const statusOptions = ref<Array<DictionaryOption<DeviceStatus>>>(fallbackStatusOptions);
const fieldErrors = ref<Record<string, string>>({});
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("monitor.device.list");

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
} = useCrudDialog<Device, DeviceFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      code: item.code,
      name: item.name,
      serial_number: item.serial_number ?? "",
      model: item.model ?? "",
      location: item.location ?? "",
      description: item.description ?? "",
      device_type_id: item.device_type_id,
      datasource_id: item.datasource_id ?? "",
      status: item.status,
      enabled: item.enabled,
      install_date: toDateInputValue(item.install_date),
      last_online_at: toDateTimeLocalValue(item.last_online_at),
      metadata_config_text: stringifyJsonObject(item.metadata_config),
    };
  },
});

const onlineCount = computed(() => devices.value.filter((item) => item.status === "online").length);
const maintenanceCount = computed(
  () => devices.value.filter((item) => item.status === "maintenance").length,
);
const typeNameMap = computed(() =>
  Object.fromEntries(deviceTypes.value.map((item) => [item.id, item.name])),
);
const datasourceNameMap = computed(() =>
  Object.fromEntries(datasources.value.map((item) => [item.id, item.name])),
);
const statusLabelMap = computed(() => createDictionaryLabelMap(statusOptions.value));
const canCreateDevice = computed(() => hasPermission("monitor:device:list:create"));
const canUpdateDevice = computed(() => hasPermission("monitor:device:list:update"));

const tableColumns = computed<SchemaTableColumn<Device>[]>(() => [
  {
    key: "name",
    label: "设备名称",
    kind: "meta",
    value: (row) => row.name,
    meta: (row) => row.model || "暂无型号",
    width: "22%",
  },
  { key: "code", label: "设备编码", value: (row) => row.code, strong: true },
  {
    key: "device_type",
    label: "设备类型",
    value: (row) => typeNameMap.value[row.device_type_id] || row.device_type_id,
  },
  {
    key: "datasource",
    label: "数据源",
    value: (row) => datasourceNameMap.value[row.datasource_id ?? ""] || "-",
  },
  {
    key: "status",
    label: "状态",
    kind: "status",
    value: (row) => statusLabelMap.value[row.status] ?? row.status,
    tone: (row) => row.status,
    align: "center",
    width: "110px",
  },
  { key: "location", label: "位置", value: (row) => row.location || "-" },
  {
    key: "last_online",
    label: "最近在线",
    value: (row) => (row.last_online_at ? formatDateTime(row.last_online_at) : "-"),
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
        visible: () => canUpdateDevice.value,
        onClick: (row) => openEditDialog(row),
      },
    ],
  },
]);

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: "基础信息",
    description: "定义设备身份、类型、数据源和运行状态。",
    fields: [
      {
        key: "code",
        label: "设备编码",
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: "设备名称",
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
        key: "datasource_id",
        label: "数据源",
        type: "select",
        disabled: submitting.value,
        options: [
          { label: "不绑定数据源", value: "" },
          ...datasources.value.map((item) => ({ label: item.name, value: item.id })),
        ],
      },
      {
        key: "status",
        label: "状态",
        type: "select",
        disabled: submitting.value,
        options: statusOptions.value.map((option) => ({ label: option.label, value: option.value })),
      },
      {
        key: "enabled",
        label: "启用",
        type: "checkbox",
        disabled: submitting.value,
        hint: "停用后设备仍保留在台账中，但默认不参与监测。",
      },
    ],
  },
  {
    key: "asset",
    title: "资产属性",
    description: "维护设备安装、型号和位置等信息。",
    fields: [
      {
        key: "install_date",
        label: "安装日期",
        type: "date",
        disabled: submitting.value,
      },
      {
        key: "last_online_at",
        label: "最近在线时间",
        type: "datetime-local",
        disabled: submitting.value,
      },
      {
        key: "serial_number",
        label: "序列号",
        disabled: submitting.value,
      },
      {
        key: "model",
        label: "型号",
        disabled: submitting.value,
      },
      {
        key: "location",
        label: "位置",
        disabled: submitting.value,
        fullWidth: true,
      },
    ],
  },
  {
    key: "description",
    title: "扩展信息",
    description: "维护设备说明和元数据配置。",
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
        key: "metadata_config_text",
        label: "元数据配置",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 7,
        variant: "code",
      },
    ],
  },
]);

function createEmptyForm(): DeviceFormState {
  return {
    code: "",
    name: "",
    serial_number: "",
    model: "",
    location: "",
    description: "",
    device_type_id: "",
    datasource_id: "",
    status: "offline",
    enabled: true,
    install_date: "",
    last_online_at: "",
    metadata_config_text: "{}",
  };
}

function formatDateTime(value: string): string {
  return new Intl.DateTimeFormat("zh-CN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(device: Device) {
  fieldErrors.value = {};
  startEdit(device);
}

function closeDeviceDialog() {
  fieldErrors.value = {};
  closeModal();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof DeviceFormState] !== next[key]);
  applyFormState(next as DeviceFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...fieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  fieldErrors.value = nextErrors;
}

function resetDeviceForm() {
  fieldErrors.value = {};
  resetForm();
}

function handlePageSizeChange(value: number) {
  pageSize.value = value;
  page.value = 1;
}

function validateForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!form.code.trim()) {
    nextErrors.code = "请输入设备编码。";
  }

  if (!form.name.trim()) {
    nextErrors.name = "请输入设备名称。";
  }

  if (!form.device_type_id) {
    nextErrors.device_type_id = "请选择设备类型。";
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadRegistryData() {
  await runLoad(async () => {
    const [workspace, dictionaryStatusOptions] = await Promise.all([
      fetchMonitorCatalogWorkspace(),
      loadDictionaryOptions<DeviceStatus>("device_status", fallbackStatusOptions),
    ]);

    devices.value = workspace.devices;
    deviceTypes.value = workspace.deviceTypes;
    datasources.value = workspace.datasources;
    statusOptions.value = dictionaryStatusOptions;
  }, "加载设备台账失败。");
}

async function submitDevice() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: async () => {
      const payload: DeviceCreatePayload = {
        code: form.code.trim(),
        name: form.name.trim(),
        serial_number: toOptionalString(form.serial_number),
        model: toOptionalString(form.model),
        location: toOptionalString(form.location),
        description: toOptionalString(form.description),
        device_type_id: form.device_type_id,
        datasource_id: toOptionalString(form.datasource_id),
        status: form.status,
        enabled: form.enabled,
        install_date: toOptionalString(form.install_date),
        last_online_at: toOptionalString(form.last_online_at),
        metadata_config: parseJsonObjectInput("元数据配置", form.metadata_config_text),
      };

      return createDevice(payload);
    },
    update: async (deviceId) => {
      const payload: DeviceUpdatePayload = {
        name: form.name.trim(),
        serial_number: toOptionalString(form.serial_number),
        model: toOptionalString(form.model),
        location: toOptionalString(form.location),
        description: toOptionalString(form.description),
        datasource_id: toOptionalString(form.datasource_id),
        status: form.status,
        enabled: form.enabled,
        install_date: toOptionalString(form.install_date),
        last_online_at: toOptionalString(form.last_online_at),
        metadata_config: parseJsonObjectInput("元数据配置", form.metadata_config_text),
      };

      return updateDevice(deviceId, payload);
    },
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadRegistryData();
    },
    getSuccessMessage: (device, mode) =>
      mode === "create" ? `设备“${device.name}”已创建。` : `设备“${device.name}”已更新。`,
    errorMessage: "保存设备失败。",
  });
}

onMounted(() => {
  void loadRegistryData();
});
</script>

