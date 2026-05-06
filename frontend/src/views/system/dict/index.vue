<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.dict.title')"
      :description="t('system.dict.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loadingTypes || loadingData" @click="loadWorkspace">
            {{ loadingTypes || loadingData ? t('common.loading') : t('common.refresh') }}
          </button>
          <button v-if="canCreateDictType" class="primary-button" type="button" @click="openCreateTypeDialog">{{ t('system.dict.createType') }}</button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard
        v-for="item in summaryItems"
        :key="item.key"
        :label="item.label"
        :value="item.value"
        :note="item.note"
        :tone="item.tone"
      />
    </div>

    <div v-if="resourceRegistryError" class="state-banner state-banner-warning">
      {{ resourceRegistryError }}
    </div>
    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <SchemaFilterBar
      class="page-card"
      :fields="typeFilterFields"
      :loading="loadingTypes"
      :model-value="typeFilters"
      @update:model-value="applyTypeFilterState"
      @submit="loadTypes"
      @reset="resetTypeFilters"
    />

    <MasterDetailResourceSection
      :master-title="t('system.dict.list.typeTitle')"
      :master-description="t('system.dict.list.typeDescription')"
      :master-meta="t('system.dept.list.recordCount', { count: dictTypes.length })"
      :master-columns="typeTableColumns"
      :master-error-message="typeErrorMessage"
      :master-loading="loadingTypes"
      :master-loading-text="t('system.dict.loadingTypes')"
      :master-empty-text="t('system.dict.emptyTypes')"
      :master-row-key="(item) => item.id"
      :master-row-class-name="resolveTypeRowClass"
      :master-rows="dictTypes"
      :on-master-row-click="(item) => selectType(item.id)"
      master-paginated
      :master-page="typePage"
      :master-page-size="typePageSize"
      :master-page-size-options="[10, 20, 50]"
      :detail-open="dataDetailOpen"
      :detail-eyebrow="t('system.dict.eyebrowData')"
      :detail-title="dataDetailTitle"
      :detail-description="dataDetailDescription"
      detail-width="wide"
      :detail-rows="selectedType ? dictData : []"
      :detail-columns="dataTableColumns"
      :detail-error-message="dataErrorMessage"
      :detail-loading="loadingData"
      :detail-loading-text="t('system.dict.loadingData')"
      :detail-empty-text="t('system.dict.emptyData')"
      :detail-row-key="(item) => item.id"
      detail-paginated
      :detail-page="dataPage"
      :detail-page-size="dataPageSize"
      :detail-page-size-options="[10, 20, 50]"
      @update:master-page="typePage = $event"
      @update:master-page-size="handleTypePageSizeChange"
      @update:detail-page="dataPage = $event"
      @update:detail-page-size="handleDataPageSizeChange"
      @close-detail="closeDataDetailModal"
    >
      <template #detail>
        <div class="dict-detail-modal">
          <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

          <div class="dict-section-toolbar">
            <div class="dict-section-toolbar-copy">
              <strong>{{ selectedType?.name ?? t('system.dict.placeholder.noTypeSelected') }}</strong>
              <span>{{ selectedTypeMeta }}</span>
            </div>

            <button
              v-if="canCreateDictData"
              class="primary-button"
              type="button"
              :disabled="!selectedType"
              @click="openCreateDataDialog"
            >
              {{ t('system.dict.createData') }}
            </button>
          </div>

          <SchemaFilterBar
            :fields="dataFilterFields"
            :loading="loadingData"
            :model-value="dataFilters"
            @update:model-value="applyDataFilterState"
            @submit="loadData"
            @reset="resetDataFilters"
          />

          <div v-if="!selectedType" class="state-banner">{{ t('system.dict.placeholder.selectTypeFirst') }}</div>
        </div>
      </template>

      <template #detail-cell-color="{ row }">
        <span class="dict-color-chip" :style="{ '--chip-color': row.color || '#607286' }">
          {{ row.color || t('system.dict.placeholder.noColor') }}
        </span>
      </template>

      <template #detailFooter>
        <div class="dict-detail-footer">
          <button class="ghost-button" type="button" @click="closeDataDetailModal">{{ t('common.close') }}</button>
        </div>
      </template>
    </MasterDetailResourceSection>

    <SchemaCrudModal
      :open="typeModalOpen"
      :loading="typeSubmitting"
      :is-editing="Boolean(typeEditingId)"
      :model-value="typeForm"
      :sections="typeFormSections"
      :errors="typeFieldErrors"
      :error-message="typeSubmitError"
      :eyebrow="t('system.dict.eyebrowType')"
      :create-title="t('system.dict.createTypeTitle')"
      :edit-title="t('system.dict.editTypeTitle')"
      :create-description="t('system.dict.createTypeDescription')"
      :edit-description="t('system.dict.editTypeDescription')"
      :create-submit-label="t('system.dict.createTypeSubmit')"
      :edit-submit-label="t('system.dict.editTypeSubmit')"
      :create-loading-label="t('system.dict.createTypeLoading')"
      :edit-loading-label="t('system.dict.editTypeLoading')"
      @update:model-value="updateTypeFormModel"
      @submit="submitType"
      @reset="resetTypeForm"
      @close="closeTypeModal"
    />

    <SchemaCrudModal
      :open="dataModalOpen"
      :loading="dataSubmitting"
      :is-editing="Boolean(dataEditingId)"
      :model-value="dataForm"
      :sections="dataFormSections"
      :errors="dataFieldErrors"
      :error-message="dataSubmitError"
      :eyebrow="t('system.dict.eyebrowData')"
      :create-title="t('system.dict.createDataTitle')"
      :edit-title="t('system.dict.editDataTitle')"
      :create-description="selectedType ? t('system.dict.createDataDescription') : t('system.dict.placeholder.selectTypeFirst')"
      :edit-description="selectedType ? t('system.dict.editDataDescription') : t('system.dict.placeholder.selectTypeFirst')"
      :create-submit-label="t('system.dict.createDataSubmit')"
      :edit-submit-label="t('system.dict.editDataSubmit')"
      :create-loading-label="t('system.dict.createDataLoading')"
      :edit-loading-label="t('system.dict.editDataLoading')"
      @update:model-value="updateDataFormModel"
      @submit="submitData"
      @reset="resetDataForm"
      @close="closeDataModal"
    >
      <template #field-dict_type_context>
        <div class="dict-context-panel">
          <span class="form-label">{{ t('system.dict.formSection.dataContextTitle') }}</span>
          <strong>{{ selectedType?.name ?? t('system.dict.placeholder.noTypeSelected') }}</strong>
          <p>
            {{
              selectedType
                ? `${selectedType.code} / ${selectedType.category}`
                : t('system.dict.placeholder.selectTypeHint')
            }}
          </p>
        </div>
      </template>
    </SchemaCrudModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemDictData,
  createSystemDictType,
  deleteSystemDictData,
  deleteSystemDictType,
  fetchSystemDictData,
  fetchSystemDictTypes,
  updateSystemDictData,
  updateSystemDictType,
  type SystemDictData,
  type SystemDictType,
} from "@/api/system/dictionaries";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import {
  buildResourceFilterFields,
  buildResourceSummaryItems,
} from "@/features/admin/resourceAdapters";
import MasterDetailResourceSection from "@/features/admin/MasterDetailResourceSection.vue";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";
import { useMasterDetailResourceState } from "@/features/admin/useMasterDetailResourceState";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import { toNumberInput, toOptionalString } from "@/utils/monitorForms";

