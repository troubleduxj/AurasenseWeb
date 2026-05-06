<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.config.title')"
      :description="t('system.config.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t("common.loading") : t("common.refresh") }}
          </button>
          <button v-if="canCreateConfig" class="primary-button" type="button" @click="openCreateDialog">
            {{ t("system.config.create") }}
          </button>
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

    <section class="page-card config-workbench">
      <div class="config-workbench-head">
        <div class="config-workbench-copy">
          <span class="config-workbench-kicker">{{ t('system.config.workbench.kicker') }}</span>
          <h2>{{ t('system.config.workbench.title') }}</h2>
          <p>{{ t('system.config.workbench.lead') }}</p>
        </div>
        <div class="config-workbench-meta">
          <span class="config-workbench-count">{{ platformConfigEntries.length }} {{ t('system.config.workbench.countSuffix') }}</span>
          <button class="ghost-button" type="button" @click="focusPlatformConfigs">{{ t('system.config.workbench.locate') }}</button>
        </div>
      </div>

      <div class="config-workbench-tabs" role="tablist" :aria-label="t('system.config.workbench.tabAriaLabel')">
        <button
          v-for="tab in platformWorkbenchTabs"
          :key="tab.key"
          class="config-workbench-tab"
          :class="{ 'config-workbench-tab-active': activeWorkbenchTab === tab.key }"
          type="button"
          :aria-selected="String(activeWorkbenchTab === tab.key)"
          @click="activeWorkbenchTab = tab.key"
        >
          <strong>{{ tab.title }}</strong>
          <span>{{ tab.count }} {{ t('system.config.workbench.countSuffix') }}</span>
        </button>
      </div>

      <div class="config-workbench-grid">
        <article
          v-for="item in visibleWorkbenchCards"
          :key="item.key"
          class="config-workbench-card"
          :class="{ 'config-workbench-card-missing': !item.entry }"
        >
          <div class="config-workbench-card-head">
            <div class="config-workbench-card-copy">
              <strong>{{ item.title }}</strong>
              <p>{{ item.note }}</p>
            </div>
            <span class="config-workbench-card-state" :data-tone="item.entry?.enabled ? 'online' : 'offline'">
              {{ item.entry ? (item.entry.enabled ? t('common.enabled') : t('common.disabled')) : t('system.config.workbench.notCreated') }}
            </span>
          </div>

          <dl class="config-workbench-card-meta">
            <div>
              <dt>{{ t('system.config.field.key') }}</dt>
              <dd>{{ item.key }}</dd>
            </div>
            <div>
              <dt>{{ t('system.config.field.category') }}</dt>
              <dd>{{ item.category }}</dd>
            </div>
            <div>
              <dt>{{ t('system.config.field.sort') }}</dt>
              <dd>{{ item.entry?.sort ?? item.sort }}</dd>
            </div>
          </dl>

          <div class="config-workbench-card-preview">
            <code>{{ item.preview }}</code>
          </div>

          <div class="config-workbench-card-actions">
            <button
              v-if="item.entry && canUpdateConfig"
              class="ghost-button"
              type="button"
              @click="openEditDialog(item.entry)"
            >
              {{ t('system.config.action.editCurrent') }}
            </button>
            <button
              v-else-if="canCreateConfig"
              class="ghost-button"
              type="button"
              @click="openCreateDialogWithPreset(item.key)"
            >
              {{ t('system.config.action.create') }}
            </button>
            <button class="ghost-button" type="button" @click="applyPlatformFilter(item.key)">
              {{ t('system.config.action.viewInList') }}
            </button>
          </div>
        </article>
      </div>
    </section>

    <SchemaFilterBar
      ref="filterBarRef"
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
      :rows="configs"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.config.loading')"
      :empty-text="t('system.config.empty')"
      :row-key="(item) => item.id"
      headerless
    >
      <template #cell-key="{ row }">
        <code class="config-key-cell" :title="row.key">{{ row.key }}</code>
      </template>

      <template #cell-value="{ row }">
        <code class="config-value-cell" :title="formatValueTooltip(row)">
          {{ formatValue(row) }}
        </code>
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
      :eyebrow="t('system.config.eyebrow')"
      :create-title="t('system.config.createTitle')"
      :edit-title="t('system.config.editTitle')"
      :create-description="t('system.config.createDescription')"
      :edit-description="t('system.config.editDescription')"
      :create-submit-label="t('system.config.createSubmit')"
      :edit-submit-label="t('system.config.editSubmit')"
      :create-loading-label="t('system.config.createLoading')"
      :edit-loading-label="t('system.config.editLoading')"
      @update:model-value="updateFormModel"
      @submit="submitConfig"
      @reset="resetConfigForm"
      @close="closeConfigDialog"
    >
      <template #field-platformPreset="{ setValue }">
        <div class="config-platform-preset-field">
          <div class="config-platform-preset-head">
            <strong>{{ t('system.config.preset.head') }}</strong>
            <span>{{ t('system.config.preset.lead') }}</span>
          </div>
          <div class="config-platform-preset-list">
            <button
              v-for="preset in platformPresetCards"
              :key="preset.key"
              class="config-platform-preset-card"
              type="button"
              @click="applyPlatformPreset(preset.key, setValue)"
            >
              <strong>{{ preset.title }}</strong>
              <span>{{ preset.note }}</span>
            </button>
          </div>
        </div>
      </template>

      <template #field-valueStructured>
        <div class="config-structured-editor">
          <BaseBanner
            class="config-structured-banner"
            tone="info"
            :message="activePlatformSetting?.description || t('system.config.preset.fallbackNote')"
          />
          <div class="config-structured-toolbar">
            <button class="ghost-button" type="button" @click="formatConfigJson">{{ t('system.config.action.formatJson') }}</button>
            <button
              v-if="activePlatformSetting"
              class="ghost-button"
              type="button"
              @click="restorePlatformPreset(activePlatformSetting.key)"
            >
              {{ t('system.config.action.restoreDefault') }}
            </button>
          </div>
          <BaseInput
            variant="textarea"
            code-style
            :rows="14"
            :model-value="form.value"
            :invalid="Boolean(fieldErrors.value)"
            :placeholder="t('system.config.placeholder.json')"
            @update:model-value="updateFormModel({ ...form, value: $event })"
          />
          <div v-if="activePlatformSetting" class="config-structured-hint">
            <strong>{{ t('system.config.preset.currentLabel') }}</strong>{{ activePlatformSetting.title }}
            <span>{{ activePlatformSetting.note }}</span>
          </div>
        </div>
      </template>
    </SchemaCrudModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createSystemConfig,
  fetchSystemConfigs,
  updateSystemConfig,
  type SystemConfigEntry,
} from "@/api/system/operations";
import BaseBanner from "@/components/common/BaseBanner.vue";
import BaseInput from "@/components/common/BaseInput.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useCrudDialog } from "@/composables/useCrudDialog";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import {
  buildResourceFilterFields,
  buildResourceSummaryItems,
} from "@/features/admin/resourceAdapters";
import type { AdminResourceFieldMeta, AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { hasPermission } from "@/features/system/access";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";
import { toNumberInput, toOptionalString } from "@/utils/monitorForms";

const { t } = useI18n();

interface ConfigFormState {
  key: string;
  name: string;
  category: string;
  value: string;
  value_type: string;
  description: string;
  sort: string;
  enabled: boolean;
  is_system: boolean;
  is_secret: boolean;
}

interface ConfigFilterState {
  category: string;
  enabled: string;
  keyword: string;
}

interface PlatformSettingPreset {
  key: string;
  title: string;
  group: "branding" | "layout" | "navigation" | "page" | "table" | "filter";
  note: string;
  name: string;
  category: string;
  valueType: string;
  description: string;
  sort: string;
  value: string;
}

const platformSettingPresets: PlatformSettingPreset[] = [
  {
    key: "branding.settings",
    title: "Branding Config",
    group: "branding",
    note: "Control system name, login page subtitle, and brand identity copy.",
    name: "Branding Settings",
    category: "platform",
    valueType: "json",
    description: "Platform-level branding settings used by shell, login, and browser title surfaces.",
    sort: "70",
    value: JSON.stringify(
      {
        system_title: "AurasenseWeb",
        system_subtitle: "可复用平台与运维框架",
        logo_text: "ASW",
      },
      null,
      2,
    ),
  },
  {
    key: "page.settings",
    title: "Page Skeleton Config",
    group: "page",
    note: "Control header mode, description copy, and summary card visibility.",
    name: "Page Settings",
    category: "platform",
    valueType: "json",
    description: "Controls page header mode, summary card visibility, and shared page-shell behaviors.",
    sort: "80",
    value: JSON.stringify(
      {
        default: {
          header_mode: "default",
          show_summary_cards: true,
          show_page_description: true,
          toolbar_mode: "default",
        },
        pages: {
          "system.user": {
            header_mode: "hidden",
            show_summary_cards: false,
          },
          "system.role": {
            header_mode: "hidden",
            show_summary_cards: false,
          },
          "monitor.realtime": {
            header_mode: "default",
            show_summary_cards: true,
          },
        },
      },
      null,
      2,
    ),
  },
  {
    key: "table.settings",
    title: "Table Config",
    group: "table",
    note: "Control default page size, pagination interaction, and footer display.",
    name: "Table Settings",
    category: "platform",
    valueType: "json",
    description: "Controls shared table pagination and footer behavior across list pages.",
    sort: "90",
    value: JSON.stringify(
      {
        default: {
          page_size: 10,
          page_size_options: [10, 20, 50, 100],
          pagination_mode: "full",
          show_total: true,
          show_page_size_selector: true,
          show_quick_jumper: false,
        },
        pages: {
          "system.audit_log": {
            page_size: 20,
            show_quick_jumper: true,
          },
        },
      },
      null,
      2,
    ),
  },
  {
    key: "filter.settings",
    title: "Filter Bar Config",
    group: "filter",
    note: "Control primary condition count, advanced filter collapse, and action button style.",
    name: "Filter Settings",
    category: "platform",
    valueType: "json",
    description: "Controls shared filter bar visibility, advanced collapse, and action presentation.",
    sort: "100",
    value: JSON.stringify(
      {
        default: {
          initial_visible_count: 4,
          advanced_collapsed_default: true,
          collapsible: true,
          submit_button_icon_only: true,
          reset_button_icon_only: true,
        },
        pages: {
          "system.audit_log": {
            initial_visible_count: 5,
          },
        },
      },
      null,
      2,
    ),
  },
  {
    key: "layout.settings",
    title: "Shell Layout Config",
    group: "layout",
    note: "Control sidebar default collapse, page padding, and sticky header behavior.",
    name: "Layout Settings",
    category: "platform",
    valueType: "json",
    description: "Controls shell layout defaults such as sidebar collapse, sticky header, and page padding.",
    sort: "110",
    value: JSON.stringify(
      {
        sidebar_collapsed_default: false,
        header_sticky: true,
        page_padding: "normal",
      },
      null,
      2,
    ),
  },
  {
    key: "navigation.settings",
    title: "Navigation Config",
    group: "navigation",
    note: "Control group titles, menu icons, and sidebar state persistence.",
    name: "Navigation Settings",
    category: "platform",
    valueType: "json",
    description: "Controls grouped navigation, icon display, and sidebar state persistence in the shell.",
    sort: "120",
    value: JSON.stringify(
      {
        sidebar_mode: "grouped",
        show_group_title: true,
        show_item_icon: true,
        remember_sidebar_state: true,
      },
      null,
      2,
    ),
  },
];

type WorkbenchTabKey = PlatformSettingPreset["group"] | "all";

const configs = ref<SystemConfigEntry[]>([]);
const fieldErrors = ref<Record<string, string>>({});
const filterBarRef = ref<HTMLElement | null>(null);
const platformSettingsStore = usePlatformSettingsStore();
const showSummaryCards = useSummaryCardVisibility("system.config");
const activeWorkbenchTab = ref<WorkbenchTabKey>("all");
const configResource = ref<AdminResourceMeta | null>(null);
const {
  errorMessage: resourceRegistryError,
  loadResources: loadAdminResources,
} = useAdminResourceMetadata();

const filters = reactive<ConfigFilterState>({
  category: "",
  enabled: "",
  keyword: "",
});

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
} = useCrudDialog<SystemConfigEntry, ConfigFormState>({
  createEmptyForm,
  mapEntityToForm(item) {
    return {
      key: item.key,
      name: item.name,
      category: item.category,
      value: item.value,
      value_type: item.value_type,
      description: item.description ?? "",
      sort: String(item.sort),
      enabled: item.enabled,
      is_system: item.is_system,
      is_secret: item.is_secret,
    };
  },
});

