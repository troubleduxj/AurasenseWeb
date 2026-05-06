<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.user.title')"
      :description="t('system.user.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
          <button v-if="canCreateUsers" class="primary-button" type="button" @click="openCreateDialog">{{ t('system.user.create') }}</button>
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
      :rows="filteredUsers"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.user.loading')"
      :empty-text="t('system.user.empty')"
      :row-key="(item) => item.id"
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
      :eyebrow="t('system.user.eyebrow')"
      :create-title="t('system.user.createTitle')"
      :edit-title="t('system.user.editTitle')"
      :create-description="t('system.user.createDescription')"
      :edit-description="t('system.user.editDescription')"
      :create-submit-label="t('system.user.createSubmit')"
      :edit-submit-label="t('system.user.editSubmit')"
      :create-loading-label="t('system.user.createLoading')"
      :edit-loading-label="t('system.user.editLoading')"
      @update:model-value="updateFormModel"
      @submit="submitUser"
      @reset="resetUserForm"
      @close="closeUserDialog"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemUser,
  deleteSystemUser,
  fetchSystemRoles,
  fetchSystemUsers,
  updateSystemUser,
  type SystemRole,
  type SystemUser,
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
import { useAuthStore } from "@/store/auth";
import { toOptionalString } from "@/utils/monitorForms";
import { setShellFlashMessage } from "@/utils/shellFlash";

const { t } = useI18n();

interface UserFormState {
  username: string;
  display_name: string;
  email: string;
  password: string;
  is_active: boolean;
  is_superuser: boolean;
  role_ids: string[];
}

interface UserFilterState {
  keyword: string;
  is_active: string;
  is_superuser: string;
}

const authStore = useAuthStore();
const accessStore = useAccessStore();
const showSummaryCards = useSummaryCardVisibility("system.user");

const filters = reactive<UserFilterState>({
  keyword: "",
  is_active: "",
  is_superuser: "",
});

const users = ref<SystemUser[]>([]);
const roles = ref<SystemRole[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const userResource = ref<AdminResourceMeta | null>(null);
const page = ref(1);
const pageSize = ref(10);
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
} = useCrudDialog<SystemUser, UserFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      username: item.username,
      display_name: item.display_name,
      email: item.email ?? "",
      password: "",
      is_active: item.is_active,
      is_superuser: item.is_superuser,
      role_ids: [...item.role_ids],
    };
  },
});

const canCreateUsers = computed(() => hasPermission("system:user:create"));
const canUpdateUsers = computed(() => hasPermission("system:user:update"));
const canDeleteUsers = computed(() => hasPermission("system:user:delete"));
const roleOptions = computed(() =>
  roles.value.map((role) => ({
    label: `${role.name}（${role.code}）`,
    value: role.id,
  })),
);

