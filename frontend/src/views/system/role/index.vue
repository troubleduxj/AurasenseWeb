<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.role.title')"
      :description="t('system.role.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
          <button v-if="canCreateRoles" class="primary-button" type="button" @click="openCreateDialog">{{ t('system.role.create') }}</button>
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

    <SchemaListSection
      :columns="tableColumns"
      :rows="filteredRoles"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.role.loading')"
      :empty-text="t('system.role.empty')"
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
      :eyebrow="t('system.role.eyebrow')"
      :create-title="t('system.role.createTitle')"
      :edit-title="t('system.role.editTitle')"
      :create-description="t('system.role.createDescription')"
      :edit-description="t('system.role.editDescription')"
      :create-submit-label="t('system.role.createSubmit')"
      :edit-submit-label="t('system.role.editSubmit')"
      :create-loading-label="t('system.role.createLoading')"
      :edit-loading-label="t('system.role.editLoading')"
      @update:model-value="updateFormModel"
      @submit="submitRole"
      @reset="resetRoleForm"
      @close="closeRoleDialog"
    >
      <template #field-menu_ids>
        <div class="permission-block-header">
          <div>
            <span class="form-label">{{ t('system.role.permissionBlock.title') }}</span>
            <p class="permission-block-note">{{ t('system.role.permissionBlock.note') }}</p>
          </div>
          <span class="catalog-tag">{{ t('system.role.permissionBlock.selected') }} {{ form.menu_ids.length }} {{ t('common.itemsUnit') }}</span>
        </div>

        <div v-if="permissionSections.length === 0" class="state-banner">{{ t('system.role.permissionBlock.noMenus') }}</div>
        <div v-else class="role-permission-stack">
          <article v-for="section in permissionSections" :key="section.key" class="role-permission-card">
            <header class="role-permission-header">
              <div>
                <strong>{{ section.title }}</strong>
                <p>{{ section.description }}</p>
              </div>
              <span class="catalog-tag">{{ countSelected(section.menuIds) }}/{{ section.menuIds.length }}</span>
            </header>

            <div class="role-resource-grid">
              <article v-for="resource in section.resources" :key="resource.key" class="role-resource-card">
                <div class="role-resource-head">
                  <label class="role-checkbox role-checkbox-strong">
                    <input
                      :checked="isAllSelected(resource.menuIds)"
                      :disabled="submitting"
                      type="checkbox"
                      @change="toggleManyFromEvent(resource.menuIds, $event)"
                    />
                    <span>{{ resource.title }}</span>
                  </label>
                  <small>{{ countSelected(resource.menuIds) }}/{{ resource.menuIds.length }}</small>
                </div>

                <div class="role-action-grid">
                  <label v-for="menu in resource.items" :key="menu.id" class="role-checkbox">
                    <input
                      :checked="form.menu_ids.includes(menu.id)"
                      :disabled="submitting"
                      type="checkbox"
                      @change="toggleSingleMenu(menu.id, $event)"
                    />
                    <span>{{ menu.permissionLabel }}</span>
                  </label>
                </div>
              </article>
            </div>
          </article>
        </div>
      </template>
    </SchemaCrudModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemRole,
  deleteSystemRole,
  fetchSystemMenus,
  fetchSystemRoles,
  updateSystemRole,
  type SystemMenu,
  type SystemRole,
} from "@/api/system/management";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import {
  buildResourceFilterFields,
  buildResourceSummaryItems,
} from "@/features/admin/resourceAdapters";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import { useAccessStore } from "@/store/access";
import { toOptionalString } from "@/utils/monitorForms";

const { t } = useI18n();

interface RoleFormState {
  code: string;
  name: string;
  description: string;
  enabled: boolean;
  is_system: boolean;
  menu_ids: string[];
}

interface RoleFilterState {
  keyword: string;
  enabled: string;
  is_system: string;
}

interface PermissionMenuItem extends SystemMenu {
  action: string;
  permissionLabel: string;
  resourceKey: string;
  resourceTitle: string;
}

interface PermissionResourceGroup {
  key: string;
  title: string;
  menuIds: string[];
  items: PermissionMenuItem[];
}

interface PermissionSection {
  key: string;
  title: string;
  description: string;
  menuIds: string[];
  resources: PermissionResourceGroup[];
}

const moduleLabelMap: Record<string, string> = {
  monitor: t('monitor.sections.monitoring.title'),
  system: t('system.section.title'),
};