const isEnabledFilter = computed<boolean | null>(() => {
  if (filters.enabled === "") {
    return null;
  }

  return filters.enabled === "true";
});

const categoryOptions = computed(() =>
  Array.from(new Set(configs.value.map((item) => item.category))).sort((left, right) =>
    left.localeCompare(right, "zh-CN"),
  ),
);
const canCreateConfig = computed(() => hasPermission("system:config:create"));
const canUpdateConfig = computed(() => hasPermission("system:config:update"));
const platformConfigEntries = computed(() => configs.value.filter((item) => item.category === "platform"));
const platformPresetCards = computed(() =>
  platformSettingPresets.map(({ key, title, note }) => ({
    key,
    title,
    note,
  })),
);
const activePlatformSetting = computed(() =>
  platformSettingPresets.find((item) => item.key === form.key.trim()),
);
const platformWorkbenchTabs = computed<
  Array<{ key: WorkbenchTabKey; title: string; count: number }>
>(() => {
  const tabs: Array<{ key: WorkbenchTabKey; title: string }> = [
    { key: "all", title: t("system.config.workbench.tabAll") },
    { key: "branding", title: t("system.config.workbench.tabBranding") },
    { key: "layout", title: t("system.config.workbench.tabLayout") },
    { key: "navigation", title: t("system.config.workbench.tabNavigation") },
    { key: "page", title: t("system.config.workbench.tabPage") },
    { key: "table", title: t("system.config.workbench.tabTable") },
    { key: "filter", title: t("system.config.workbench.tabFilter") },
  ];

  return tabs.map((tab) => ({
    ...tab,
    count:
      tab.key === "all"
        ? platformSettingPresets.length
        : platformSettingPresets.filter((item) => item.group === tab.key).length,
  }));
});
const visibleWorkbenchCards = computed(() =>
  platformSettingPresets
    .filter((item) => activeWorkbenchTab.value === "all" || item.group === activeWorkbenchTab.value)
    .map((item) => {
      const entry = configs.value.find((config) => config.key === item.key);
      const previewSource = entry?.value || item.value;
      const preview = previewSource.replace(/\s+/g, " ").trim();
      return {
        ...item,
        entry,
        preview: preview.length > 110 ? `${preview.slice(0, 110)}...` : preview,
      };
    }),
);
const summaryItems = computed(() =>
  buildResourceSummaryItems(configs.value, configs.value.length, [
    {
      kind: "total",
      label: t("system.config.stats.total"),
      note: t("system.config.stats.totalNote"),
      tone: "accent",
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: t("system.config.stats.enabled"),
      note: t("system.config.stats.enabledNote"),
    },
    {
      kind: "truthy-count",
      field: "is_secret",
      label: t("system.config.stats.secret"),
      note: t("system.config.stats.secretNote"),
      tone: "warning",
    },
  ]),
);

