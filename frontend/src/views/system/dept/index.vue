<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.dept.title')"
      :description="t('system.dept.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
          <button v-if="canCreateDepartment" class="primary-button" type="button" @click="openCreateDialog">{{ t('system.dept.create') }}</button>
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
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="loadWorkspace"
      @reset="resetFilters"
    />

    <TreeResourceListSection
      class="page-card"
      :rows="departmentTreeRows"
      :columns="departmentTableColumns"
      tree-column-key="name"
      row-key="id"
      :expanded-ids="expandedDepartmentIds"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.dept.loading')"
      :empty-text="t('system.dept.empty')"
      table-class="menu-tree-table dept-tree-table"
      headerless
      @toggle-expanded="toggleDepartmentExpanded"
    >
      <template #treeCell="{ row }">
        <div class="menu-tree-copy">
          <strong>{{ row.name }}</strong>
          <div class="table-meta">
            {{ row.description || t("common.noDescription") }}
          </div>
        </div>
      </template>
    </TreeResourceListSection>

    <SchemaCrudModal
      :open="modalOpen"
      :loading="submitting"
      :is-editing="isEditing"
      :model-value="form"
      :sections="formSections"
      :errors="fieldErrors"
      :error-message="submitError"
      :eyebrow="t('system.dept.eyebrow')"
      :create-title="t('system.dept.createTitle')"
      :edit-title="t('system.dept.editTitle')"
      :create-description="t('system.dept.createDescription')"
      :edit-description="t('system.dept.editDescription')"
      :create-submit-label="t('system.dept.createSubmit')"
      :edit-submit-label="t('system.dept.editSubmit')"
      :create-loading-label="t('system.dept.createLoading')"
      :edit-loading-label="t('system.dept.editLoading')"
      @update:model-value="updateFormModel"
      @submit="submitDepartment"
      @reset="resetDepartmentForm"
      @close="closeDepartmentDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemDepartment,
  deleteSystemDepartment,
  fetchSystemDepartments,
  updateSystemDepartment,
  type SystemDepartment,
} from "@/api/system/departments";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import {
  buildResourceFilterFields,
  buildResourceSummaryItems,
} from "@/features/admin/resourceAdapters";
import {
  type TreeResourceRow,
} from "@/features/admin/treeResourceAdapters";
import TreeResourceListSection from "@/features/admin/TreeResourceListSection.vue";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";
import { useTreeResourceState } from "@/features/admin/useTreeResourceState";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import { toNumberInput, toOptionalString } from "@/utils/monitorForms";

const { t } = useI18n();

interface DepartmentFormState {
  parent_id: string;
  code: string;
  name: string;
  leader: string;
  contact_phone: string;
  description: string;
  sort: string;
  enabled: boolean;
}

interface DepartmentFilterState {
  keyword: string;
  enabled: string;
}

type DepartmentTreeRow = TreeResourceRow<SystemDepartment>;

const departmentSort = (left: SystemDepartment, right: SystemDepartment) => {
  if (left.sort !== right.sort) {
    return left.sort - right.sort;
  }

  return left.name.localeCompare(right.name, "zh-CN");
};

function createEmptyForm(): DepartmentFormState {
  return {
    parent_id: "",
    code: "",
    name: "",
    leader: "",
    contact_phone: "",
    description: "",
    sort: "0",
    enabled: true,
  };
}

function buildFallbackDepartmentFilterFields(): SchemaFilterField[] {
  return [
    {
      key: "keyword",
      label: t("system.dept.field.keyword"),
      placeholder: t("system.dept.placeholder.keyword"),
    },
    {
      key: "enabled",
      label: t("system.dept.field.status"),
      type: "select",
      options: [
        { label: t("system.dept.status.all"), value: "" },
        { label: t("common.enabled"), value: "true" },
        { label: t("common.disabled"), value: "false" },
      ],
    },
  ];
}

function buildDepartmentFilterFieldsFromResource(resource: AdminResourceMeta): SchemaFilterField[] {
  return buildResourceFilterFields(resource).map((field) => {
    if (field.key === "q") {
      return {
        ...field,
        key: "keyword",
        label: t("system.dept.field.keyword"),
        placeholder: t("system.dept.placeholder.keyword"),
      };
    }

    if (field.key === "enabled") {
      return {
        ...field,
        label: t("system.dept.field.status"),
        options: [
          { label: t("system.dept.status.all"), value: "" },
          { label: t("common.enabled"), value: "true" },
          { label: t("common.disabled"), value: "false" },
        ],
      };
    }

    return field;
  });
}

