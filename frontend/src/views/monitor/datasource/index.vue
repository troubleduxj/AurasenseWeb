<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="数据源管理"
      description="统一维护监测平台的数据接入节点，包括协议类型、连接参数和轮询策略。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadDatasources">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateDatasource" class="primary-button" type="button" @click="openCreateDialog">
            新增数据源
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="数据源总数" :value="datasources.length" note="当前已登记的采集连接节点数量。" tone="accent" />
      <MonitorStatCard label="启用节点" :value="enabledCount" note="当前可参与实际采集轮询的数据源数量。" />
      <MonitorStatCard label="协议类型" :value="typeCount" note="当前工作区覆盖的数据源协议家族数量。" tone="warning" />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <section class="page-card">
      <MonitorSectionHeader
        title="数据源目录"
        description="通过统一卡片视图查看连接节点状态、轮询配置和接入协议，新增与编辑均使用弹窗完成。"
        :meta="`${datasources.length} 条记录`"
      />

      <SchemaCatalogGrid
        :error-message="errorMessage"
        :items="datasources"
        :item-key="(item) => item.id"
        :loading="loading"
        loading-text="正在加载数据源..."
        empty-text="暂无数据源。"
        :schema="catalogSchema"
      />
    </section>

    <SchemaCrudModal
      :open="modalOpen"
      :loading="submitting"
      :is-editing="isEditing"
      :model-value="form"
      :sections="formSections"
      :errors="fieldErrors"
      :error-message="submitError"
      eyebrow="数据源"
      create-title="新增数据源"
      edit-title="编辑数据源"
      create-description="创建新的采集连接节点，后续可绑定到设备台账中。"
      edit-description="数据源编码与协议类型创建后保持稳定，编辑阶段重点维护连接参数、轮询策略和可用状态。"
      create-submit-label="创建数据源"
      edit-submit-label="保存修改"
      create-loading-label="正在创建数据源..."
      edit-loading-label="正在保存数据源..."
      @update:model-value="updateFormModel"
      @submit="submitDatasource"
      @reset="resetDatasourceForm"
      @close="closeDatasourceDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { createDatasource, fetchDatasources, updateDatasource } from "@/api/monitor/catalog";
import SchemaCatalogGrid from "@/components/common/SchemaCatalogGrid.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import type { SchemaCatalogCardSchema } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type {
  Datasource,
  DatasourceCreatePayload,
  DatasourceType,
  DatasourceUpdatePayload,
} from "@/types/monitor";
import { parseJsonObjectInput, stringifyJsonObject, toOptionalString } from "@/utils/monitorForms";

interface DatasourceFormState {
  code: string;
  name: string;
  type: DatasourceType;
  description: string;
  enabled: boolean;
  connection_config_text: string;
  polling_config_text: string;
}

const fallbackDatasourceTypeOptions: Array<DictionaryOption<DatasourceType>> = [
  { label: "TDengine", value: "tdengine" },
  { label: "MQTT", value: "mqtt" },
  { label: "OPC UA", value: "opc_ua" },
  { label: "Modbus TCP", value: "modbus_tcp" },
  { label: "HTTP Pull", value: "http_pull" },
];

const datasources = ref<Datasource[]>([]);
const datasourceTypeOptions = ref<Array<DictionaryOption<DatasourceType>>>(fallbackDatasourceTypeOptions);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("monitor.datasource");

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
} = useCrudDialog<Datasource, DatasourceFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      code: item.code,
      name: item.name,
      type: item.type,
      description: item.description ?? "",
      enabled: item.enabled,
      connection_config_text: stringifyJsonObject(item.connection_config),
      polling_config_text: stringifyJsonObject(item.polling_config),
    };
  },
});

const enabledCount = computed(() => datasources.value.filter((item) => item.enabled).length);
const typeCount = computed(() => new Set(datasources.value.map((item) => item.type)).size);
const datasourceTypeLabelMap = computed(() => createDictionaryLabelMap(datasourceTypeOptions.value));
const canCreateDatasource = computed(() => hasPermission("monitor:datasource:create"));
const canUpdateDatasource = computed(() => hasPermission("monitor:datasource:update"));

