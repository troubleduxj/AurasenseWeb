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
      <MonitorStatCard :label="t('system.dept.stats.total')" :value="departments.length" :note="t('system.dept.stats.totalNote')" tone="accent" />
      <MonitorStatCard :label="t('system.dept.stats.enabled')" :value="enabledCount" :note="t('system.dept.stats.enabledNote')" />
      <MonitorStatCard :label="t('system.dept.stats.root')" :value="rootCount" :note="t('system.dept.stats.rootNote')" tone="warning" />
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

    <div class="detail-stack">
      <section class="page-card">
        <MonitorSectionHeader
          :title="t('system.dept.tree.title')"
          :description="t('system.dept.tree.description')"
          :meta="t('system.dept.tree.rootCount', { count: treeNodes.length })"
        />

        <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
        <div v-else-if="loading" class="state-banner">{{ t('system.dept.loading') }}</div>
        <div v-else-if="treeNodes.length === 0" class="state-banner">{{ t('system.dept.empty') }}</div>

        <div class="tree-shell">
          <ul class="tree-list">
            <DepartmentTreeItem
              v-for="node in treeNodes"
              :key="node.id"
              :node="node"
              :editable="canUpdateDepartment"
              @edit="startEditById"
            />
          </ul>
        </div>
      </section>

      <section class="page-card">
        <MonitorSectionHeader
          :title="t('system.dept.list.title')"
          :description="t('system.dept.list.description')"
          :meta="t('system.dept.list.recordCount', { count: departments.length })"
        />

        <SchemaDataTable
          :columns="tableColumns"
          :error-message="errorMessage"
          :loading="loading"
          :loading-text="t('system.dept.loading')"
          :empty-text="t('system.dept.empty')"
          :row-key="(item) => item.id"
          :rows="departments"
        />
      </section>
    </div>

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
import { computed, defineComponent, h, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemDepartment,
  fetchSystemDepartmentTree,
  fetchSystemDepartments,
  updateSystemDepartment,
  type SystemDepartment,
  type SystemDepartmentTreeNode,
} from "@/api/system/departments";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDataTable from "@/components/common/SchemaDataTable.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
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

const DepartmentTreeItem = defineComponent({
  name: "DepartmentTreeItem",
  props: {
    node: {
      type: Object as () => SystemDepartmentTreeNode,
      required: true,
    },
    editable: {
      type: Boolean,
      default: true,
    },
  },
  emits: ["edit"],
  setup(props, { emit }) {
    return () =>
      h("li", { class: "tree-node" }, [
        h("div", { class: "tree-node-card" }, [
          h("div", { class: "tree-node-main" }, [
            h("strong", props.node.name),
            h("span", { class: "tree-node-meta" }, props.node.code),
            h("span", { class: "tree-node-meta" }, props.node.leader || t("system.dept.placeholder.noLeader")),
          ]),
          h("div", { class: "tree-node-actions" }, [
            h(
              "span",
              {
                class: "status-pill",
                "data-status": props.node.enabled ? "online" : "offline",
              },
              props.node.enabled ? t("common.enabled") : t("common.disabled"),
            ),
            props.editable
              ? h(
                  "button",
                  {
                    class: "ghost-button",
                    type: "button",
                    onClick: () => emit("edit", props.node.id),
                  },
                  t("common.edit"),
                )
              : null,
          ]),
        ]),
        props.node.children.length > 0
          ? h(
              "ul",
              { class: "tree-list tree-list-child" },
              props.node.children.map((child) =>
                h(DepartmentTreeItem, {
                  node: child,
                  editable: props.editable,
                  onEdit: (departmentId: string) => emit("edit", departmentId),
                }),
              ),
            )
          : null,
      ]);
  },
});

const departments = ref<SystemDepartment[]>([]);
const treeNodes = ref<SystemDepartmentTreeNode[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("system.dept");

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

const enabledCount = computed(() => departments.value.filter((item) => item.enabled).length);
const rootCount = computed(() => departments.value.filter((item) => item.parent_id === null).length);
const parentOptions = computed(() =>
  departments.value
    .filter((item) => item.id !== editingId.value)
    .map((item) => ({ label: item.name, value: item.id })),
);
const filterFields = computed<SchemaFilterField[]>(() => [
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
]);
const canCreateDepartment = computed(() => hasPermission("system:department:create"));
const canUpdateDepartment = computed(() => hasPermission("system:department:update"));

const tableColumns = computed<SchemaTableColumn<SystemDepartment>[]>(() => [
  {
    key: "name",
    label: t("system.dept.field.name"),
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => item.description || t("common.noDescription"),
    width: "22%",
  },
  { key: "code", label: t("system.dept.field.code"), value: (item) => item.code, strong: true },
  { key: "parent_name", label: t("system.dept.field.parent"), value: (item) => item.parent_name || "-" },
  { key: "leader", label: t("system.dept.field.leader"), value: (item) => item.leader || "-" },
  { key: "contact_phone", label: t("system.dept.field.contactPhone"), value: (item) => item.contact_phone || "-" },
  { key: "sort", label: t("system.dept.field.sort"), value: (item) => item.sort, align: "center", width: "80px" },
  {
    key: "enabled",
    label: t("system.dept.field.status"),
    kind: "status",
    value: (item) => (item.enabled ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "100px",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "120px",
    actions: [
      {
        key: "edit",
        label: t("common.edit"),
        visible: () => canUpdateDepartment.value,
        onClick: (item) => openEditDialog(item),
      },
    ],
  },
]);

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

function startEditById(departmentId: string) {
  if (!canUpdateDepartment.value) {
    return;
  }

  const target = departments.value.find((item) => item.id === departmentId);
  if (target) {
    openEditDialog(target);
  }
}

function resetFilters() {
  filters.keyword = "";
  filters.enabled = "";
  void loadWorkspace();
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
    const [departmentRows, treeRows] = await Promise.all([
      fetchSystemDepartments({ enabled: enabledFilter.value, keyword }),
      fetchSystemDepartmentTree({ enabled: enabledFilter.value, keyword }),
    ]);

    departments.value = departmentRows;
    treeNodes.value = treeRows;
  }, t("system.dept.loadError"));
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
  void loadWorkspace();
});
</script>

<style scoped>
.tree-shell {
  display: grid;
  gap: 12px;
}

.tree-list {
  display: grid;
  gap: 12px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.tree-list-child {
  margin-top: 12px;
  margin-left: 22px;
}

.tree-node-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 16px 18px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-alt);
  box-shadow: var(--shadow-soft);
}

.tree-node-main {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 12px;
}

.tree-node-meta {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
}

.tree-node-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
</style>