const departments = ref<SystemDepartment[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("system.dept");
const departmentResource = ref<AdminResourceMeta | null>(null);
const {
  errorMessage: resourceRegistryError,
  loadResources: loadAdminResources,
} = useAdminResourceMetadata();
const {
  expandedIds: expandedDepartmentIds,
  treeRows: departmentTreeRows,
  syncExpanded: syncExpandedDepartments,
  toggleExpanded: toggleDepartmentExpanded,
} = useTreeResourceState({
  rows: departments,
  compare: departmentSort,
});

const filters = reactive<DepartmentFilterState>({
  keyword: "",
  enabled: "",
});

const {
  loading,
  submitting,
  modalOpen,
  errorMessage,
  submitError,
  submitSuccess,
  editingId,
  isEditing,
  form,
  applyFormState,
  resetForm,
  closeModal,
  startCreate,
  startEdit,
  runLoad,
  runSubmit,
} = useCrudDialog<SystemDepartment, DepartmentFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      parent_id: item.parent_id ?? "",
      code: item.code,
      name: item.name,
      leader: item.leader ?? "",
      contact_phone: item.contact_phone ?? "",
      description: item.description ?? "",
      sort: String(item.sort),
      enabled: item.enabled,
    };
  },
});

const enabledFilter = computed<boolean | null>(() => {
  if (filters.enabled === "") {
    return null;
  }

  return filters.enabled === "true";
});