const filterFields = computed<SchemaFilterField[]>(() =>
  configResource.value
    ? buildConfigFilterFieldsFromResource(configResource.value)
    : buildFallbackFilterFields(),
);
const valueTypeOptions = computed(() => {
  const valueTypeField = getResourceField("value_type");
  if (valueTypeField?.choices?.length) {
    return valueTypeField.choices.map((choice) => ({
      label: String(choice.label),
      value: String(choice.value),
    }));
  }

  return [
    { label: t("system.config.valueType.string"), value: "string" },
    { label: t("system.config.valueType.number"), value: "number" },
    { label: t("system.config.valueType.boolean"), value: "boolean" },
    { label: "JSON", value: "json" },
  ];
});

const tableColumns = computed<SchemaTableColumn<SystemConfigEntry>[]>(() => [
  {
    key: "name",
    label: t("system.config.field.name"),
    kind: "meta",
    value: (item) => item.name,
    meta: (item) => item.description || t("common.noDescription"),
    width: "18%",
    cellClassName: "config-name-cell",
  },
  {
    key: "key",
    label: t("system.config.field.key"),
    value: (item) => item.key,
    strong: true,
    width: "16%",
    cellClassName: "config-key-column",
  },
  { key: "category", label: t("system.config.field.category"), value: (item) => item.category, width: "88px" },
  { key: "value", label: t("system.config.field.value"), width: "14%", cellClassName: "config-value-column" },
  { key: "value_type", label: t("system.config.field.valueType"), value: (item) => formatValueType(item.value_type), width: "84px" },
  {
    key: "enabled",
    label: t("system.config.field.enabled"),
    kind: "status",
    value: (item) => (item.enabled ? t("system.config.status.enabled") : t("system.config.status.disabled")),
    tone: (item) => (item.enabled ? "online" : "offline"),
    align: "center",
    width: "100px",
  },
  {
    key: "scope",
    label: t("system.config.field.scope"),
    kind: "tag",
    value: (item) => getScopeLabel(item),
    align: "center",
    width: "100px",
  },
  {
    key: "actions",
    label: t("system.config.field.actions"),
    kind: "actions",
    width: "120px",
    actions: [
      {
        key: "edit",
        label: t("common.edit"),
        visible: () => canUpdateConfig.value,
        onClick: (item) => openEditDialog(item),
      },
    ],
  },
]);

const formSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.config.formSection.basicTitle"),
    description: t("system.config.formSection.basicDescription"),
    fields: [
      {
        key: "platformPreset",
        label: t("system.config.field.platformPreset"),
        type: "custom",
        fullWidth: true,
        visibleWhen: () => !isEditing.value,
      },
      {
        key: "key",
        label: t("system.config.field.key"),
        disabled: isEditing.value || submitting.value,
        required: true,
      },
      {
        key: "name",
        label: t("system.config.field.name"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "category",
        label: t("system.config.field.category"),
        disabled: submitting.value,
        required: true,
      },
      {
        key: "value_type",
        label: t("system.config.field.valueType"),
        type: "select",
        disabled: submitting.value,
        options: valueTypeOptions.value,
      },
      {
        key: "sort",
        label: t("system.config.field.sort"),
        type: "number",
        disabled: submitting.value,
        min: 0,
        step: 1,
        required: true,
      },
    ],
  },
  {
    key: "value",
    title: t("system.config.formSection.valueTitle"),
    description: t("system.config.formSection.valueDescription"),
    fields: [
      {
        key: "value",
        label: t("system.config.field.value"),
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 5,
        required: true,
        variant: "code",
        visibleWhen: () => !activePlatformSetting.value,
      },
      {
        key: "valueStructured",
        label: t("system.config.field.valueStructured"),
        type: "custom",
        fullWidth: true,
        visibleWhen: () => Boolean(activePlatformSetting.value),
      },
      {
        key: "description",
        label: t("system.config.field.description"),
        type: "textarea",
        disabled: submitting.value,
        fullWidth: true,
        rows: 3,
      },
    ],
  },
  {
    key: "governance",
    title: t("system.config.formSection.governanceTitle"),
    description: t("system.config.formSection.governanceDescription"),
    fields: [
      {
        key: "enabled",
        label: t("system.config.field.enabled"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.config.hint.enabled"),
      },
      {
        key: "is_system",
        label: t("system.config.field.isSystem"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.config.hint.isSystem"),
      },
      {
        key: "is_secret",
        label: t("system.config.field.isSecret"),
        type: "checkbox",
        disabled: submitting.value,
        hint: t("system.config.hint.isSecret"),
      },
    ],
  },
]);

