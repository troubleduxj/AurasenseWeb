<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="设备类型"
      description="设备类型用于定义可复用的建模边界，统一支撑设备台账、监测字段和后续治理配置。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadDeviceTypes">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateDeviceType" class="primary-button" type="button" @click="openCreateDialog">
            新增类型
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        label="类型模板"
        :value="deviceTypes.length"
        note="当前可用于设备建模的模板数量。"
        tone="accent"
      />
      <MonitorStatCard
        label="启用类型"
        :value="enabledCount"
        note="当前可直接用于新增设备接入的类型数量。"
      />
      <MonitorStatCard
        label="业务分类"
        :value="categoryCount"
        note="当前设备类型覆盖的业务分类数量。"
        tone="warning"
      />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <section class="page-card">
      <MonitorSectionHeader
        title="类型模板目录"
        description="通过统一卡片视图查看设备类型说明、分类属性和状态，并通过统一弹窗维护。"
        :meta="`${deviceTypes.length} 条记录`"
      />

      <SchemaListToolbar
        title="列表工具栏"
        description="在当前类型目录上执行刷新和新增等管理动作。"
      >
        <template #leading>
          <span>已启用 {{ enabledCount }} 个类型，覆盖 {{ categoryCount }} 个业务分类。</span>
        </template>

        <template #actions>
          <button class="ghost-button" type="button" :disabled="loading" @click="loadDeviceTypes">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canCreateDeviceType" class="primary-button" type="button" @click="openCreateDialog">
            新增类型
          </button>
        </template>
      </SchemaListToolbar>

      <SchemaCatalogGrid
        :error-message="errorMessage"
        :items="deviceTypes"
        :item-key="(item) => item.id"
        :loading="loading"
        loading-text="正在加载设备类型..."
        empty-text="当前暂无设备类型。"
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
      eyebrow="设备类型"
      create-title="新增设备类型"
      edit-title="编辑设备类型"
      create-description="新增一个设备类型模板，作为设备建模和字段定义的基础。"
      edit-description="维护类型的显示信息、治理属性和元数据配置，保持类型目录稳定可复用。"
      create-submit-label="创建设备类型"
      edit-submit-label="保存修改"
      create-loading-label="正在创建设备类型..."
      edit-loading-label="正在保存设备类型..."
      @update:model-value="updateFormModel"
      @submit="submitDeviceType"
      @reset="resetDeviceTypeForm"
      @close="closeDeviceTypeDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { createDeviceType, fetchDeviceTypes, updateDeviceType } from "@/api/monitor/catalog";
import SchemaCatalogGrid from "@/components/common/SchemaCatalogGrid.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaListToolbar from "@/components/common/SchemaListToolbar.vue";
import type { SchemaCatalogCardSchema } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import type { DeviceType, DeviceTypeCreatePayload, DeviceTypeUpdatePayload } from "@/types/monitor";
import {
  parseJsonObjectInput,
  stringifyJsonObject,
  toNumberInput,
  toOptionalString,
} from "@/utils/monitorForms";

interface DeviceTypeFormState {
  code: string;
  name: string;
  category: string;
  description: string;
  enabled: boolean;
  sort: string;
  metadata_config_text: string;
}

const deviceTypes = ref<DeviceType[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("monitor.device.type");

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
} = useCrudDialog<DeviceType, DeviceTypeFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      code: item.code,
      name: item.name,
      category: item.category,
      description: item.description ?? "",
      enabled: item.enabled,
      sort: String(item.sort),
      metadata_config_text: stringifyJsonObject(item.metadata_config),
    };
  },
});

const enabledCount = computed(() => deviceTypes.value.filter((item) => item.enabled).length);
const categoryCount = computed(() => new Set(deviceTypes.value.map((item) => item.category)).size);
const canCreateDeviceType = computed(() => hasPermission("monitor:device:type:create"));
const canUpdateDeviceType = computed(() => hasPermission("monitor:device:type:update"));

