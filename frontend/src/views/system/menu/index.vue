<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.menu.title')"
      :description="t('system.menu.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadMenus">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
          <button v-if="canCreateMenu" class="primary-button" type="button" @click="openCreateDialog">{{ t('system.menu.create') }}</button>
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

    <TreeResourceListSection
      class="page-card"
      :rows="menuTreeRows"
      :columns="menuTableColumns"
      tree-column-key="title"
      row-key="id"
      :expanded-ids="expandedMenuIds"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.menu.loading')"
      :empty-text="t('system.menu.empty')"
      headerless
      @toggle-expanded="toggleMenuExpanded"
    >
      <template #treeCell="{ row }">
        <div class="menu-tree-copy">
          <strong>{{ row.title }}</strong>
          <div class="table-meta">
            {{ row.description || t("system.menu.placeholder.noDescription") }}
          </div>
        </div>
      </template>

      <template #cell-permission_code="{ row }">
        <code class="menu-tree-code">{{ row.permission_code || "-" }}</code>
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
      :eyebrow="t('system.menu.eyebrow')"
      :create-title="t('system.menu.createTitle')"
      :edit-title="t('system.menu.editTitle')"
      :create-description="t('system.menu.createDescription')"
      :edit-description="t('system.menu.editDescription')"
      :create-submit-label="t('system.menu.createSubmit')"
      :edit-submit-label="t('system.menu.editSubmit')"
      :create-loading-label="t('system.menu.createLoading')"
      :edit-loading-label="t('system.menu.editLoading')"
      @update:model-value="updateFormModel"
      @submit="submitMenu"
      @reset="resetMenuForm"
      @close="closeMenuDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import { createSystemMenu, deleteSystemMenu, fetchSystemMenus, updateSystemMenu, type SystemMenu } from "@/api/system/management";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import { buildResourceSummaryItems } from "@/features/admin/resourceAdapters";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import {
  type TreeResourceRow,
} from "@/features/admin/treeResourceAdapters";
import TreeResourceListSection from "@/features/admin/TreeResourceListSection.vue";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";
import { useTreeResourceState } from "@/features/admin/useTreeResourceState";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import { useAccessStore } from "@/store/access";
import { toNumberInput, toOptionalString } from "@/utils/monitorForms";

const { t } = useI18n();

interface MenuFormState {
  parent_id: string;
  code: string;
  title: string;
  description: string;
  path: string;
  route_name: string;
  component: string;
  redirect: string;
  icon: string;
  permission_code: string;
  menu_type: string;
  sort: string;
  is_visible: boolean;
  is_enabled: boolean;
}

type MenuTreeRow = TreeResourceRow<SystemMenu>;

const menuTypeLabelMap: Record<string, string> = {
  directory: t("system.menu.menuType.directory"),
  page: t("system.menu.menuType.page"),
  button: t("system.menu.menuType.button"),
};

const accessStore = useAccessStore();
const showSummaryCards = useSummaryCardVisibility("system.menu");
const menus = ref<SystemMenu[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const menuResource = ref<AdminResourceMeta | null>(null);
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
} = useCrudDialog<SystemMenu, MenuFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      parent_id: item.parent_id ?? "",
      code: item.code,
      title: item.title,
      description: item.description ?? "",
      path: item.path ?? "",
      route_name: item.route_name ?? "",
      component: item.component ?? "",
      redirect: item.redirect ?? "",
      icon: item.icon ?? "",
      permission_code: item.permission_code ?? "",
      menu_type: item.menu_type,
      sort: String(item.sort),
      is_visible: item.is_visible,
      is_enabled: item.is_enabled,
    };
  },
});

