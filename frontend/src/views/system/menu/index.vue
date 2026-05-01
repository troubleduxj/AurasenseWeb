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
      <MonitorStatCard :label="t('system.menu.stats.total')" :value="menus.length" :note="t('system.menu.stats.totalNote')" tone="accent" />
      <MonitorStatCard :label="t('system.menu.stats.visible')" :value="visibleCount" :note="t('system.menu.stats.visibleNote')" />
      <MonitorStatCard :label="t('system.menu.stats.directory')" :value="directoryCount" :note="t('system.menu.stats.directoryNote')" tone="warning" />
    </div>

    <div v-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <SchemaListSection
      :columns="tableColumns"
      :rows="menus"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.menu.loading')"
      :empty-text="t('system.menu.empty')"
      :row-key="(item) => item.id"
      headerless
      :toolbar-title="t('system.menu.title')"
      :toolbar-description="t('system.menu.description')"
    >
      <template #toolbarLeading>
        <span class="session-toolbar-leading">
          {{ t('system.menu.stats.totalNote') }}
        </span>
      </template>

      <template #toolbarActions>
        <button class="ghost-button" type="button" :disabled="loading" @click="loadMenus">
          {{ loading ? t('common.loading') : t('common.refresh') }}
        </button>
        <button v-if="canCreateMenu" class="primary-button" type="button" @click="openCreateDialog">
          {{ t('system.menu.create') }}
        </button>
      </template>
    </SchemaListSection>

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

import { createSystemMenu, fetchSystemMenus, updateSystemMenu, type SystemMenu } from "@/api/system/management";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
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

const menuTypeLabelMap: Record<string, string> = {
  directory: t("system.menu.menuType.directory"),
  page: t("system.menu.menuType.page"),
  button: t("system.menu.menuType.button"),
};

const accessStore = useAccessStore();
const showSummaryCards = useSummaryCardVisibility("system.menu");
const menus = ref<SystemMenu[]>([]);
const fieldErrors = ref<Record<string, string>>({});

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

const visibleCount = computed(() => menus.value.filter((item) => item.is_visible).length);
const directoryCount = computed(() => menus.value.filter((item) => item.menu_type === "directory").length);
const parentOptions = computed(() =>
  menus.value
    .filter((item) => item.id !== editingId.value && item.menu_type !== "button")
    .map((item) => ({ label: item.title, value: item.id })),
);
const canCreateMenu = computed(() => hasPermission("system:menu:create"));
const canUpdateMenu = computed(() => hasPermission("system:menu:update"));

const tableColumns = computed<SchemaTableColumn<SystemMenu>[]>(() => [
  {
    key: "title",
    label: t("system.menu.field.title"),
    kind: "meta",
    value: (item) => item.title,
    meta: (item) => item.description || t("system.menu.placeholder.noDescription"),
    width: "22%",
  },
  { key: "code", label: t("system.menu.field.code"), value: (item) => item.code, strong: true },
  { key: "parent_title", label: t("system.menu.field.parent"), value: (item) => item.parent_title || "-" },
  { key: "path", label: t("system.menu.field.path"), value: (item) => item.path || "-" },
  {
    key: "menu_type",
    label: t("system.menu.field.menuType"),
    kind: "tag",
    value: (item) => menuTypeLabelMap[item.menu_type] ?? item.menu_type,
    align: "center",
    width: "100px",
  },
  { key: "sort", label: t("system.menu.field.sort"), value: (item) => item.sort, align: "center", width: "80px" },
  {
    key: "is_enabled",
    label: t("system.menu.field.status"),
    kind: "status",
    value: (item) => (item.is_enabled ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.is_enabled ? "online" : "offline"),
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
        visible: () => canUpdateMenu.value,
        onClick: (item) => openEditDialog(item),
      },
    ],
  },
]);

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
    menus.value = await fetchSystemMenus();
  }, t("system.menu.loadError"));
}

async function refreshAccessContext() {
  try {
    await accessStore.refresh();
  } catch {
    // 避免导航权限刷新失败影响菜单维护主流程。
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
  void loadMenus();
});
</script>