const { t } = useI18n();

interface TypeFilterState {
  keyword: string;
  enabled: string;
}

interface DataFilterState {
  keyword: string;
  enabled: string;
}

interface TypeFormState {
  code: string;
  name: string;
  category: string;
  description: string;
  sort: string;
  enabled: boolean;
  is_system: boolean;
}

interface DataFormState {
  dict_type_context?: string;
  label: string;
  value: string;
  color: string;
  description: string;
  sort: string;
  enabled: boolean;
  is_default: boolean;
}

const loadingTypes = ref(true);
const loadingData = ref(false);
const typeErrorMessage = ref("");
const dataErrorMessage = ref("");
const submitSuccess = ref("");
const dictTypes = ref<SystemDictType[]>([]);
const dictData = ref<SystemDictData[]>([]);
const showSummaryCards = useSummaryCardVisibility("system.dict");
const dictTypeResource = ref<AdminResourceMeta | null>(null);
const dictDataResource = ref<AdminResourceMeta | null>(null);
const {
  errorMessage: resourceRegistryError,
  loadResources: loadAdminResources,
} = useAdminResourceMetadata();
const {
  selectedMasterId: selectedTypeId,
  selectedMaster: selectedType,
  detailOpen: dataDetailOpen,
  selectMaster: selectDictType,
  ensureSelectedMaster: ensureSelectedDictType,
  openDetail: openDictDataDetail,
  closeDetail: closeDictDataDetail,
} = useMasterDetailResourceState({
  masters: dictTypes,
});
const typePage = ref(1);
const typePageSize = ref(10);
const dataPage = ref(1);
const dataPageSize = ref(10);