const catalogSchema = computed<SchemaCatalogCardSchema<DeviceType>>(() => ({
  title: (item) => item.name,
  tag: (item) => item.category,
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
      key: "sort",
      label: "排序",
      value: (item) => item.sort,
    },
    {
      key: "metadata",
      label: "元数据键数",
      value: (item) => Object.keys(item.metadata_config ?? {}).length,
    },
  ],
  secondaryMetaFields: [
    {
      key: "description",
      label: "建模说明",
      value: (item) => item.description || "暂无说明",
    },
  ],
  actions: [
    {
      key: "edit",
      label: "编辑",
      visible: () => canUpdateDeviceType.value,
      onClick: (item) => openEditDialog(item),
    },
  ],
}));

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: "基础信息",
    description: "定义类型编码、名称、分类和展示顺序。",
    fields: [
      {
        key: "code",
        label: "类型编码",
        disabled: isEditing.value || submitting.value,
        required: true,
        hint: "建议使用稳定英文标识，例如 host_machine。",
      },
      {
        key: "name",
        label: "类型名称",
        disabled: submitting.value,
        required: true,
      },
      {
        key: "category",
        label: "业务分类",
        disabled: submitting.value,
        required: true,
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
    ],
  },
  {
    key: "description",
    title: "描述与元数据",
    description: "维护类型说明和扩展配置，方便后续字段建模复用。",
    fields: [
      {
        key: "description",
        label: "类型说明",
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
  {
    key: "governance",
    title: "治理设置",
    description: "控制该类型是否仍可用于新增设备和建模流程。",
    fields: [
      {
        key: "enabled",
        label: "启用",
        type: "checkbox",
        disabled: submitting.value,
        hint: "停用后类型仍保留在目录中，但不再作为默认接入选项。",
      },
    ],
  },
]);

function createEmptyForm(): DeviceTypeFormState {
  return {
    code: "",
    name: "",
    category: "",
    description: "",
    enabled: true,
    sort: "0",
    metadata_config_text: "{}",
  };
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: DeviceType) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeDeviceTypeDialog() {
  fieldErrors.value = {};
  closeModal();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter(
    (key) => form[key as keyof DeviceTypeFormState] !== next[key],
  );
  applyFormState(next as DeviceTypeFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...fieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  fieldErrors.value = nextErrors;
}

function resetDeviceTypeForm() {
  fieldErrors.value = {};
  resetForm();
}

function validateForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!form.code.trim()) {
    nextErrors.code = "请输入类型编码。";
  }

  if (!form.name.trim()) {
    nextErrors.name = "请输入类型名称。";
  }

  if (!form.category.trim()) {
    nextErrors.category = "请输入业务分类。";
  }

  if (!form.sort.trim()) {
    nextErrors.sort = "请输入排序值。";
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadDeviceTypes() {
  await runLoad(async () => {
    deviceTypes.value = await fetchDeviceTypes();
  }, "加载设备类型失败。");
}

async function submitDeviceType() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: async () => {
      const payload: DeviceTypeCreatePayload = {
        code: form.code.trim(),
        name: form.name.trim(),
        category: form.category.trim(),
        description: toOptionalString(form.description),
        enabled: form.enabled,
        sort: toNumberInput(form.sort),
        metadata_config: parseJsonObjectInput("元数据配置", form.metadata_config_text),
      };

      return createDeviceType(payload);
    },
    update: async (deviceTypeId) => {
      const payload: DeviceTypeUpdatePayload = {
        name: form.name.trim(),
        category: form.category.trim(),
        description: toOptionalString(form.description),
        enabled: form.enabled,
        sort: toNumberInput(form.sort),
        metadata_config: parseJsonObjectInput("元数据配置", form.metadata_config_text),
      };

      return updateDeviceType(deviceTypeId, payload);
    },
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadDeviceTypes();
    },
    getSuccessMessage: (deviceType, mode) =>
      mode === "create"
        ? `设备类型“${deviceType.name}”已创建。`
        : `设备类型“${deviceType.name}”已更新。`,
    errorMessage: "保存设备类型失败。",
  });
}

onMounted(() => {
  void loadDeviceTypes();
});
</script>