const resourceLabelMap: Record<string, string> = {
  dashboard: t('monitor.pages.dashboard.title'),
  realtime: t('monitor.pages.realtime.title'),
  history: t('monitor.pages.history.title'),
  device: t('monitor.pages.deviceList.title'),
  list: t('monitor.pages.deviceList.title'),
  type: t('monitor.pages.deviceType.title'),
  field: t('monitor.pages.deviceField.title'),
  datasource: t('monitor.pages.datasource.title'),
  alarm: t('monitor.pages.alarmMonitoring.title'),
  monitoring: t('monitor.pages.alarmMonitoring.title'),
  rules: t('monitor.pages.alarmRules.title'),
  records: t('monitor.pages.alarmRecords.title'),
  statistics: t('monitor.pages.statistics.title'),
  user: t('system.pages.user.title'),
  role: t('system.pages.role.title'),
  menu: t('system.pages.menu.title'),
  department: t('system.pages.department.title'),
  permission: t('system.pages.permission.title'),
  dictionary: t('system.pages.dict.title'),
  "audit-log": t('system.pages.auditLog.title'),
  session: t('system.pages.session.title'),
  config: t('system.pages.config.title'),
};

const actionLabelMap: Record<string, string> = {
  view: t('common.detail'),
  create: t('common.create'),
  update: t('common.edit'),
  delete: t('common.delete'),
  export: "Export",
  import: "Import",
  revoke: "Revoke",
};

const accessStore = useAccessStore();

const filters = reactive<RoleFilterState>({
  keyword: "",
  enabled: "",
  is_system: "",
});

const roles = ref<SystemRole[]>([]);
const menus = ref<SystemMenu[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const showSummaryCards = useSummaryCardVisibility("system.role");
const roleResource = ref<AdminResourceMeta | null>(null);
const {
  errorMessage: resourceRegistryError,
  loadResources: loadAdminResources,
} = useAdminResourceMetadata();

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
} = useCrudDialog<SystemRole, RoleFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      code: item.code,
      name: item.name,
      description: item.description ?? "",
      enabled: item.enabled,
      is_system: item.is_system,
      menu_ids: [...item.menu_ids],
    };
  },
});

const canCreateRoles = computed(() => hasPermission("system:role:create"));
const canUpdateRoles = computed(() => hasPermission("system:role:update"));
const canDeleteRoles = computed(() => hasPermission("system:role:delete"));

const summaryItems = computed(() =>
  buildResourceSummaryItems(roles.value, roles.value.length, [
    {
      kind: "total",
      label: t("system.role.stats.total"),
      note: t("system.role.stats.totalNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: t("system.role.stats.enabled"),
      note: t("system.role.stats.enabledNote"),
    },
    {
      key: "system",
      kind: "truthy-count",
      field: "is_system",
      label: t("system.role.stats.system"),
      note: t("system.role.stats.systemNote"),
      tone: "warning",
    },
  ]),
);

const filterFields = computed<SchemaFilterField[]>(() =>
  roleResource.value ? buildRoleFilterFieldsFromResource(roleResource.value) : buildFallbackRoleFilterFields(),
);

const filteredRoles = computed(() => {
  let result = roles.value;
  const kw = filters.keyword.trim().toLowerCase();
  if (kw) {
    result = result.filter(
      (r) =>
        r.code.toLowerCase().includes(kw) ||
        r.name.toLowerCase().includes(kw) ||
        (r.description ?? "").toLowerCase().includes(kw),
    );
  }
  if (filters.enabled !== "") {
    const enabled = filters.enabled === "true";
    result = result.filter((r) => r.enabled === enabled);
  }
  if (filters.is_system !== "") {
    const system = filters.is_system === "true";
    result = result.filter((r) => r.is_system === system);
  }
  return result;
});

const tableColumns = computed<SchemaTableColumn<SystemRole>[]>(() => [
  {
    key: "code",
    label: t("system.role.field.code"),
    kind: "meta",
    value: (item) => item.code,
    meta: (item) => item.name,
    width: "20%",
  },
  {
    key: "description",
    label: t("system.role.field.description"),
    value: (item) => item.description || "-",
  },
  {
    key: "menu_count",
    label: t("system.role.field.menuCount"),
    value: (item) => item.menu_ids.length,
    align: "center",
    width: "100px",
  },
  {
    key: "enabled",
    label: t("system.role.field.enabled"),
    kind: "status",
    value: (item) => (item.enabled ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "100px",
  },
  {
    key: "scope",
    label: t("system.role.field.scope"),
    kind: "tag",
    value: (item) => (item.is_system ? t("system.role.typeFilter.system") : t("system.role.typeFilter.custom")),
    align: "center",
    width: "120px",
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
        visible: () => canUpdateRoles.value,
        onClick: (item) => openEditDialog(item),
      },
      {
        key: "delete",
        label: t("common.delete"),
        visible: (item) => canDeleteRoles.value && !item.is_system,
        onClick: (item) => void handleDeleteRole(item),
      },
    ],
  },
]);