const summaryItems = computed(() =>
  buildResourceSummaryItems(users.value, users.value.length, [
    {
      kind: "total",
      label: t("system.user.stats.total"),
      note: t("system.user.stats.totalNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "is_active",
      label: t("system.user.stats.active"),
      note: t("system.user.stats.activeNote"),
    },
    {
      key: "superuser",
      kind: "truthy-count",
      field: "is_superuser",
      label: t("system.user.stats.superuser"),
      note: t("system.user.stats.superuserNote"),
      tone: "warning",
    },
  ]),
);

const filterFields = computed<SchemaFilterField[]>(() =>
  userResource.value ? buildUserFilterFieldsFromResource(userResource.value) : buildFallbackUserFilterFields(),
);

const filteredUsers = computed(() => {
  let result = users.value;
  const kw = filters.keyword.trim().toLowerCase();
  if (kw) {
    result = result.filter(
      (u) =>
        u.username.toLowerCase().includes(kw) ||
        u.display_name.toLowerCase().includes(kw) ||
        (u.email ?? "").toLowerCase().includes(kw),
    );
  }
  if (filters.is_active !== "") {
    const active = filters.is_active === "true";
    result = result.filter((u) => u.is_active === active);
  }
  if (filters.is_superuser !== "") {
    const su = filters.is_superuser === "true";
    result = result.filter((u) => u.is_superuser === su);
  }
  return result;
});

const tableColumns = computed<SchemaTableColumn<SystemUser>[]>(() => [
  {
    key: "username",
    label: t("system.user.field.username"),
    kind: "meta",
    value: (item) => item.username,
    meta: (item) => item.display_name,
    width: "20%",
  },
  {
    key: "roles",
    label: t("system.user.field.roles"),
    value: (item) => item.roles.map((role) => role.name).join("、") || "-",
    width: "22%",
  },
  {
    key: "email",
    label: t("system.user.field.email"),
    value: (item) => item.email || "-",
  },
  {
    key: "is_active",
    label: t("system.user.field.status"),
    kind: "status",
    value: (item) => (item.is_active ? t("common.enabled") : t("common.disabled")),
    tone: (item) => (item.is_active ? "online" : "offline"),
    align: "center",
    width: "110px",
  },
  {
    key: "scope",
    label: t("system.user.field.scope"),
    kind: "tag",
    value: (item) => (item.is_superuser ? t("system.user.scopeFilter.superuser") : t("system.user.scopeFilter.standard")),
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
        visible: () => canUpdateUsers.value,
        onClick: (item) => openEditDialog(item),
      },
      {
        key: "delete",
        label: t("common.delete"),
        visible: (item) => canDeleteUsers.value && item.id !== authStore.currentUser?.id,
        onClick: (item) => void handleDeleteUser(item),
      },
    ],
  },
]);

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.user.formSection.basicTitle"),
    description: t("system.user.formSection.basicDescription"),
    fields: [
      {
        key: "username",
        label: t("system.user.field.username"),
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "display_name",
        label: t("system.user.field.displayName"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "email",
        label: t("system.user.field.email"),
        type: "email",
        disabled: submitting.value,
      },
      {
        key: "password",
        label: isEditing.value ? t("system.user.field.resetPassword") : t("system.user.field.password"),
        type: "password",
        disabled: submitting.value,
        requiredWhen: () => !isEditing.value,
        hint: t("system.user.hint.password"),
      },
    ],
  },
  {
    key: "authorization",
    title: t("system.user.formSection.authTitle"),
    description: t("system.user.formSection.authDescription"),
    fields: [
      {
        key: "role_ids",
        label: t("system.user.field.roles"),
        type: "select",
        multiple: true,
        size: 6,
        fullWidth: true,
        disabled: submitting.value,
        required: true,
        options: roleOptions.value,
        hint: t("system.user.hint.roles"),
      },
      {
        key: "is_active",
        label: t("system.user.field.isActive"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.user.hint.isActive"),
      },
      {
        key: "is_superuser",
        label: t("system.user.field.isSuperuser"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.user.hint.isSuperuser"),
      },
    ],
  },
]);

function createEmptyForm(): UserFormState {
  return {
    username: "",
    display_name: "",
    email: "",
    password: "",
    is_active: true,
    is_superuser: false,
    role_ids: [],
  };
}

function buildFallbackUserFilterFields(): SchemaFilterField[] {
  return [
    {
      key: "keyword",
      label: t("system.user.field.keyword"),
      placeholder: t("system.user.placeholder.keyword"),
    },
    {
      key: "is_active",
      label: t("system.user.field.status"),
      type: "select",
      options: [
        { label: t("system.user.status.all"), value: "" },
        { label: t("common.enabled"), value: "true" },
        { label: t("common.disabled"), value: "false" },
      ],
    },
    {
      key: "is_superuser",
      label: t("system.user.field.scope"),
      type: "select",
      options: [
        { label: t("system.user.scopeFilter.all"), value: "" },
        { label: t("system.user.scopeFilter.superuser"), value: "true" },
        { label: t("system.user.scopeFilter.standard"), value: "false" },
      ],
    },
  ];
}