function createEmptyForm(): ConfigFormState {
  return {
    key: "",
    name: "",
    category: "general",
    value: "",
    value_type: "string",
    description: "",
    sort: "0",
    enabled: true,
    is_system: false,
    is_secret: false,
  };
}

function buildFallbackFilterFields(): SchemaFilterField[] {
  return [
    {
      key: "keyword",
      label: t("system.config.field.keyword"),
      placeholder: t("system.config.placeholder.keyword"),
    },
    {
      key: "category",
      label: t("system.config.field.category"),
      type: "select",
      options: [
        { label: t("common.all"), value: "" },
        ...categoryOptions.value.map((item) => ({ label: item, value: item })),
      ],
    },
    {
      key: "enabled",
      label: t("system.config.field.enabled"),
      type: "select",
      options: [
        { label: t("common.all"), value: "" },
        { label: t("system.config.status.enabled"), value: "true" },
        { label: t("system.config.status.disabled"), value: "false" },
      ],
    },
  ];
}

function buildConfigFilterFieldsFromResource(resource: AdminResourceMeta): SchemaFilterField[] {
  return buildResourceFilterFields(resource).map((field) => {
    if (field.key === "q") {
      return {
        ...field,
        key: "keyword",
        label: t("system.config.field.keyword"),
        placeholder: t("system.config.placeholder.keyword"),
      };
    }

    if (field.key === "category") {
      return {
        ...field,
        label: t("system.config.field.category"),
        options: [
          { label: t("common.all"), value: "" },
          ...categoryOptions.value.map((item) => ({ label: item, value: item })),
        ],
      };
    }

    if (field.key === "enabled") {
      return {
        ...field,
        label: t("system.config.field.enabled"),
        options: [
          { label: t("common.all"), value: "" },
          { label: t("system.config.status.enabled"), value: "true" },
          { label: t("system.config.status.disabled"), value: "false" },
        ],
      };
    }

    return field;
  });
}