const typeModalOpen = ref(false);
const dataModalOpen = ref(false);
const typeSubmitting = ref(false);
const dataSubmitting = ref(false);
const typeEditingId = ref<string | null>(null);
const dataEditingId = ref<string | null>(null);
const typeSubmitError = ref("");
const dataSubmitError = ref("");
const typeFieldErrors = ref<Record<string, string>>({});
const dataFieldErrors = ref<Record<string, string>>({});

const typeFilters = reactive<TypeFilterState>({
  keyword: "",
  enabled: "",
});

const dataFilters = reactive<DataFilterState>({
  keyword: "",
  enabled: "",
});

const typeForm = reactive<TypeFormState>(createEmptyTypeForm());
const dataForm = reactive<DataFormState>(createEmptyDataForm());

const selectedTypeMeta = computed(() =>
  selectedType.value
    ? `${selectedType.value.code} / ${selectedType.value.category} / ${t("system.dict.list.itemCountMeta", { count: dictData.value.length })}`
    : t("system.dict.placeholder.selectTypeHint"),
);
const dataDetailTitle = computed(() =>
  selectedType.value
    ? t("system.dict.list.dataDetailTitle", { name: selectedType.value.name })
    : t("system.dict.list.dataTitle"),
);
const dataDetailDescription = computed(() =>
  selectedType.value
    ? t("system.dict.list.dataDetailDescription", { code: selectedType.value.code, category: selectedType.value.category })
    : t("system.dict.placeholder.selectTypeFirst"),
);
const canCreateDictType = computed(() => hasPermission("system:dictionary:type:create"));
const canUpdateDictType = computed(() => hasPermission("system:dictionary:type:update"));
const canDeleteDictType = computed(() => hasPermission("system:dictionary:type:delete"));
const canCreateDictData = computed(() => hasPermission("system:dictionary:data:create"));
const canUpdateDictData = computed(() => hasPermission("system:dictionary:data:update"));
const canDeleteDictData = computed(() => hasPermission("system:dictionary:data:delete"));
const summaryItems = computed(() => [
  ...buildResourceSummaryItems(dictTypes.value, dictTypes.value.length, [
    {
      kind: "total",
      label: t("system.dict.stats.typeCount"),
      note: t("system.dict.stats.typeCountNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: t("system.dict.stats.enabledTypeCount"),
      note: t("system.dict.stats.enabledTypeCountNote"),
    },
  ]),
  ...buildResourceSummaryItems(dictData.value, dictData.value.length, [
    {
      kind: "total",
      label: t("system.dict.stats.dataCount"),
      note: t("system.dict.stats.dataCountNote"),
      tone: "warning",
    },
  ]),
]);

const typeFilterFields = computed<SchemaFilterField[]>(() =>
  dictTypeResource.value
    ? buildDictionaryFilterFieldsFromResource(dictTypeResource.value, "type")
    : buildFallbackDictionaryFilterFields("type"),
);

const dataFilterFields = computed<SchemaFilterField[]>(() =>
  dictDataResource.value
    ? buildDictionaryFilterFieldsFromResource(dictDataResource.value, "data")
    : buildFallbackDictionaryFilterFields("data"),
);

const typeTableColumns = computed<SchemaTableColumn<SystemDictType>[]>(() => [
  {
    key: "name",
    label: t("system.dict.field.typeName"),
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => item.code,
    width: "22%",
  },
  {
    key: "category",
    label: t("system.dict.field.category"),
    value: (item) => item.category,
  },
  {
    key: "itemCount",
    label: t("system.dict.field.itemCount"),
    value: (item) => item.item_count,
    align: "center",
    width: "96px",
  },
  {
    key: "enabled",
    label: t("system.dict.field.status"),
    kind: "status",
    value: (item) => (item.enabled ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "104px",
  },
  {
    key: "scope",
    label: t("system.dict.field.scope"),
    kind: "tag",
    value: (item) => (item.is_system ? t("system.dict.scope.system") : t("system.dict.scope.custom")),
    align: "center",
    width: "108px",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "260px",
    actions: [
      {
        key: "entries",
        label: t("system.dict.action.viewData"),
        visible: () => true,
        onClick: (item) => void openDataDetailModal(item),
      },
      {
        key: "edit",
        label: t("common.edit"),
        visible: () => canUpdateDictType.value,
        onClick: (item) => openEditTypeDialog(item),
      },
      {
        key: "delete",
        label: t("common.delete"),
        visible: (item) => canDeleteDictType.value && !item.is_system,
        onClick: (item) => void handleDeleteType(item),
      },
    ],
  },
]);

const dataTableColumns = computed<SchemaTableColumn<SystemDictData>[]>(() => [
  {
    key: "label",
    label: t("system.dict.field.label"),
    kind: "meta",
    value: (item) => item.label,
    meta: (item) => item.description || t("common.noDescription"),
    width: "22%",
  },
  {
    key: "value",
    label: t("system.dict.field.value"),
    value: (item) => item.value,
    strong: true,
  },
  {
    key: "color",
    label: t("system.dict.field.color"),
    value: (item) => item.color || t("system.dict.placeholder.noColor"),
    width: "132px",
  },
  {
    key: "sort",
    label: t("system.dict.field.sort"),
    value: (item) => item.sort,
    align: "right",
    width: "88px",
  },
  {
    key: "enabled",
    label: t("system.dict.field.status"),
    kind: "status",
    value: (item) => (item.enabled ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "104px",
  },
  {
    key: "default",
    label: t("system.dict.field.isDefault"),
    kind: "tag",
    value: (item) => (item.is_default ? t("system.dict.defaultValue.default") : t("system.dict.defaultValue.optional")),
    align: "center",
    width: "108px",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "180px",
    actions: [
      {
        key: "edit",
        label: t("common.edit"),
        visible: () => canUpdateDictData.value,
        onClick: (item) => openEditDataDialog(item),
      },
      {
        key: "delete",
        label: t("common.delete"),
        visible: () => canDeleteDictData.value,
        onClick: (item) => void handleDeleteData(item),
      },
    ],
  },
]);

const typeFormSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.dict.formSection.typeBasicTitle"),
    description: t("system.dict.formSection.typeBasicDescription"),
    fields: [
      {
        key: "code",
        label: t("system.dict.field.code"),
        disabled: Boolean(typeEditingId.value) || typeSubmitting.value,
        required: true,
      },
      {
        key: "name",
        label: t("system.dict.field.name"),
        disabled: typeSubmitting.value,
        required: true,
      },
      {
        key: "category",
        label: t("system.dict.field.category"),
        disabled: typeSubmitting.value,
        required: true,
      },
      {
        key: "sort",
        label: t("system.dict.field.sort"),
        type: "number",
        disabled: typeSubmitting.value,
        min: 0,
        step: 1,
        required: true,
      },
      {
        key: "description",
        label: t("system.dict.field.description"),
        type: "textarea",
        disabled: typeSubmitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.dict.formSection.typeGovernanceTitle"),
    description: t("system.dict.formSection.typeGovernanceDescription"),
    fields: [
      {
        key: "enabled",
        label: t("common.enabled"),
        type: "checkbox",
        disabled: typeSubmitting.value,
        hint: t("system.dict.hint.typeEnabled"),
      },
      {
        key: "is_system",
        label: t("system.dict.scope.system"),
        type: "checkbox",
        disabled: typeSubmitting.value,
        hint: t("system.dict.hint.isSystem"),
      },
    ],
  },
]);

const dataFormSections = computed<SchemaFormSection[]>(() => [
  {
    key: "context",
    title: t("system.dict.formSection.dataContextTitle"),
    description: t("system.dict.formSection.dataContextDescription"),
    fields: [
      {
        key: "dict_type_context",
        label: t("system.dict.formSection.dataContextTitle"),
        type: "custom",
        fullWidth: true,
      },
    ],
  },
  {
    key: "basic",
    title: t("system.dict.formSection.dataBasicTitle"),
    description: t("system.dict.formSection.dataBasicDescription"),
    fields: [
      {
        key: "label",
        label: t("system.dict.field.label"),
        disabled: dataSubmitting.value,
        required: true,
      },
      {
        key: "value",
        label: t("system.dict.field.value"),
        disabled: dataSubmitting.value,
        required: true,
      },
      {
        key: "color",
        label: t("system.dict.field.color"),
        disabled: dataSubmitting.value,
        placeholder: "#2f6cae",
      },
      {
        key: "sort",
        label: t("system.dict.field.sort"),
        type: "number",
        disabled: dataSubmitting.value,
        min: 0,
        step: 1,
        required: true,
      },
      {
        key: "description",
        label: t("system.dict.field.description"),
        type: "textarea",
        disabled: dataSubmitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.dict.formSection.dataGovernanceTitle"),
    description: t("system.dict.formSection.dataGovernanceDescription"),
    fields: [
      {
        key: "enabled",
        label: t("common.enabled"),
        type: "checkbox",
        disabled: dataSubmitting.value,
        hint: t("system.dict.hint.dataEnabled"),
      },
      {
        key: "is_default",
        label: t("system.dict.field.isDefault"),
        type: "checkbox",
        disabled: dataSubmitting.value,
        hint: t("system.dict.hint.isDefault"),
      },
    ],
  },
]);

function createEmptyTypeForm(): TypeFormState {
  return {
    code: "",
    name: "",
    category: "general",
    description: "",
    sort: "0",
    enabled: true,
    is_system: false,
  };
}

function createEmptyDataForm(): DataFormState {
  return {
    dict_type_context: "",
    label: "",
    value: "",
    color: "",
    description: "",
    sort: "0",
    enabled: true,
    is_default: false,
  };
}

function buildFallbackDictionaryFilterFields(scope: "type" | "data"): SchemaFilterField[] {
  return [
    {
      key: "keyword",
      label: t("system.dict.field.keyword"),
      placeholder:
        scope === "type"
          ? t("system.dict.placeholder.typeKeyword")
          : t("system.dict.placeholder.dataKeyword"),
    },
    {
      key: "enabled",
      label: t("system.dict.field.status"),
      type: "select",
      options: [
        { label: t("system.dict.status.all"), value: "" },
        { label: t("common.enabled"), value: "true" },
        { label: t("common.disabled"), value: "false" },
      ],
    },
  ];
}

function buildDictionaryFilterFieldsFromResource(
  resource: AdminResourceMeta,
  scope: "type" | "data",
): SchemaFilterField[] {
  return buildResourceFilterFields(resource)
    .filter((field) => field.key !== "dict_type_id")
    .map((field) => {
      if (field.key === "q") {
        return {
          ...field,
          key: "keyword",
          label: t("system.dict.field.keyword"),
          placeholder:
            scope === "type"
              ? t("system.dict.placeholder.typeKeyword")
              : t("system.dict.placeholder.dataKeyword"),
        };
      }

      if (field.key === "enabled") {
        return {
          ...field,
          label: t("system.dict.field.status"),
          options: [
            { label: t("system.dict.status.all"), value: "" },
            { label: t("common.enabled"), value: "true" },
            { label: t("common.disabled"), value: "false" },
          ],
        };
      }

      return field;
    });
}

function applyTypeForm(next: TypeFormState) {
  Object.assign(typeForm, next);
}

function applyDataForm(next: DataFormState) {
  Object.assign(dataForm, next);
}

function applyTypeFilterState(next: Record<string, string>) {
  typeFilters.keyword = next.keyword ?? "";
  typeFilters.enabled = next.enabled ?? "";
  typePage.value = 1;
}

function applyDataFilterState(next: Record<string, string>) {
  dataFilters.keyword = next.keyword ?? "";
  dataFilters.enabled = next.enabled ?? "";
  dataPage.value = 1;
}

function updateTypeFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => typeForm[key as keyof TypeFormState] !== next[key]);
  applyTypeForm(next as TypeFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...typeFieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  typeFieldErrors.value = nextErrors;
}

function updateDataFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => dataForm[key as keyof DataFormState] !== next[key]);
  applyDataForm(next as DataFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...dataFieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  dataFieldErrors.value = nextErrors;
}

function resetTypeForm() {
  applyTypeForm(createEmptyTypeForm());
  typeFieldErrors.value = {};
  typeSubmitError.value = "";
}

function resetDataForm() {
  applyDataForm(createEmptyDataForm());
  syncDataFormContext();
  dataFieldErrors.value = {};
  dataSubmitError.value = "";
}

function closeTypeModal() {
  typeModalOpen.value = false;
  typeEditingId.value = null;
  resetTypeForm();
}

function closeDataModal() {
  dataModalOpen.value = false;
  dataEditingId.value = null;
  resetDataForm();
}

function syncDataFormContext() {
  dataForm.dict_type_context = selectedType.value ? selectedType.value.name : "";
}

function openCreateTypeDialog() {
  typeModalOpen.value = true;
  typeEditingId.value = null;
  typeSubmitError.value = "";
  submitSuccess.value = "";
  resetTypeForm();
}

function openEditTypeDialog(item: SystemDictType) {
  typeModalOpen.value = true;
  typeEditingId.value = item.id;
  typeSubmitError.value = "";
  submitSuccess.value = "";
  typeFieldErrors.value = {};
  applyTypeForm({
    code: item.code,
    name: item.name,
    category: item.category,
    description: item.description ?? "",
    sort: String(item.sort),
    enabled: item.enabled,
    is_system: item.is_system,
  });
}

function openCreateDataDialog() {
  if (!selectedType.value) {
    return;
  }

  dataModalOpen.value = true;
  dataEditingId.value = null;
  dataSubmitError.value = "";
  submitSuccess.value = "";
  resetDataForm();
}

function openEditDataDialog(item: SystemDictData) {
  dataModalOpen.value = true;
  dataEditingId.value = item.id;
  dataSubmitError.value = "";
  submitSuccess.value = "";
  dataFieldErrors.value = {};
  applyDataForm({
    dict_type_context: selectedType.value?.name ?? item.dict_type_name,
    label: item.label,
    value: item.value,
    color: item.color ?? "",
    description: item.description ?? "",
    sort: String(item.sort),
    enabled: item.enabled,
    is_default: item.is_default,
  });
}

function resetTypeFilters() {
  typeFilters.keyword = "";
  typeFilters.enabled = "";
  typePage.value = 1;
  void loadTypes();
}

function resetDataFilters() {
  dataFilters.keyword = "";
  dataFilters.enabled = "";
  dataPage.value = 1;
  void loadData();
}

function resolveTypeRowClass(item: SystemDictType): string {
  return item.id === selectedTypeId.value ? "dict-selectable-row dict-selectable-row-active" : "dict-selectable-row";
}

function handleTypePageSizeChange(value: number) {
  typePageSize.value = value;
  typePage.value = 1;
}

function handleDataPageSizeChange(value: number) {
  dataPageSize.value = value;
  dataPage.value = 1;
}

function validateTypeForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!typeEditingId.value && !typeForm.code.trim()) {
    nextErrors.code = t("system.dict.validation.typeCodeRequired");
  }

  if (!typeForm.name.trim()) {
    nextErrors.name = t("system.dict.validation.typeNameRequired");
  }

  if (!typeForm.category.trim()) {
    nextErrors.category = t("system.dict.validation.categoryRequired");
  }

  if (!typeForm.sort.trim()) {
    nextErrors.sort = t("system.dict.validation.sortRequired");
  }

  typeFieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

function validateDataForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!selectedType.value) {
    dataSubmitError.value = t("system.dict.validation.selectTypeFirst");
    return false;
  }

  if (!dataForm.label.trim()) {
    nextErrors.label = t("system.dict.validation.labelRequired");
  }

  if (!dataForm.value.trim()) {
    nextErrors.value = t("system.dict.validation.valueRequired");
  }

  dataFieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadTypes() {
  loadingTypes.value = true;
  typeErrorMessage.value = "";

  try {
    const enabled = typeFilters.enabled === "" ? null : typeFilters.enabled === "true";
    const keyword = typeFilters.keyword.trim() || undefined;
    const nextTypes = await fetchSystemDictTypes({ enabled, keyword });
    dictTypes.value = nextTypes;

    if (nextTypes.length === 0) {
      dictData.value = [];
      ensureSelectedDictType(nextTypes);
      return;
    }

    ensureSelectedDictType(nextTypes);
  } catch (error) {
    typeErrorMessage.value = error instanceof Error ? error.message : t("system.dict.loadError");
  } finally {
    loadingTypes.value = false;
  }
}