const catalogSchema = computed<SchemaCatalogCardSchema<Datasource>>(() => ({
  title: (item) => item.name,
  tag: (item) => datasourceTypeLabelMap.value[item.type] ?? item.type,
  badge: {
    label: (item) => (item.enabled ? "启用" : "停用"),
    tone: (item) => (item.enabled ? "online" : "offline"),
  },
  description: (item) => item.description || "暂无说明",
  metaFields: [
    {
      key: "code",
      label: "编码",
      value: (item) => item.code,
    },
    {
      key: "polling",
      label: "轮询周期",
      value: (item) => pollingLabel(item.polling_config),
    },
    {
      key: "host",
      label: "连接主机",
      value: (item) => connectionHostLabel(item.connection_config),
    },
  ],
  secondaryMetaFields: [
    {
      key: "port",
      label: "端口",
      value: (item) => connectionPortLabel(item.connection_config),
    },
    {
      key: "path",
      label: "路径 / 主题",
      value: (item) => connectionPathLabel(item.connection_config),
    },
  ],
  actions: [
    {
      key: "edit",
      label: "编辑",
      visible: () => canUpdateDatasource.value,
      onClick: (item) => openEditDialog(item),
    },
  ],
}));

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: "基础信息",
    description: "定义数据源编码、名称和协议类型。",
    fields: [
      {
        key: "code",
        label: "编码",
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: "名称",
        disabled: submitting.value,
        required: true,
      },
      {
        key: "type",
        label: "协议类型",
        type: "select",
        disabled: isEditing.value || submitting.value,
        required: true,
        options: datasourceTypeOptions.value,
      },
      {
        key: "enabled",
        label: "启用",
        type: "checkbox",
        disabled: submitting.value,
        hint: "停用后的数据源仍保留在目录中，但不再参与活动采集。",
      },
      {
        key: "description",
        label: "说明",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "connection",
    title: "连接配置",
    description: "维护连接参数与轮询策略，均使用 JSON 文本保存。",
    fields: [
      {
        key: "connection_config_text",
        label: "连接配置",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 7,
        variant: "code",
      },
      {
        key: "polling_config_text",
        label: "轮询配置",
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 7,
        variant: "code",
      },
    ],
  },
]);

function createEmptyForm(): DatasourceFormState {
  return {
    code: "",
    name: "",
    type: "tdengine",
    description: "",
    enabled: true,
    connection_config_text: '{\n  "host": "127.0.0.1",\n  "port": 6030\n}',
    polling_config_text: '{\n  "interval_seconds": 5\n}',
  };
}

function pollingLabel(config: Record<string, unknown>): string {
  const interval = config.interval_seconds;
  return typeof interval === "number" ? `${interval} 秒` : "-";
}

function connectionHostLabel(config: Record<string, unknown>): string {
  const host = config.host ?? config.url ?? config.server;
  return host ? String(host) : "-";
}

function connectionPortLabel(config: Record<string, unknown>): string {
  const port = config.port;
  return typeof port === "number" || typeof port === "string" ? String(port) : "-";
}

function connectionPathLabel(config: Record<string, unknown>): string {
  const path = config.path ?? config.topic ?? config.database;
  return path ? String(path) : "-";
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: Datasource) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeDatasourceDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetDatasourceForm() {
  fieldErrors.value = {};
  resetForm();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof DatasourceFormState] !== next[key]);
  applyFormState(next as DatasourceFormState);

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
    nextErrors.code = "请输入数据源编码。";
  }

  if (!form.name.trim()) {
    nextErrors.name = "请输入数据源名称。";
  }

  if (!form.type) {
    nextErrors.type = "请选择协议类型。";
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadDatasources() {
  await runLoad(async () => {
    const [datasourceRows, dictionaryTypeOptions] = await Promise.all([
      fetchDatasources(),
      loadDictionaryOptions<DatasourceType>("datasource_protocol", fallbackDatasourceTypeOptions),
    ]);
    datasources.value = datasourceRows;
    datasourceTypeOptions.value = dictionaryTypeOptions;
  }, "加载数据源失败。");
}

async function submitDatasource() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: async () => {
      const payload: DatasourceCreatePayload = {
        code: form.code.trim(),
        name: form.name.trim(),
        type: form.type,
        description: toOptionalString(form.description),
        enabled: form.enabled,
        connection_config: parseJsonObjectInput("连接配置", form.connection_config_text),
        polling_config: parseJsonObjectInput("轮询配置", form.polling_config_text),
      };

      return createDatasource(payload);
    },
    update: async (datasourceId) => {
      const payload: DatasourceUpdatePayload = {
        name: form.name.trim(),
        description: toOptionalString(form.description),
        enabled: form.enabled,
        connection_config: parseJsonObjectInput("连接配置", form.connection_config_text),
        polling_config: parseJsonObjectInput("轮询配置", form.polling_config_text),
      };

      return updateDatasource(datasourceId, payload);
    },
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadDatasources();
    },
    getSuccessMessage: (datasource, mode) =>
      mode === "create" ? `数据源“${datasource.name}”已创建。` : `数据源“${datasource.name}”已更新。`,
    errorMessage: "保存数据源失败。",
  });
}

onMounted(() => {
  void loadDatasources();
});
</script>