const parentOptions = computed(() =>
  departments.value
    .filter((item) => item.id !== editingId.value)
    .map((item) => ({ label: item.name, value: item.id })),
);
const summaryItems = computed(() => [
  ...buildResourceSummaryItems(departments.value, departments.value.length, [
    {
      kind: "total",
      label: t("system.dept.stats.total"),
      note: t("system.dept.stats.totalNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: t("system.dept.stats.enabled"),
      note: t("system.dept.stats.enabledNote"),
    },
  ]),
  {
    key: "root",
    label: t("system.dept.stats.root"),
    value: departments.value.filter((item) => item.parent_id === null).length,
    note: t("system.dept.stats.rootNote"),
    tone: "warning" as const,
  },
]);
const filterFields = computed<SchemaFilterField[]>(() =>
  departmentResource.value
    ? buildDepartmentFilterFieldsFromResource(departmentResource.value)
    : buildFallbackDepartmentFilterFields(),
);
const canCreateDepartment = computed(() => hasPermission("system:department:create"));
const canUpdateDepartment = computed(() => hasPermission("system:department:update"));
const canDeleteDepartment = computed(() => hasPermission("system:department:delete"));
const departmentTableColumns = computed<SchemaTableColumn<DepartmentTreeRow>[]>(() => {
  const columns: SchemaTableColumn<DepartmentTreeRow>[] = [
    {
      key: "name",
      label: t("system.dept.field.name"),
      kind: "meta",
      value: (row) => row.name,
      meta: (row) => row.description || t("common.noDescription"),
    },
    {
      key: "code",
      label: t("system.dept.field.code"),
      strong: true,
    },
    {
      key: "leader",
      label: t("system.dept.field.leader"),
      value: (row) => row.leader || t("system.dept.placeholder.noLeader"),
    },
    {
      key: "contact_phone",
      label: t("system.dept.field.contactPhone"),
    },
    {
      key: "sort",
      label: t("system.dept.field.sort"),
      align: "center",
    },
    {
      key: "enabled",
      label: t("system.dept.field.status"),
      kind: "status",
      align: "center",
      value: (row) => (row.enabled ? t("common.enabled") : t("common.disabled")),
      tone: (row) => (row.enabled ? "online" : "offline"),
    },
  ];

  const actions = [
    ...(canUpdateDepartment.value
      ? [
          {
            key: "edit",
            label: t("common.edit"),
            onClick: (row: DepartmentTreeRow) => openEditDialog(row),
          },
        ]
      : []),
    ...(canDeleteDepartment.value
      ? [
          {
            key: "delete",
            label: t("common.delete"),
            buttonType: "danger" as const,
            onClick: async (row: DepartmentTreeRow) => {
              await handleDeleteDepartment(row);
            },
          },
        ]
      : []),
  ];

  if (actions.length > 0) {
    columns.push({
      key: "actions",
      label: t("common.action"),
      kind: "actions",
      align: "center",
      actions,
    });
  }

  return columns;
});
const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.dept.formSection.basicTitle"),
    description: t("system.dept.formSection.basicDescription"),
    fields: [
      {
        key: "code",
        label: t("system.dept.field.code"),
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: t("system.dept.field.name"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "parent_id",
        label: t("system.dept.field.parent"),
        type: "select",
        disabled: submitting.value,
        options: [{ label: t("system.dept.placeholder.noParent"), value: "" }, ...parentOptions.value],
      },
      {
        key: "sort",
        label: t("system.dept.field.sort"),
        type: "number",
        disabled: submitting.value,
        min: 0,
        step: 1,
        required: true,
      },
    ],
  },
  {
    key: "contact",
    title: t("system.dept.formSection.contactTitle"),
    description: t("system.dept.formSection.contactDescription"),
    fields: [
      {
        key: "leader",
        label: t("system.dept.field.leader"),
        disabled: submitting.value,
      },
      {
        key: "contact_phone",
        label: t("system.dept.field.contactPhone"),
        disabled: submitting.value,
      },
      {
        key: "description",
        label: t("system.dept.field.description"),
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.dept.formSection.governanceTitle"),
    description: t("system.dept.formSection.governanceDescription"),
    fields: [
      {
        key: "enabled",
        label: t("system.dept.field.enabled"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.dept.hint.enabled"),
      },
    ],
  },
]);

function applyFilterState(next: Record<string, string>) {
  filters.keyword = next.keyword ?? "";
  filters.enabled = next.enabled ?? "";
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: SystemDepartment) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeDepartmentDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetDepartmentForm() {
  fieldErrors.value = {};
  resetForm();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof DepartmentFormState] !== next[key]);
  applyFormState(next as DepartmentFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...fieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  fieldErrors.value = nextErrors;
}

function resetFilters() {
  filters.keyword = "";
  filters.enabled = "";
  void loadWorkspace();
}

async function handleDeleteDepartment(item: SystemDepartment) {
  if (!confirm(t("system.dept.confirm.delete", { name: item.name }))) {
    return;
  }

  try {
    await deleteSystemDepartment(item.id);
    submitSuccess.value = t("system.dept.success.delete", { name: item.name });
    await loadWorkspace();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.dept.deleteError");
  }
}

function validateForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!form.code.trim()) {
    nextErrors.code = t("system.dept.validation.codeRequired");
  }

  if (!form.name.trim()) {
    nextErrors.name = t("system.dept.validation.nameRequired");
  }

  if (!form.sort.trim()) {
    nextErrors.sort = t("system.dept.validation.sortRequired");
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadWorkspace() {
  await runLoad(async () => {
    const keyword = filters.keyword.trim() || undefined;
    const departmentRows = await fetchSystemDepartments({ enabled: enabledFilter.value, keyword });

    departments.value = departmentRows;
    syncExpandedDepartments(departmentRows);
  }, t("system.dept.loadError"));
}

async function loadDepartmentResource() {
  await loadAdminResources(
    [{ model: "SystemDepartment", target: departmentResource }],
    {
      missing: "部门资源元数据未注册，页面已切换为兼容模式。",
      loadError: "部门资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

async function submitDepartment() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: () =>
      createSystemDepartment({
        parent_id: toOptionalString(form.parent_id),
        code: form.code.trim(),
        name: form.name.trim(),
        leader: toOptionalString(form.leader),
        contact_phone: toOptionalString(form.contact_phone),
        description: toOptionalString(form.description),
        sort: toNumberInput(form.sort),
        enabled: form.enabled,
      }),
    update: (departmentId) =>
      updateSystemDepartment(departmentId, {
        parent_id: toOptionalString(form.parent_id),
        name: form.name.trim(),
        leader: toOptionalString(form.leader),
        contact_phone: toOptionalString(form.contact_phone),
        description: toOptionalString(form.description),
        sort: toNumberInput(form.sort),
        enabled: form.enabled,
      }),
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadWorkspace();
    },
    getSuccessMessage: (department, mode) =>
      mode === "create" ? t("system.dept.success.create", { name: department.name }) : t("system.dept.success.update", { name: department.name }),
    errorMessage: t("system.dept.saveError"),
  });
}

onMounted(() => {
  void Promise.all([loadDepartmentResource(), loadWorkspace()]);
});
</script>