function getResourceField(fieldName: string): AdminResourceFieldMeta | undefined {
  return configResource.value?.fields.find((field) => field.name === fieldName);
}

function openCreateDialog() {
  fieldErrors.value = {};
  startCreate();
}

function openCreateDialogWithPreset(key: string) {
  openCreateDialog();
  applyPlatformPreset(key, () => undefined);
}

function openEditDialog(item: SystemConfigEntry) {
  fieldErrors.value = {};
  startEdit(item);
}

function closeConfigDialog() {
  fieldErrors.value = {};
  closeModal();
}

function applyFilterState(next: Record<string, string>) {
  filters.category = next.category ?? "";
  filters.enabled = next.enabled ?? "";
  filters.keyword = next.keyword ?? "";
}

function updateFormModel(next: Record<string, unknown>) {
  const changedKeys = Object.keys(next).filter((key) => form[key as keyof ConfigFormState] !== next[key]);
  applyFormState(next as ConfigFormState);

  if (changedKeys.length === 0) {
    return;
  }

  const nextErrors = { ...fieldErrors.value };
  changedKeys.forEach((key) => {
    delete nextErrors[key];
  });
  fieldErrors.value = nextErrors;
}

function applyPlatformPreset(key: string, setValue: (value: unknown) => void) {
  const preset = platformSettingPresets.find((item) => item.key === key);
  if (!preset) {
    return;
  }

  applyFormState({
    ...form,
    key: preset.key,
    name: preset.name,
    category: preset.category,
    value: preset.value,
    value_type: preset.valueType,
    description: preset.description,
    sort: preset.sort,
    enabled: true,
    is_system: true,
    is_secret: false,
  });
  setValue(key);
  fieldErrors.value = {};
}

function applyPlatformFilter(key: string) {
  filters.category = "platform";
  filters.enabled = "";
  filters.keyword = key;
  void loadWorkspace();
}

function focusPlatformConfigs() {
  applyPlatformFilter("settings");
}

function restorePlatformPreset(key: string) {
  const preset = platformSettingPresets.find((item) => item.key === key);
  if (!preset) {
    return;
  }

  applyFormState({
    ...form,
    value: preset.value,
    description: preset.description,
    value_type: preset.valueType,
    category: preset.category,
    name: preset.name,
    is_system: true,
    is_secret: false,
  });
  delete fieldErrors.value.value;
}

function formatConfigJson() {
  if (!form.value.trim()) {
    return;
  }

  try {
    const parsed = JSON.parse(form.value);
    applyFormState({
      ...form,
      value: JSON.stringify(parsed, null, 2),
    });
    delete fieldErrors.value.value;
  } catch {
    fieldErrors.value = {
      ...fieldErrors.value,
      value: t("system.config.formatError"),
    };
  }
}

function resetFilters() {
  filters.category = "";
  filters.enabled = "";
  filters.keyword = "";
  void loadWorkspace();
}

function resetConfigForm() {
  fieldErrors.value = {};
  resetForm();
}