const summaryItems = computed(() => [
  ...buildResourceSummaryItems(menus.value, menus.value.length, [
    {
      kind: "total",
      label: t("system.menu.stats.total"),
      note: t("system.menu.stats.totalNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "is_visible",
      label: t("system.menu.stats.visible"),
      note: t("system.menu.stats.visibleNote"),
    },
  ]),
  {
    key: "directory",
    label: t("system.menu.stats.directory"),
    value: menus.value.filter((item) => item.menu_type === "directory").length,
    note: t("system.menu.stats.directoryNote"),
    tone: "warning" as const,
  },
]);
const parentOptions = computed(() =>
  menus.value
    .filter((item) => item.id !== editingId.value && item.menu_type !== "button")
    .map((item) => ({ label: item.title, value: item.id })),
);
const canCreateMenu = computed(() => hasPermission("system:menu:create"));
const canUpdateMenu = computed(() => hasPermission("system:menu:update"));
const canDeleteMenu = computed(() => hasPermission("system:menu:delete"));

const menuTableColumns = computed<SchemaTableColumn<MenuTreeRow>[]>(() => {
  const columns: SchemaTableColumn<MenuTreeRow>[] = [
    {
      key: "title",
      label: t("system.menu.field.title"),
      kind: "meta",
      value: (row) => row.title,
      meta: (row) => row.description || t("system.menu.placeholder.noDescription"),
    },
    {
      key: "code",
      label: t("system.menu.field.code"),
      strong: true,
    },
    {
      key: "path",
      label: t("system.menu.field.path"),
    },
    {
      key: "permission_code",
      label: t("system.menu.field.permissionCode"),
    },
    {
      key: "menu_type",
      label: t("system.menu.field.menuType"),
      kind: "tag",
      align: "center",
      value: (row) => menuTypeLabelMap[row.menu_type] ?? row.menu_type,
    },
    {
      key: "sort",
      label: t("system.menu.field.sort"),
      align: "center",
    },
    {
      key: "is_enabled",
      label: t("system.menu.field.status"),
      kind: "status",
      align: "center",
      value: (row) => (row.is_enabled ? t("common.enabled") : t("common.disabled")),
      tone: (row) => (row.is_enabled ? "online" : "offline"),
    },
  ];

  const actions = [
    ...(canUpdateMenu.value
      ? [
          {
            key: "edit",
            label: t("common.edit"),
            onClick: (row: MenuTreeRow) => openEditDialog(row),
          },
        ]
      : []),
    ...(canDeleteMenu.value
      ? [
          {
            key: "delete",
            label: t("common.delete"),
            buttonType: "danger" as const,
            onClick: async (row: MenuTreeRow) => {
              await handleDeleteMenu(row);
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
const menuSort = (left: SystemMenu, right: SystemMenu) => {
  if (left.sort !== right.sort) {
    return left.sort - right.sort;
  }

  return left.title.localeCompare(right.title, "zh-CN");
};
const {
  expandedIds: expandedMenuIds,
  treeRows: menuTreeRows,
  syncExpanded: syncExpandedMenus,
  toggleExpanded: toggleMenuExpanded,
} = useTreeResourceState({
  rows: menus,
  compare: menuSort,
  defaultExpandedIds: (rows) => rows.filter((item) => item.menu_type === "directory").map((item) => item.id),
});

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.menu.formSection.identityTitle"),
    description: t("system.menu.formSection.identityDescription"),
    fields: [
      {
        key: "code",
        label: t("system.menu.field.code"),
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "title",
        label: t("system.menu.field.title"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "parent_id",
        label: t("system.menu.field.parent"),
        type: "select",
        disabled: submitting.value,
        options: [{ label: t("system.menu.placeholder.noParent"), value: "" }, ...parentOptions.value],
      },
      {
        key: "menu_type",
        label: t("system.menu.field.menuType"),
        type: "select",
        disabled: submitting.value,
        required: true,
        options: [
          { label: t("system.menu.menuType.directory"), value: "directory" },
          { label: t("system.menu.menuType.page"), value: "page" },
          { label: t("system.menu.menuType.button"), value: "button" },
        ],
      },
      {
        key: "sort",
        label: t("system.menu.field.sort"),
        type: "number",
        disabled: submitting.value,
        min: 0,
        step: 1,
        required: true,
      },
    ],
  },
  {
    key: "route",
    title: t("system.menu.formSection.routeTitle"),
    description: t("system.menu.formSection.routeDescription"),
    fields: [
      {
        key: "path",
        label: t("system.menu.field.path"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", notEquals: "button" },
      },
      {
        key: "route_name",
        label: t("system.menu.field.routeName"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", equals: "page" },
      },
      {
        key: "component",
        label: t("system.menu.field.component"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", equals: "page" },
      },
      {
        key: "redirect",
        label: t("system.menu.field.redirect"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", equals: "directory" },
      },
      {
        key: "icon",
        label: t("system.menu.field.icon"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", notEquals: "button" },
      },
      {
        key: "permission_code",
        label: t("system.menu.field.permissionCode"),
        disabled: submitting.value,
        visibleWhen: { key: "menu_type", in: ["page", "button"] },
        hint: t("system.menu.hint.permissionCode"),
      },
      {
        key: "description",
        label: t("system.menu.field.description"),
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.menu.formSection.governanceTitle"),
    description: t("system.menu.formSection.governanceDescription"),
    fields: [
      {
        key: "is_visible",
        label: t("system.menu.field.isVisible"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.menu.hint.isVisible"),
      },
      {
        key: "is_enabled",
        label: t("system.menu.field.isEnabled"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.menu.hint.isEnabled"),
      },
    ],
  },
]);

function createEmptyForm(): MenuFormState {
  return {
    parent_id: "",
    code: "",
    title: "",
    description: "",
    path: "",
    route_name: "",
    component: "",
    redirect: "",
    icon: "",
    permission_code: "",
    menu_type: "page",
    sort: "0",
    is_visible: true,
    is_enabled: true,
  };
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: SystemMenu) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeMenuDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetMenuForm() {
  fieldErrors.value = {};
  resetForm();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof MenuFormState] !== next[key]);
  const nextForm = { ...(next as MenuFormState) };

  if (changedKeys.includes("menu_type")) {
    if (nextForm.menu_type === "directory") {
      nextForm.route_name = "";
      nextForm.component = "";
      nextForm.permission_code = "";
    }

    if (nextForm.menu_type === "page") {
      nextForm.redirect = "";
    }

    if (nextForm.menu_type === "button") {
      nextForm.path = "";
      nextForm.route_name = "";
      nextForm.component = "";
      nextForm.redirect = "";
      nextForm.icon = "";
      nextForm.is_visible = false;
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

  if (!form.code.trim()) {
    nextErrors.code = t("system.menu.validation.codeRequired");
  }

  if (!form.title.trim()) {
    nextErrors.title = t("system.menu.validation.titleRequired");
  }

  if (!form.sort.trim()) {
    nextErrors.sort = t("system.menu.validation.sortRequired");
  }

  if (form.menu_type === "page" && !form.path.trim()) {
    nextErrors.path = t("system.menu.validation.pathRequired");
  }

  if (form.menu_type === "page" && !form.component.trim()) {
    nextErrors.component = t("system.menu.validation.componentRequired");
  }

  if (form.menu_type === "button" && !form.permission_code.trim()) {
    nextErrors.permission_code = t("system.menu.validation.permissionCodeRequired");
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function loadMenus() {
  await runLoad(async () => {
    const menuRows = await fetchSystemMenus();
    menus.value = menuRows;
    syncExpandedMenus(menuRows);
  }, t("system.menu.loadError"));
}

async function loadMenuResource() {
  await loadAdminResources(
    [{ model: "SystemMenu", target: menuResource }],
    {
      missing: "菜单资源元数据未注册，页面已切换为兼容模式。",
      loadError: "菜单资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

async function refreshAccessContext() {
  try {
    await accessStore.refresh();
  } catch {
    // 避免导航权限刷新失败影响菜单维护主流程。
  }
}

async function handleDeleteMenu(item: SystemMenu) {
  if (!confirm(t("system.menu.confirm.delete", { title: item.title }))) {
    return;
  }

  try {
    await deleteSystemMenu(item.id);
    submitSuccess.value = t("system.menu.success.delete", { title: item.title });
    await loadMenus();
    await refreshAccessContext();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.menu.deleteError");
  }
}

async function submitMenu() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: () =>
      createSystemMenu({
        parent_id: toOptionalString(form.parent_id),
        code: form.code.trim(),
        title: form.title.trim(),
        description: toOptionalString(form.description),
        path: toOptionalString(form.path),
        route_name: toOptionalString(form.route_name),
        component: toOptionalString(form.component),
        redirect: toOptionalString(form.redirect),
        icon: toOptionalString(form.icon),
        permission_code: toOptionalString(form.permission_code),
        menu_type: form.menu_type,
        sort: toNumberInput(form.sort),
        is_visible: form.is_visible,
        is_enabled: form.is_enabled,
      }),
    update: (menuId) =>
      updateSystemMenu(menuId, {
        parent_id: toOptionalString(form.parent_id),
        title: form.title.trim(),
        description: toOptionalString(form.description),
        path: toOptionalString(form.path),
        route_name: toOptionalString(form.route_name),
        component: toOptionalString(form.component),
        redirect: toOptionalString(form.redirect),
        icon: toOptionalString(form.icon),
        permission_code: toOptionalString(form.permission_code),
        menu_type: form.menu_type,
        sort: toNumberInput(form.sort),
        is_visible: form.is_visible,
        is_enabled: form.is_enabled,
      }),
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadMenus();
      await refreshAccessContext();
    },
    getSuccessMessage: (menu, mode) =>
      mode === "create" ? t("system.menu.success.create", { title: menu.title }) : t("system.menu.success.update", { title: menu.title }),
    errorMessage: t("system.menu.saveError"),
  });
}

onMounted(() => {
  void Promise.all([loadMenuResource(), loadMenus()]);
});
</script>