const permissionSections = computed<PermissionSection[]>(() => {
  const groupedByModule = new Map<string, PermissionMenuItem[]>();

  menus.value
    .filter((menu) => menu.is_enabled && menu.permission_code)
    .forEach((menu) => {
      const permissionCode = menu.permission_code ?? "";
      const segments = permissionCode.split(":").filter(Boolean);
      const moduleKey = segments[0] || "unknown";
      const action = segments[segments.length - 1] || "view";
      const resourceSegments = segments.slice(1, Math.max(segments.length - 1, 1));
      const resourceLeaf = resourceSegments[resourceSegments.length - 1] || menu.code;
      const enriched: PermissionMenuItem = {
        ...menu,
        action,
        permissionLabel: actionLabelMap[action] ?? formatFallbackLabel(action),
        resourceKey: resourceSegments.join(":") || menu.code,
        resourceTitle: resourceLabelMap[resourceLeaf] ?? formatFallbackLabel(resourceLeaf),
      };

      const current = groupedByModule.get(moduleKey) ?? [];
      current.push(enriched);
      groupedByModule.set(moduleKey, current);
    });

  return Array.from(groupedByModule.entries())
    .map(([moduleKey, moduleMenus]) => {
      const resourceMap = new Map<string, PermissionMenuItem[]>();

      moduleMenus.forEach((menu) => {
        const current = resourceMap.get(menu.resourceKey) ?? [];
        current.push(menu);
        resourceMap.set(menu.resourceKey, current);
      });

      const resources = Array.from(resourceMap.entries())
        .map(([resourceKey, resourceMenus]) => ({
          key: resourceKey,
          title: resourceMenus[0]?.resourceTitle ?? resourceKey,
          menuIds: resourceMenus.map((item) => item.id),
          items: [...resourceMenus].sort((left, right) => orderAction(left.action) - orderAction(right.action)),
        }))
        .sort((left, right) => left.title.localeCompare(right.title, "zh-CN"));

      return {
        key: moduleKey,
        title: moduleLabelMap[moduleKey] ?? formatFallbackLabel(moduleKey),
        description: t("system.permission.matrix.moduleCount", { count: resources.length }),
        menuIds: moduleMenus.map((item) => item.id),
        resources,
      };
    })
    .sort((left, right) => left.title.localeCompare(right.title, "zh-CN"));
});

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.role.formSection.basicTitle"),
    description: t("system.role.formSection.basicDescription"),
    fields: [
      {
        key: "code",
        label: t("system.role.field.code"),
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: t("system.role.field.name"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "description",
        label: t("system.role.field.description"),
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "permissions",
    title: t("system.role.formSection.permissionTitle"),
    description: t("system.role.formSection.permissionDescription"),
    fields: [
      {
        key: "menu_ids",
        label: t("system.role.permissionBlock.title"),
        type: "custom",
        fullWidth: true,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.role.formSection.governanceTitle"),
    description: t("system.role.formSection.governanceDescription"),
    fields: [
      {
        key: "enabled",
        label: t("common.enabled"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.role.hint.enabled"),
      },
      {
        key: "is_system",
        label: t("system.role.typeFilter.system"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.role.hint.isSystem"),
      },
    ],
  },
]);

function createEmptyForm(): RoleFormState {
  return {
    code: "",
    name: "",
    description: "",
    enabled: true,
    is_system: false,
    menu_ids: [],
  };
}

function buildFallbackRoleFilterFields(): SchemaFilterField[] {
  return [
    {
      key: "keyword",
      label: t("system.role.field.keyword"),
      placeholder: t("system.role.placeholder.keyword"),
    },
    {
      key: "enabled",
      label: t("system.role.field.status"),
      type: "select",
      options: [
        { label: t("system.role.statusFilter.all"), value: "" },
        { label: t("common.enabled"), value: "true" },
        { label: t("common.disabled"), value: "false" },
      ],
    },
    {
      key: "is_system",
      label: t("system.role.field.roleType"),
      type: "select",
      options: [
        { label: t("system.role.typeFilter.all"), value: "" },
        { label: t("system.role.typeFilter.system"), value: "true" },
        { label: t("system.role.typeFilter.custom"), value: "false" },
      ],
    },
  ];
}

function buildRoleFilterFieldsFromResource(resource: AdminResourceMeta): SchemaFilterField[] {
  return buildResourceFilterFields(resource).map((field) => {
    if (field.key === "q") {
      return {
        ...field,
        key: "keyword",
        label: t("system.role.field.keyword"),
        placeholder: t("system.role.placeholder.keyword"),
      };
    }

    if (field.key === "enabled") {
      return {
        ...field,
        label: t("system.role.field.status"),
        options: [
          { label: t("system.role.statusFilter.all"), value: "" },
          { label: t("common.enabled"), value: "true" },
          { label: t("common.disabled"), value: "false" },
        ],
      };
    }

    if (field.key === "is_system") {
      return {
        ...field,
        label: t("system.role.field.roleType"),
        options: [
          { label: t("system.role.typeFilter.all"), value: "" },
          { label: t("system.role.typeFilter.system"), value: "true" },
          { label: t("system.role.typeFilter.custom"), value: "false" },
        ],
      };
    }

    return field;
  });
}

function formatFallbackLabel(value: string): string {
  return value
    .split(/[-_]/)
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function orderAction(action: string): number {
  const order = ["view", "create", "update", "delete", "export", "import", "revoke"];
  const index = order.indexOf(action);
  return index >= 0 ? index : 99;
}

function countSelected(menuIds: string[]): number {
  return menuIds.filter((menuId) => form.menu_ids.includes(menuId)).length;
}

function isAllSelected(menuIds: string[]): boolean {
  return menuIds.length > 0 && menuIds.every((menuId) => form.menu_ids.includes(menuId));
}

function setMenuIds(menuIds: string[]) {
  applyFormState({
    ...form,
    menu_ids: menuIds,
  });

  const nextErrors = { ...fieldErrors.value };
  delete nextErrors.menu_ids;
  fieldErrors.value = nextErrors;
}

function toggleMany(menuIds: string[], checked: boolean) {
  const selected = new Set(form.menu_ids);

  if (checked) {
    menuIds.forEach((menuId) => selected.add(menuId));
  } else {
    menuIds.forEach((menuId) => selected.delete(menuId));
  }

  setMenuIds(Array.from(selected));
}

function toggleManyFromEvent(menuIds: string[], event: Event) {
  const target = event.target;
  if (!(target instanceof HTMLInputElement)) {
    return;
  }

  toggleMany(menuIds, target.checked);
}

function toggleSingleMenu(menuId: string, event: Event) {
  const target = event.target;
  if (!(target instanceof HTMLInputElement)) {
    return;
  }

  const selected = new Set(form.menu_ids);
  if (target.checked) {
    selected.add(menuId);
  } else {
    selected.delete(menuId);
  }

  setMenuIds(Array.from(selected));
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: SystemRole) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeRoleDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetRoleForm() {
  fieldErrors.value = {};
  resetForm();
}

function applyFilterState(next: Record<string, string>) {
  filters.keyword = next.keyword ?? "";
  filters.enabled = next.enabled ?? "";
  filters.is_system = next.is_system ?? "";
}

function resetFilters() {
  filters.keyword = "";
  filters.enabled = "";
  filters.is_system = "";
  void loadWorkspace();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof RoleFormState] !== next[key]);
  applyFormState(next as RoleFormState);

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
    nextErrors.code = t("system.role.validation.codeRequired");
  }

  if (!form.name.trim()) {
    nextErrors.name = t("system.role.validation.nameRequired");
  }

  if (form.menu_ids.length === 0) {
    nextErrors.menu_ids = t("system.role.validation.menuIdsRequired");
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadWorkspace() {
  await runLoad(async () => {
    const [roleRows, menuRows] = await Promise.all([fetchSystemRoles(), fetchSystemMenus()]);
    roles.value = roleRows;
    menus.value = menuRows;
  }, t("system.role.loadError"));
}

async function loadRoleResource() {
  await loadAdminResources(
    [{ model: "SystemRole", target: roleResource }],
    {
      missing: "角色资源元数据未注册，页面已切换为兼容模式。",
      loadError: "角色资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

async function refreshAccessContext() {
  try {
    await accessStore.refresh();
  } catch {
    // 避免上下文刷新失败影响角色维护主流程。
  }
}

async function handleDeleteRole(item: SystemRole) {
  if (!confirm(t("system.role.confirm.delete", { name: item.name }))) {
    return;
  }

  try {
    await deleteSystemRole(item.id);
    submitSuccess.value = t("system.role.success.delete", { name: item.name });
    await loadWorkspace();
    await refreshAccessContext();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.role.deleteError");
  }
}

async function submitRole() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: () =>
      createSystemRole({
        code: form.code.trim(),
        name: form.name.trim(),
        description: toOptionalString(form.description),
        enabled: form.enabled,
        is_system: form.is_system,
        menu_ids: form.menu_ids,
      }),
    update: (roleId) =>
      updateSystemRole(roleId, {
        name: form.name.trim(),
        description: toOptionalString(form.description),
        enabled: form.enabled,
        is_system: form.is_system,
        menu_ids: form.menu_ids,
      }),
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadWorkspace();
      await refreshAccessContext();
    },
    getSuccessMessage: (role, mode) =>
      mode === "create" ? t("system.role.success.create", { name: role.name }) : t("system.role.success.update", { name: role.name }),
    errorMessage: t("system.role.saveError"),
  });
}

onMounted(() => {
  void Promise.all([loadRoleResource(), loadWorkspace()]);
});
</script>