function buildUserFilterFieldsFromResource(resource: AdminResourceMeta): SchemaFilterField[] {
  return buildResourceFilterFields(resource).map((field) => {
    if (field.key === "q") {
      return {
        ...field,
        key: "keyword",
        label: t("system.user.field.keyword"),
        placeholder: t("system.user.placeholder.keyword"),
      };
    }

    if (field.key === "is_active") {
      return {
        ...field,
        label: t("system.user.field.status"),
        options: [
          { label: t("system.user.status.all"), value: "" },
          { label: t("common.enabled"), value: "true" },
          { label: t("common.disabled"), value: "false" },
        ],
      };
    }

    if (field.key === "is_superuser") {
      return {
        ...field,
        label: t("system.user.field.scope"),
        options: [
          { label: t("system.user.scopeFilter.all"), value: "" },
          { label: t("system.user.scopeFilter.superuser"), value: "true" },
          { label: t("system.user.scopeFilter.standard"), value: "false" },
        ],
      };
    }

    return field;
  });
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openEditDialog(item: SystemUser) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeUserDialog() {
  fieldErrors.value = {};
  closeModal();
}

function resetUserForm() {
  fieldErrors.value = {};
  resetForm();
}

function handlePageSizeChange(value: number) {
  pageSize.value = value;
  page.value = 1;
}

function applyFilterState(next: Record<string, string>) {
  filters.keyword = next.keyword ?? "";
  filters.is_active = next.is_active ?? "";
  filters.is_superuser = next.is_superuser ?? "";
  page.value = 1;
}

function resetFilters() {
  filters.keyword = "";
  filters.is_active = "";
  filters.is_superuser = "";
  page.value = 1;
  void loadWorkspace();
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof UserFormState] !== next[key]);
  applyFormState(next as UserFormState);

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

  if (!form.username.trim()) {
    nextErrors.username = t("system.user.validation.usernameRequired");
  }

  if (!form.display_name.trim()) {
    nextErrors.display_name = t("system.user.validation.displayNameRequired");
  }

  if (form.email.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    nextErrors.email = t("system.user.validation.emailInvalid");
  }

  if (!isEditing.value && form.password.trim().length < 8) {
    nextErrors.password = t("system.user.validation.passwordMinCreate");
  }

  if (isEditing.value && form.password.trim() && form.password.trim().length < 8) {
    nextErrors.password = t("system.user.validation.passwordMinReset");
  }

  if (form.role_ids.length === 0) {
    nextErrors.role_ids = t("system.user.validation.rolesRequired");
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

async function refreshShellContext() {
  try {
    await authStore.fetchCurrentUser();
    await accessStore.refresh();
  } catch {
    // 保持 CRUD 主流程稳定，即使壳层上下文刷新偶发失败也不阻塞保存。
  }
}

async function handleDeleteUser(item: SystemUser) {
  if (!confirm(t("system.user.confirm.delete", { name: item.display_name }))) {
    return;
  }

  try {
    await deleteSystemUser(item.id);
    submitSuccess.value = t("system.user.success.delete", { name: item.display_name });
    await loadWorkspace();
    await refreshShellContext();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.user.deleteError");
  }
}

async function loadWorkspace() {
  await runLoad(async () => {
    const [userRows, roleRows] = await Promise.all([fetchSystemUsers(), fetchSystemRoles()]);
    users.value = userRows;
    roles.value = roleRows;
  }, t("system.user.loadError"));
}

async function loadUserResource() {
  await loadAdminResources(
    [{ model: "SystemUser", target: userResource }],
    {
      missing: "用户资源元数据未注册，页面已切换为兼容模式。",
      loadError: "用户资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

async function submitUser() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: () =>
      createSystemUser({
        username: form.username.trim(),
        display_name: form.display_name.trim(),
        email: toOptionalString(form.email),
        password: form.password.trim(),
        is_active: form.is_active,
        is_superuser: form.is_superuser,
        role_ids: form.role_ids,
      }),
    update: (userId) =>
      updateSystemUser(userId, {
        display_name: form.display_name.trim(),
        email: toOptionalString(form.email),
        password: toOptionalString(form.password.trim()),
        is_active: form.is_active,
        is_superuser: form.is_superuser,
        role_ids: form.role_ids,
      }),
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadWorkspace();
      if (isEditing.value) {
        await refreshShellContext();
      }
    },
    getSuccessMessage: (user, mode) => {
      const message =
        mode === "create"
          ? t("system.user.success.create", { name: user.display_name })
          : t("system.user.success.update", { name: user.display_name });

      if (mode === "create") {
        setShellFlashMessage(message);
      }

      return message;
    },
    errorMessage: t("system.user.saveError"),
  });
}

onMounted(() => {
  void Promise.all([loadUserResource(), loadWorkspace()]);
});
</script>