async function loadData() {
  if (!selectedTypeId.value) {
    dictData.value = [];
    dataErrorMessage.value = "";
    return;
  }

  loadingData.value = true;
  dataErrorMessage.value = "";

  try {
    const enabled = dataFilters.enabled === "" ? null : dataFilters.enabled === "true";
    const keyword = dataFilters.keyword.trim() || undefined;
    dictData.value = await fetchSystemDictData({
      dict_type_id: selectedTypeId.value,
      enabled,
      keyword,
    });
  } catch (error) {
    dataErrorMessage.value = error instanceof Error ? error.message : t("system.dict.loadError");
  } finally {
    loadingData.value = false;
  }
}

async function loadWorkspace() {
  await loadTypes();
  if (dataDetailOpen.value) {
    await loadData();
  }
}

async function loadDictionaryResources() {
  await loadAdminResources(
    [
      { model: "SystemDictType", target: dictTypeResource },
      { model: "SystemDictData", target: dictDataResource },
    ],
    {
      missing: "字典资源元数据未完整注册，页面已切换为兼容模式。",
      loadError: "字典资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

function selectType(dictTypeId: string) {
  if (!selectDictType(dictTypeId)) {
    return;
  }

  dataPage.value = 1;
  if (dataModalOpen.value) {
    syncDataFormContext();
  }
  if (dataDetailOpen.value) {
    void loadData();
  }
}

async function openDataDetailModal(item: SystemDictType) {
  openDictDataDetail(item);
  await loadData();
}

function closeDataDetailModal() {
  closeDictDataDetail();
}

async function handleDeleteType(item: SystemDictType) {
  if (!confirm(t("system.dict.confirm.deleteType", { name: item.name }))) {
    return;
  }

  try {
    await deleteSystemDictType(item.id);
    await loadTypes();
    if (dataDetailOpen.value) {
      await loadData();
    }
    submitSuccess.value = t("system.dict.success.deleteType", { code: item.code });
  } catch (error) {
    typeSubmitError.value = error instanceof Error ? error.message : t("system.dict.deleteTypeError");
  }
}

async function handleDeleteData(item: SystemDictData) {
  if (!confirm(t("system.dict.confirm.deleteData", { label: item.label }))) {
    return;
  }

  try {
    await deleteSystemDictData(item.id);
    await loadTypes();
    await loadData();
    submitSuccess.value = t("system.dict.success.deleteData", { value: item.value });
  } catch (error) {
    dataSubmitError.value = error instanceof Error ? error.message : t("system.dict.deleteDataError");
  }
}

async function submitType() {
  if (!validateTypeForm()) {
    return;
  }

  typeSubmitting.value = true;
  typeSubmitError.value = "";
  submitSuccess.value = "";

  try {
    if (typeEditingId.value) {
      const updated = await updateSystemDictType(typeEditingId.value, {
        name: typeForm.name.trim(),
        category: typeForm.category.trim(),
        description: toOptionalString(typeForm.description),
        sort: toNumberInput(typeForm.sort),
        enabled: typeForm.enabled,
        is_system: typeForm.is_system,
      });
      await loadTypes();
      closeTypeModal();
      submitSuccess.value = t("system.dict.success.updateType", { code: updated.code });
    } else {
      const created = await createSystemDictType({
        code: typeForm.code.trim(),
        name: typeForm.name.trim(),
        category: typeForm.category.trim(),
        description: toOptionalString(typeForm.description),
        sort: toNumberInput(typeForm.sort),
        enabled: typeForm.enabled,
        is_system: typeForm.is_system,
      });
      await loadTypes();
      selectedTypeId.value = created.id;
      closeTypeModal();
      submitSuccess.value = t("system.dict.success.createType", { code: created.code });
      if (dataDetailOpen.value) {
        await loadData();
      }
    }
  } catch (error) {
    typeSubmitError.value = error instanceof Error ? error.message : t("system.dict.saveTypeError");
  } finally {
    typeSubmitting.value = false;
  }
}

async function submitData() {
  dataSubmitError.value = "";

  if (!validateDataForm()) {
    return;
  }

  dataSubmitting.value = true;
  submitSuccess.value = "";

  try {
    if (dataEditingId.value) {
      const updated = await updateSystemDictData(dataEditingId.value, {
        label: dataForm.label.trim(),
        value: dataForm.value.trim(),
        color: toOptionalString(dataForm.color),
        description: toOptionalString(dataForm.description),
        sort: toNumberInput(dataForm.sort),
        enabled: dataForm.enabled,
        is_default: dataForm.is_default,
      });
      await loadTypes();
      await loadData();
      closeDataModal();
      submitSuccess.value = t("system.dict.success.updateData", { value: updated.value });
    } else {
      const created = await createSystemDictData({
        dict_type_id: selectedType.value!.id,
        label: dataForm.label.trim(),
        value: dataForm.value.trim(),
        color: toOptionalString(dataForm.color),
        description: toOptionalString(dataForm.description),
        sort: toNumberInput(dataForm.sort),
        enabled: dataForm.enabled,
        is_default: dataForm.is_default,
      });
      await loadTypes();
      await loadData();
      closeDataModal();
      submitSuccess.value = t("system.dict.success.createData", { value: created.value });
    }
  } catch (error) {
    dataSubmitError.value = error instanceof Error ? error.message : t("system.dict.saveDataError");
  } finally {
    dataSubmitting.value = false;
  }
}

onMounted(() => {
  void Promise.all([loadDictionaryResources(), loadTypes()]);
});
</script>