function getScopeLabel(item: SystemConfigEntry): string {
  if (item.is_secret) {
    return t("system.config.scope.secret");
  }

  if (item.is_system) {
    return t("system.config.scope.system");
  }

  return t("system.config.scope.custom");
}

function formatValueType(valueType: string): string {
  if (valueType === "string") {
    return t("system.config.valueType.string");
  }
  if (valueType === "number") {
    return t("system.config.valueType.number");
  }
  if (valueType === "boolean") {
    return t("system.config.valueType.boolean");
  }
  if (valueType === "json") {
    return "JSON";
  }

  return valueType;
}

function formatValue(item: SystemConfigEntry): string {
  if (item.is_secret) {
    return "********";
  }

  const compact = item.value.replace(/\s+/g, " ").trim();
  return compact.length > 48 ? `${compact.slice(0, 48)}...` : compact;
}

function formatValueTooltip(item: SystemConfigEntry): string {
  if (item.is_secret) {
    return "********";
  }

  return item.value.replace(/\s+/g, " ").trim();
}

function validateForm(): boolean {
  const nextErrors: Record<string, string> = {};

  if (!form.key.trim()) {
    nextErrors.key = t("system.config.validation.keyRequired");
  }
  if (!form.name.trim()) {
    nextErrors.name = t("system.config.validation.nameRequired");
  }
  if (!form.category.trim()) {
    nextErrors.category = t("system.config.validation.categoryRequired");
  }
  if (!form.value.trim()) {
    nextErrors.value = t("system.config.validation.valueRequired");
  }
  if (!form.sort.trim()) {
    nextErrors.sort = t("system.config.validation.sortRequired");
  }
  if ((form.value_type === "json" || activePlatformSetting.value) && form.value.trim()) {
    try {
      JSON.parse(form.value);
    } catch {
      nextErrors.value = t("system.config.validation.jsonInvalid");
    }
  }

  fieldErrors.value = nextErrors;
  return Object.keys(nextErrors).length === 0;
}

function isMaskedSecretPlaceholder(value: string): boolean {
  return value === "******" || value === "********";
}

function buildUpdatePayload() {
  const payload: Parameters<typeof updateSystemConfig>[1] = {
    name: form.name.trim(),
    category: form.category.trim(),
    value: form.value,
    value_type: form.value_type,
    description: toOptionalString(form.description),
    sort: toNumberInput(form.sort),
    enabled: form.enabled,
    is_system: form.is_system,
    is_secret: form.is_secret,
  };

  if (form.is_secret && isMaskedSecretPlaceholder(form.value)) {
    delete payload.value;
  }

  return payload;
}

async function loadWorkspace() {
  await runLoad(async () => {
    configs.value = await fetchSystemConfigs({
      category: filters.category || undefined,
      enabled: isEnabledFilter.value,
      keyword: filters.keyword.trim() || undefined,
    });
  }, t("system.config.loadError"));
}

async function submitConfig() {
  if (!validateForm()) {
    return;
  }

  await runSubmit({
    create: () =>
      createSystemConfig({
        key: form.key.trim(),
        name: form.name.trim(),
        category: form.category.trim(),
        value: form.value,
        value_type: form.value_type,
        description: toOptionalString(form.description),
        sort: toNumberInput(form.sort),
        enabled: form.enabled,
        is_system: form.is_system,
        is_secret: form.is_secret,
      }),
    update: (configId) =>
      updateSystemConfig(configId, buildUpdatePayload()),
    onSuccess: async () => {
      fieldErrors.value = {};
      await loadWorkspace();
      await platformSettingsStore.loadSettings();
    },
    getSuccessMessage: (entry, mode) =>
      mode === "create"
        ? t("system.config.success.create", { key: entry.key })
        : t("system.config.success.update", { key: entry.key }),
    errorMessage: t("system.config.saveError"),
  });
}

async function loadConfigResource() {
  await loadAdminResources(
    [{ model: "SystemConfigEntry", target: configResource }],
    {
      missing: "配置资源元数据未注册，页面已切换为兼容模式。",
      loadError: "配置资源元数据加载失败，页面已切换为兼容模式。",
    },
  );
}

onMounted(() => {
  void Promise.all([loadConfigResource(), loadWorkspace()]);
});
</script>

