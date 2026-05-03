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

    <section class="page-card">
      <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
      <div v-else-if="loading" class="state-banner">{{ t('system.dept.loading') }}</div>
      <BaseEmptyState
        v-else-if="departmentTreeRows.length === 0"
        tone="muted"
        compact
        :message="t('system.dept.empty')"
      />

      <BaseTableShell v-else>
        <table class="data-table menu-tree-table dept-tree-table">
          <thead>
            <tr>
              <th>{{ t("system.dept.field.name") }}</th>
              <th>{{ t("system.dept.field.code") }}</th>
              <th>{{ t("system.dept.field.leader") }}</th>
              <th>{{ t("system.dept.field.contactPhone") }}</th>
              <th class="schema-cell-center">{{ t("system.dept.field.sort") }}</th>
              <th class="schema-cell-center">{{ t("system.dept.field.status") }}</th>
              <th class="schema-cell-center">{{ t("common.action") }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in departmentTreeRows" :key="row.id">
              <td>
                <div
                  class="menu-tree-cell"
                  :style="{ '--menu-tree-depth': String(row.depth) }"
                >
                  <button
                    v-if="row.children.length > 0"
                    type="button"
                    class="menu-tree-toggle"
                    :aria-label="isDepartmentExpanded(row.id) ? t('common.collapseSidebar') : t('common.expandSidebar')"
                    :title="isDepartmentExpanded(row.id) ? t('common.collapseSidebar') : t('common.expandSidebar')"
                    @click="toggleDepartmentExpanded(row.id)"
                  >
                    <svg viewBox="0 0 16 16" fill="none" :class="{ 'menu-tree-toggle-icon-expanded': isDepartmentExpanded(row.id) }">
                      <path d="M5.5 3.5L10.5 8L5.5 12.5" />
                    </svg>
                  </button>
                  <span v-else class="menu-tree-toggle-placeholder" aria-hidden="true"></span>

                  <div class="menu-tree-copy">
                    <strong>{{ row.name }}</strong>
                    <div class="table-meta">
                      {{ row.description || t("common.noDescription") }}
                    </div>
                  </div>
                </div>
              </td>
              <td><strong>{{ row.code }}</strong></td>
              <td>{{ row.leader || t("system.dept.placeholder.noLeader") }}</td>
              <td>{{ row.contact_phone || "-" }}</td>
              <td class="schema-cell-center">{{ row.sort }}</td>
              <td class="schema-cell-center">
                <BaseStatusPill
                  :label="row.enabled ? t('common.enabled') : t('common.disabled')"
                  :tone="row.enabled ? 'online' : 'offline'"
                />
              </td>
              <td class="schema-cell-center">
                <div v-if="canUpdateDepartment || canDeleteDepartment" class="table-actions">
                  <BaseButton v-if="canUpdateDepartment" variant="ghost" @click="openEditDialog(row)">
                    {{ t("common.edit") }}
                  </BaseButton>
                  <BaseButton v-if="canDeleteDepartment" variant="danger" @click="handleDeleteDepartment(row)">
                    {{ t("common.delete") }}
                  </BaseButton>
                </div>
                <span v-else class="table-action-placeholder">-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </BaseTableShell>
    </section>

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
import BaseButton from "@/components/common/BaseButton.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import BaseTableShell from "@/components/common/BaseTableShell.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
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

interface DepartmentTreeRow extends SystemDepartment {
  depth: number;
  children: DepartmentTreeRow[];
}

const departmentSort = (left: SystemDepartment, right: SystemDepartment) => {
  if (left.sort !== right.sort) {
    return left.sort - right.sort;
  }

  return left.name.localeCompare(right.name, "zh-CN");
};

function sortDepartments(rows: SystemDepartment[]): SystemDepartment[] {
  return [...rows].sort(departmentSort);
}

function buildDepartmentTree(rows: SystemDepartment[]): DepartmentTreeRow[] {
  const byId = new Set(rows.map((item) => item.id));
  const byParent = new Map<string | null, SystemDepartment[]>();

  rows.forEach((item) => {
    const parentKey = item.parent_id && byId.has(item.parent_id) ? item.parent_id : null;
    const bucket = byParent.get(parentKey) ?? [];
    bucket.push(item);
    byParent.set(parentKey, bucket);
  });

  const build = (parentId: string | null, depth: number): DepartmentTreeRow[] =>
    sortDepartments(byParent.get(parentId) ?? []).map((item) => ({
      ...item,
      depth,
      children: build(item.id, depth + 1),
    }));

  return build(null, 0);
}

function flattenDepartmentTree(tree: DepartmentTreeRow[], expandedIds: string[]): DepartmentTreeRow[] {
  const expanded = new Set(expandedIds);
  const result: DepartmentTreeRow[] = [];

  const visit = (nodes: DepartmentTreeRow[]) => {
    nodes.forEach((node) => {
      result.push(node);
      if (node.children.length > 0 && expanded.has(node.id)) {
        visit(node.children);
      }
    });
  };

  visit(tree);
  return result;
}

function collectExpandableDepartmentIds(rows: SystemDepartment[]): string[] {
  const parentIds = new Set(rows.map((item) => item.parent_id).filter((parentId): parentId is string => Boolean(parentId)));
  return rows.filter((item) => parentIds.has(item.id)).map((item) => item.id);
}

function syncExpandedDepartments(rows: SystemDepartment[], expandedIds: string[]): string[] {
  const availableIds = new Set(rows.map((item) => item.id));
  const nextExpanded = expandedIds.filter((id) => availableIds.has(id));

  if (nextExpanded.length > 0) {
    return nextExpanded;
  }

  return collectExpandableDepartmentIds(rows);
}

function hasExpandedDepartment(expandedIds: string[], departmentId: string): boolean {
  return expandedIds.includes(departmentId);
}

function toggleExpandedDepartment(expandedIds: string[], departmentId: string): string[] {
  if (hasExpandedDepartment(expandedIds, departmentId)) {
    return expandedIds.filter((id) => id !== departmentId);
  }

  return [...expandedIds, departmentId];
}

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

const departments = ref<SystemDepartment[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("system.dept");
const expandedDepartmentIds = ref<string[]>([]);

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
const canDeleteDepartment = computed(() => hasPermission("system:department:delete"));
const departmentTree = computed<DepartmentTreeRow[]>(() => buildDepartmentTree(departments.value));
const departmentTreeRows = computed<DepartmentTreeRow[]>(() => flattenDepartmentTree(departmentTree.value, expandedDepartmentIds.value));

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
    expandedDepartmentIds.value = syncExpandedDepartments(departmentRows, expandedDepartmentIds.value);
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

function isDepartmentExpanded(departmentId: string): boolean {
  return hasExpandedDepartment(expandedDepartmentIds.value, departmentId);
}

function toggleDepartmentExpanded(departmentId: string) {
  expandedDepartmentIds.value = toggleExpandedDepartment(expandedDepartmentIds.value, departmentId);
}
</script>

