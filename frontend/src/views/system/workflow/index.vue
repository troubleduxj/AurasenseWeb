<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.workflow.title')"
      :description="t('system.workflow.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton variant="ghost" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t("common.loading") : t("common.refresh") }}
          </BaseButton>
          <BaseButton v-if="canCreateDefinition" variant="primary" @click="openCreateDefinition">
            {{ t("system.workflow.action.createDefinition") }}
          </BaseButton>
          <BaseButton v-if="canCreateDefinition" variant="secondary" @click="openCreateInstance">
            {{ t("system.workflow.action.createInstance") }}
          </BaseButton>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard :label="t('system.workflow.stats.definitions')" :value="definitions.length" note="" tone="accent" />
      <MonitorStatCard :label="t('system.workflow.stats.enabledDefinitions')" :value="enabledDefinitionCount" note="" />
      <MonitorStatCard :label="t('system.workflow.stats.instances')" :value="instances.length" note="" />
      <MonitorStatCard :label="t('system.workflow.stats.activeInstances')" :value="activeInstanceCount" note="" tone="warning" />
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

    <BaseCard class="page-card workflow-section-card">
      <BaseSectionHeader
        :title="t('system.workflow.definitionSectionTitle')"
        :description="t('system.workflow.definitionSectionDescription')"
      />
      <SchemaListSection
        :columns="definitionColumns"
        :rows="filteredDefinitions"
        :loading="loading"
        :error-message="errorMessage"
        :loading-text="t('system.workflow.loading')"
        :empty-text="t('system.workflow.emptyDefinition')"
        :row-key="(item) => item.id"
        headerless
      />
    </BaseCard>

    <BaseCard class="page-card workflow-section-card">
      <BaseSectionHeader
        :title="t('system.workflow.instanceSectionTitle')"
        :description="t('system.workflow.instanceSectionDescription')"
      />
      <SchemaListSection
        :columns="instanceColumns"
        :rows="filteredInstances"
        :loading="loading"
        :error-message="errorMessage"
        :loading-text="t('system.workflow.loading')"
        :empty-text="t('system.workflow.emptyInstance')"
        :row-key="(item) => item.id"
        paginated
        :page="page"
        :page-size="pageSize"
        :page-size-options="[10, 20, 50]"
        @update:page="page = $event"
        @update:page-size="handlePageSizeChange"
        headerless
      />
    </BaseCard>

    <SchemaCrudModal
      :open="definitionModalOpen"
      :loading="submittingDefinition"
      :is-editing="Boolean(editingDefinition)"
      :model-value="definitionForm"
      :sections="definitionSections"
      :errors="definitionFieldErrors"
      :error-message="definitionSubmitError"
      :eyebrow="t('system.workflow.eyebrow')"
      :create-title="t('system.workflow.action.createDefinition')"
      :edit-title="t('system.workflow.action.editDefinition')"
      :create-description="t('system.workflow.createDefinitionDescription')"
      :edit-description="t('system.workflow.editDefinitionDescription')"
      :create-submit-label="t('system.workflow.action.saveDefinition')"
      :edit-submit-label="t('system.workflow.action.saveDefinition')"
      :create-loading-label="t('common.creating')"
      :edit-loading-label="t('common.savingChanges')"
      width="wide"
      @update:model-value="updateDefinitionForm"
      @submit="submitDefinition"
      @reset="resetDefinitionForm"
      @close="closeDefinitionModal"
    >
      <template #field-states="{ setValue }">
        <div class="workflow-editor">
          <div class="workflow-editor-toolbar">
            <BaseInput
              :model-value="stateDraft"
              :placeholder="t('system.workflow.placeholder.state')"
              @update:model-value="stateDraft = $event"
            />
            <BaseButton variant="secondary" @click="appendState(setValue)">
              {{ t("system.workflow.action.addState") }}
            </BaseButton>
          </div>
          <div class="workflow-chip-list">
            <button
              v-for="state in stateList"
              :key="state"
              class="workflow-chip"
              type="button"
              @click="removeState(state, setValue)"
            >
              <span>{{ state }}</span>
              <span aria-hidden="true">×</span>
            </button>
          </div>
        </div>
      </template>

      <template #field-transitions="{ setValue }">
        <div class="workflow-editor workflow-transition-editor">
          <div class="workflow-editor-toolbar">
            <BaseButton variant="secondary" @click="appendTransition(setValue)">
              {{ t("system.workflow.action.addTransition") }}
            </BaseButton>
          </div>
          <div v-if="transitionList.length" class="workflow-transition-list">
            <div v-for="(transition, index) in transitionList" :key="transition.uid" class="workflow-transition-card">
              <div class="workflow-transition-grid">
                <label class="workflow-inline-field">
                  <span>{{ t("system.workflow.field.fromState") }}</span>
                  <BaseSelect
                    :model-value="transition.from_state"
                    :options="stateOptions"
                    @update:model-value="updateTransition(index, 'from_state', String($event), setValue)"
                  />
                </label>
                <label class="workflow-inline-field">
                  <span>{{ t("system.workflow.field.toState") }}</span>
                  <BaseSelect
                    :model-value="transition.to_state"
                    :options="stateOptions"
                    @update:model-value="updateTransition(index, 'to_state', String($event), setValue)"
                  />
                </label>
                <label class="workflow-inline-field">
                  <span>{{ t("system.workflow.field.trigger") }}</span>
                  <BaseInput
                    :model-value="transition.trigger"
                    :placeholder="t('system.workflow.placeholder.trigger')"
                    @update:model-value="updateTransition(index, 'trigger', $event, setValue)"
                  />
                </label>
                <label class="workflow-inline-field workflow-inline-field-wide">
                  <span>{{ t("system.workflow.field.permissions") }}</span>
                  <BaseInput
                    :model-value="transition.permissionsText"
                    :placeholder="t('system.workflow.placeholder.permissions')"
                    @update:model-value="updateTransition(index, 'permissionsText', $event, setValue)"
                  />
                </label>
              </div>
              <div class="workflow-transition-actions">
                <BaseButton variant="danger" @click="removeTransition(index, setValue)">
                  {{ t("common.delete") }}
                </BaseButton>
              </div>
            </div>
          </div>
          <BaseEmptyState
            v-else
            tone="muted"
            :message="t('system.workflow.emptyTransitionEditor')"
          />
        </div>
      </template>
    </SchemaCrudModal>

    <SchemaCrudModal
      :open="instanceModalOpen"
      :loading="submittingInstance"
      :is-editing="false"
      :model-value="instanceForm"
      :sections="instanceSections"
      :errors="instanceFieldErrors"
      :error-message="instanceSubmitError"
      :eyebrow="t('system.workflow.instanceEyebrow')"
      :create-title="t('system.workflow.action.createInstance')"
      :edit-title="t('system.workflow.action.createInstance')"
      :create-description="t('system.workflow.createInstanceDescription')"
      :edit-description="t('system.workflow.createInstanceDescription')"
      :create-submit-label="t('system.workflow.action.saveInstance')"
      :edit-submit-label="t('system.workflow.action.saveInstance')"
      width="wide"
      @update:model-value="updateInstanceForm"
      @submit="submitInstance"
      @reset="resetInstanceForm"
      @close="closeInstanceModal"
    />

    <BaseModalShell
      :open="transitionModalOpen"
      :title="t('system.workflow.transitionTitle')"
      :description="selectedInstance ? `${selectedInstance.entity_type} / ${selectedInstance.entity_id}` : ''"
      width="default"
      @close="closeTransitionModal"
    >
      <div class="workflow-transition-modal">
        <BaseBanner v-if="transitionSubmitError" tone="danger" :message="transitionSubmitError" />
        <BaseFieldShell :label="t('system.workflow.field.trigger')">
          <BaseSelect
            :model-value="transitionForm.trigger"
            :options="availableTransitionOptions"
            @update:model-value="transitionForm.trigger = String($event)"
          />
        </BaseFieldShell>
        <BaseFieldShell :label="t('system.workflow.field.reason')">
          <BaseInput
            variant="textarea"
            :rows="3"
            :model-value="transitionForm.reason"
            :placeholder="t('system.workflow.placeholder.reason')"
            @update:model-value="transitionForm.reason = $event"
          />
        </BaseFieldShell>
        <div class="workflow-transition-actions">
          <BaseButton variant="ghost" @click="closeTransitionModal">
            {{ t("common.close") }}
          </BaseButton>
          <BaseButton
            variant="primary"
            :disabled="!transitionForm.trigger || submittingTransition"
            :loading="submittingTransition"
            @click="submitTransition"
          >
            {{ t("system.workflow.action.executeTransition") }}
          </BaseButton>
        </div>
      </div>
    </BaseModalShell>

    <SchemaDetailModal
      :open="detailOpen"
      :eyebrow="t('system.workflow.instanceEyebrow')"
      :title="detailTitle"
      :description="detailDescription"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      :timelines="detailTimelineItems"
      :timeline-title="t('system.workflow.historyTitle')"
      :error-message="detailErrorMessage"
      :loading-message="detailLoadingMessage"
      @close="closeDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton
            v-if="canTransition && selectedInstance"
            variant="primary"
            @click="openTransitionModal(selectedInstance)"
          >
            {{ t("system.workflow.action.transition") }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  createWorkflowDefinition,
  createWorkflowInstance,
  deleteWorkflowDefinition,
  fetchWorkflowAvailableTransitions,
  fetchWorkflowDefinitions,
  fetchWorkflowHistory,
  fetchWorkflowInstances,
  transitionWorkflowInstance,
  updateWorkflowDefinition,
  type WorkflowAvailableTransition,
  type WorkflowDefinition,
  type WorkflowDefinitionPayload,
  type WorkflowHistoryRecord,
  type WorkflowInstance,
  type WorkflowTransitionRule,
} from "@/api/system/workflows";
import BaseBanner from "@/components/common/BaseBanner.vue";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseCard from "@/components/common/BaseCard.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BaseFieldShell from "@/components/common/BaseFieldShell.vue";
import BaseInput from "@/components/common/BaseInput.vue";
import BaseModalShell from "@/components/common/BaseModalShell.vue";
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";
import BaseSelect from "@/components/common/BaseSelect.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type {
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineItem,
} from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import { hasPermission } from "@/features/system/access";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";

interface WorkflowFilterState {
  entityType: string;
  keyword: string;
  enabled: string;
}

interface DefinitionFormState {
  name: string;
  description: string;
  entity_type: string;
  default_state: string;
  enabled: boolean;
  states: string[];
  transitions: TransitionEditorState[];
}

interface TransitionEditorState {
  uid: string;
  from_state: string;
  to_state: string;
  trigger: string;
  permissionsText: string;
}

interface InstanceFormState {
  entity_type: string;
  entity_id: string;
  initial_state: string;
  context_text: string;
}

const { t } = useI18n();

const loading = ref(true);
const submittingDefinition = ref(false);
const submittingInstance = ref(false);
const submittingTransition = ref(false);
const errorMessage = ref("");
const submitSuccess = ref("");
const definitionSubmitError = ref("");
const instanceSubmitError = ref("");
const transitionSubmitError = ref("");
const detailErrorMessage = ref("");
const detailLoadingMessage = ref("");
const definitions = ref<WorkflowDefinition[]>([]);
const instances = ref<WorkflowInstance[]>([]);
const selectedInstance = ref<WorkflowInstance | null>(null);
const selectedDefinition = ref<WorkflowDefinition | null>(null);
const availableTransitions = ref<WorkflowAvailableTransition[]>([]);
const historyRecords = ref<WorkflowHistoryRecord[]>([]);
const definitionModalOpen = ref(false);
const instanceModalOpen = ref(false);
const transitionModalOpen = ref(false);
const detailOpen = ref(false);
const editingDefinition = ref<WorkflowDefinition | null>(null);
const stateDraft = ref("");
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("system.workflow");

const definitionFieldErrors = ref<Record<string, string>>({});
const instanceFieldErrors = ref<Record<string, string>>({});

const filters = reactive<WorkflowFilterState>({
  entityType: "",
  keyword: "",
  enabled: "",
});

const definitionForm = ref<DefinitionFormState>(createEmptyDefinitionForm());
const instanceForm = ref<InstanceFormState>(createEmptyInstanceForm());
const transitionForm = reactive({
  trigger: "",
  reason: "",
});

const canCreateDefinition = computed(() => hasPermission("system:workflow:create"));
const canUpdateDefinition = computed(() => hasPermission("system:workflow:update"));
const canDeleteDefinition = computed(() => hasPermission("system:workflow:delete"));
const canTransition = computed(() => hasPermission("system:workflow:transition"));

const enabledDefinitionCount = computed(() => definitions.value.filter((item) => item.enabled).length);
const activeInstanceCount = computed(() => instances.value.filter((item) => !item.completed_at).length);

const entityTypeOptions = computed(() => {
  const values = new Set<string>();
  definitions.value.forEach((item) => values.add(item.entity_type));
  instances.value.forEach((item) => values.add(item.entity_type));
  return [
    { label: t("common.all"), value: "" },
    ...Array.from(values).sort().map((value) => ({ label: value, value })),
  ];
});

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "entityType",
    label: t("system.workflow.field.entityType"),
    type: "select",
    options: entityTypeOptions.value,
  },
  {
    key: "enabled",
    label: t("system.workflow.field.enabled"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("common.enabled"), value: "true" },
      { label: t("common.disabled"), value: "false" },
    ],
  },
  {
    key: "keyword",
    label: t("common.search"),
    placeholder: t("system.workflow.placeholder.keyword"),
  },
]);

const stateList = computed(() => definitionForm.value.states);
const stateOptions = computed(() =>
  stateList.value.map((state) => ({
    label: state,
    value: state,
  })),
);
const transitionList = computed(() => definitionForm.value.transitions);

const filteredDefinitions = computed(() => {
  return definitions.value.filter((item) => {
    if (filters.entityType && item.entity_type !== filters.entityType) return false;
    if (filters.enabled === "true" && !item.enabled) return false;
    if (filters.enabled === "false" && item.enabled) return false;
    if (!filters.keyword) return true;
    const keyword = filters.keyword.toLowerCase();
    return [item.name, item.entity_type, item.description || ""].some((value) =>
      value.toLowerCase().includes(keyword),
    );
  });
});

const filteredInstances = computed(() => {
  return instances.value.filter((item) => {
    if (filters.entityType && item.entity_type !== filters.entityType) return false;
    if (!filters.keyword) return true;
    const keyword = filters.keyword.toLowerCase();
    return [item.entity_type, item.entity_id, item.current_state].some((value) =>
      value.toLowerCase().includes(keyword),
    );
  });
});

const definitionColumns = computed<SchemaTableColumn<WorkflowDefinition>[]>(() => [
  {
    key: "name",
    label: t("system.workflow.field.name"),
    kind: "meta",
    width: "24%",
    value: (row) => row.name,
    meta: (row) => row.description || row.entity_type,
    strong: true,
  },
  {
    key: "entity_type",
    label: t("system.workflow.field.entityType"),
    width: "160px",
  },
  {
    key: "default_state",
    label: t("system.workflow.field.defaultState"),
    width: "140px",
  },
  {
    key: "states",
    label: t("system.workflow.field.states"),
    width: "120px",
    value: (row) => row.states.length,
  },
  {
    key: "transitions",
    label: t("system.workflow.field.transitions"),
    width: "120px",
    value: (row) => row.transitions.length,
  },
  {
    key: "enabled",
    label: t("system.workflow.field.enabled"),
    kind: "status",
    width: "120px",
    value: (row) => (row.enabled ? t("common.enabled") : t("common.disabled")),
    tone: (row) => (row.enabled ? "online" : "offline"),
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
        visible: () => canUpdateDefinition.value,
        onClick: (row) => openEditDefinition(row),
      },
      {
        key: "delete",
        label: t("common.delete"),
        buttonType: "danger",
        visible: () => canDeleteDefinition.value,
        onClick: (row) => void handleDeleteDefinition(row),
      },
    ],
  },
]);

const instanceColumns = computed<SchemaTableColumn<WorkflowInstance>[]>(() => [
  {
    key: "entity_id",
    label: t("system.workflow.field.entityId"),
    kind: "meta",
    width: "22%",
    value: (row) => row.entity_id,
    meta: (row) => row.entity_type,
    strong: true,
  },
  {
    key: "current_state",
    label: t("system.workflow.field.currentState"),
    kind: "tag",
    width: "140px",
    value: (row) => row.current_state,
  },
  {
    key: "started_at",
    label: t("system.workflow.field.startedAt"),
    width: "170px",
    value: (row) => formatDateTime(row.started_at),
  },
  {
    key: "updated_at",
    label: t("system.workflow.field.updatedAt"),
    width: "170px",
    value: (row) => formatDateTime(row.updated_at),
  },
  {
    key: "completed_at",
    label: t("system.workflow.field.completedAt"),
    width: "170px",
    value: (row) => (row.completed_at ? formatDateTime(row.completed_at) : t("system.workflow.status.active")),
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "220px",
    actions: [
      {
        key: "detail",
        label: t("common.detail"),
        onClick: (row) => void openDetail(row),
      },
      {
        key: "transition",
        label: t("system.workflow.action.transition"),
        buttonType: "primary",
        visible: () => canTransition.value,
        onClick: (row) => void openTransitionModal(row),
      },
    ],
  },
]);

const definitionSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.workflow.formSection.basicTitle"),
    description: t("system.workflow.formSection.basicDescription"),
    fields: [
      {
        key: "name",
        label: t("system.workflow.field.name"),
        required: true,
      },
      {
        key: "entity_type",
        label: t("system.workflow.field.entityType"),
        required: true,
        disabled: Boolean(editingDefinition.value),
      },
      {
        key: "default_state",
        label: t("system.workflow.field.defaultState"),
        type: "select",
        options: stateOptions.value,
        required: true,
      },
      {
        key: "enabled",
        label: t("system.workflow.field.enabled"),
        type: "checkbox",
      },
      {
        key: "description",
        label: t("system.workflow.field.description"),
        type: "textarea",
        rows: 3,
        fullWidth: true,
      },
    ],
  },
  {
    key: "states",
    title: t("system.workflow.formSection.stateTitle"),
    description: t("system.workflow.formSection.stateDescription"),
    fields: [
      {
        key: "states",
        label: t("system.workflow.field.states"),
        type: "custom",
        fullWidth: true,
      },
    ],
  },
  {
    key: "transitions",
    title: t("system.workflow.formSection.transitionTitle"),
    description: t("system.workflow.formSection.transitionDescription"),
    fields: [
      {
        key: "transitions",
        label: t("system.workflow.field.transitions"),
        type: "custom",
        fullWidth: true,
      },
    ],
  },
]);

const definitionEntityTypeOptions = computed(() =>
  definitions.value.map((item) => ({ label: item.entity_type, value: item.entity_type })),
);

const instanceSections = computed<SchemaFormSection[]>(() => [
  {
    key: "instance",
    title: t("system.workflow.formSection.instanceTitle"),
    description: t("system.workflow.formSection.instanceDescription"),
    fields: [
      {
        key: "entity_type",
        label: t("system.workflow.field.entityType"),
        type: "select",
        options: definitionEntityTypeOptions.value,
        required: true,
      },
      {
        key: "entity_id",
        label: t("system.workflow.field.entityId"),
        required: true,
      },
      {
        key: "initial_state",
        label: t("system.workflow.field.initialState"),
        type: "select",
        options: initialStateOptions.value,
      },
      {
        key: "context_text",
        label: t("system.workflow.field.context"),
        type: "textarea",
        rows: 6,
        fullWidth: true,
        variant: "code",
        placeholder: '{"source":"manual"}',
      },
    ],
  },
]);

const initialStateOptions = computed(() => {
  const definition = definitions.value.find((item) => item.entity_type === instanceForm.value.entity_type);
  if (!definition) return [];
  return [
    { label: t("system.workflow.placeholder.useDefaultState"), value: "" },
    ...definition.states.map((state) => ({ label: state, value: state })),
  ];
});

const availableTransitionOptions = computed(() =>
  availableTransitions.value.map((item) => ({
    label: `${item.trigger} (${item.from_state} → ${item.to_state})`,
    value: item.trigger,
  })),
);

const detailTitle = computed(() =>
  selectedInstance.value ? `${selectedInstance.value.entity_type} / ${selectedInstance.value.entity_id}` : "",
);
const detailDescription = computed(() =>
  selectedDefinition.value?.name || t("system.workflow.instanceSectionDescription"),
);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!selectedInstance.value) return [];
  return [
    { key: "entity_type", label: t("system.workflow.field.entityType"), value: selectedInstance.value.entity_type },
    { key: "entity_id", label: t("system.workflow.field.entityId"), value: selectedInstance.value.entity_id },
    { key: "current_state", label: t("system.workflow.field.currentState"), value: selectedInstance.value.current_state },
    { key: "started_at", label: t("system.workflow.field.startedAt"), value: formatDateTime(selectedInstance.value.started_at) },
    { key: "updated_at", label: t("system.workflow.field.updatedAt"), value: formatDateTime(selectedInstance.value.updated_at) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!selectedInstance.value) return [];
  return [
    {
      key: "context",
      title: t("system.workflow.field.context"),
      fields: [
        {
          key: "context",
          label: t("system.workflow.field.context"),
          value: formatContext(selectedInstance.value.context),
        },
      ],
    },
    {
      key: "available",
      title: t("system.workflow.availableTransitionTitle"),
      fields: availableTransitions.value.length
        ? availableTransitions.value.map((item, index) => ({
            key: `transition-${index}`,
            label: item.trigger,
            value: `${item.from_state} → ${item.to_state}${item.permissions.length ? ` | ${item.permissions.join(", ")}` : ""}`,
          }))
        : [
            {
              key: "none",
              label: t("system.workflow.availableTransitionTitle"),
              value: t("system.workflow.emptyAvailableTransitions"),
            },
          ],
    },
  ];
});

const detailTimelineItems = computed<SchemaDetailTimelineItem[]>(() =>
  historyRecords.value.map((item) => ({
    key: item.id,
    title: `${item.from_state} → ${item.to_state}`,
    description: [item.trigger, item.reason, item.actor_username].filter(Boolean).join(" · "),
    timestamp: formatDateTime(item.created_at),
  })),
);

function createEmptyDefinitionForm(): DefinitionFormState {
  return {
    name: "",
    description: "",
    entity_type: "",
    default_state: "",
    enabled: true,
    states: [],
    transitions: [],
  };
}

function createEmptyInstanceForm(): InstanceFormState {
  return {
    entity_type: "",
    entity_id: "",
    initial_state: "",
    context_text: "{\n  \n}",
  };
}

function createTransitionEditorState(rule?: WorkflowTransitionRule): TransitionEditorState {
  return {
    uid: `${Date.now()}-${Math.random().toString(16).slice(2)}`,
    from_state: rule?.from_state ?? "",
    to_state: rule?.to_state ?? "",
    trigger: rule?.trigger ?? "",
    permissionsText: rule?.permissions.join(", ") ?? "",
  };
}

function updateDefinitionForm(value: Record<string, unknown>) {
  definitionForm.value = {
    ...definitionForm.value,
    name: String(value.name ?? ""),
    description: String(value.description ?? ""),
    entity_type: String(value.entity_type ?? ""),
    default_state: String(value.default_state ?? ""),
    enabled: Boolean(value.enabled),
    states: Array.isArray(value.states) ? value.states.map((item) => String(item)) : definitionForm.value.states,
    transitions: Array.isArray(value.transitions)
      ? (value.transitions as TransitionEditorState[])
      : definitionForm.value.transitions,
  };
}

function updateInstanceForm(value: Record<string, unknown>) {
  instanceForm.value = {
    entity_type: String(value.entity_type ?? ""),
    entity_id: String(value.entity_id ?? ""),
    initial_state: String(value.initial_state ?? ""),
    context_text: String(value.context_text ?? ""),
  };
}

function applyFilterState(value: Record<string, unknown>) {
  filters.entityType = String(value.entityType ?? "");
  filters.keyword = String(value.keyword ?? "");
  filters.enabled = String(value.enabled ?? "");
}

function resetFilters() {
  filters.entityType = "";
  filters.keyword = "";
  filters.enabled = "";
  void loadWorkspace();
}

function handlePageSizeChange(size: number) {
  pageSize.value = size;
  page.value = 1;
}

function resetDefinitionForm() {
  definitionForm.value = createEmptyDefinitionForm();
  definitionFieldErrors.value = {};
  definitionSubmitError.value = "";
  stateDraft.value = "";
}

function closeDefinitionModal() {
  definitionModalOpen.value = false;
  editingDefinition.value = null;
  resetDefinitionForm();
}

function openCreateDefinition() {
  editingDefinition.value = null;
  resetDefinitionForm();
  definitionModalOpen.value = true;
}

function openEditDefinition(item: WorkflowDefinition) {
  editingDefinition.value = item;
  definitionForm.value = {
    name: item.name,
    description: item.description ?? "",
    entity_type: item.entity_type,
    default_state: item.default_state,
    enabled: item.enabled,
    states: [...item.states],
    transitions: item.transitions.map((rule) => createTransitionEditorState(rule)),
  };
  definitionFieldErrors.value = {};
  definitionSubmitError.value = "";
  definitionModalOpen.value = true;
}

function appendState(setValue: (value: unknown) => void) {
  const next = stateDraft.value.trim();
  if (!next || stateList.value.includes(next)) return;
  const nextStates = [...stateList.value, next];
  definitionForm.value.states = nextStates;
  if (!definitionForm.value.default_state) {
    definitionForm.value.default_state = next;
  }
  setValue(nextStates);
  stateDraft.value = "";
}

function removeState(state: string, setValue: (value: unknown) => void) {
  const nextStates = stateList.value.filter((item) => item !== state);
  definitionForm.value.states = nextStates;
  if (definitionForm.value.default_state === state) {
    definitionForm.value.default_state = nextStates[0] ?? "";
  }
  definitionForm.value.transitions = definitionForm.value.transitions.filter(
    (item) => item.from_state !== state && item.to_state !== state,
  );
  setValue(nextStates);
}

function appendTransition(setValue: (value: unknown) => void) {
  const nextTransitions = [...transitionList.value, createTransitionEditorState()];
  definitionForm.value.transitions = nextTransitions;
  setValue(nextTransitions);
}

function removeTransition(index: number, setValue: (value: unknown) => void) {
  const nextTransitions = transitionList.value.filter((_, current) => current !== index);
  definitionForm.value.transitions = nextTransitions;
  setValue(nextTransitions);
}

function updateTransition(
  index: number,
  key: keyof TransitionEditorState,
  value: string,
  setValue: (value: unknown) => void,
) {
  const nextTransitions = transitionList.value.map((item, currentIndex) =>
    currentIndex === index ? { ...item, [key]: value } : item,
  );
  definitionForm.value.transitions = nextTransitions;
  setValue(nextTransitions);
}

function validateDefinitionForm(): boolean {
  const errors: Record<string, string> = {};
  if (!definitionForm.value.name.trim()) {
    errors.name = t("system.workflow.validation.required");
  }
  if (!definitionForm.value.entity_type.trim()) {
    errors.entity_type = t("system.workflow.validation.required");
  }
  if (!definitionForm.value.states.length) {
    errors.states = t("system.workflow.validation.statesRequired");
  }
  if (!definitionForm.value.default_state.trim()) {
    errors.default_state = t("system.workflow.validation.defaultStateRequired");
  }
  if (
    definitionForm.value.default_state &&
    !definitionForm.value.states.includes(definitionForm.value.default_state)
  ) {
    errors.default_state = t("system.workflow.validation.defaultStateInvalid");
  }

  definitionForm.value.transitions.forEach((item, index) => {
    if (!item.from_state || !item.to_state || !item.trigger.trim()) {
      errors[`transitions.${index}`] = t("system.workflow.validation.transitionRequired");
    }
  });

  definitionFieldErrors.value = errors;
  return Object.keys(errors).length === 0;
}

function normalizeTransitionRules(): WorkflowTransitionRule[] {
  return definitionForm.value.transitions.map((item) => ({
    from_state: item.from_state,
    to_state: item.to_state,
    trigger: item.trigger.trim(),
    permissions: item.permissionsText
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean),
    guard_expression: null,
  }));
}

async function submitDefinition() {
  definitionSubmitError.value = "";
  submitSuccess.value = "";
  if (!validateDefinitionForm()) return;

  const payload: WorkflowDefinitionPayload = {
    name: definitionForm.value.name.trim(),
    description: definitionForm.value.description.trim() || null,
    entity_type: definitionForm.value.entity_type.trim(),
    default_state: definitionForm.value.default_state.trim(),
    enabled: definitionForm.value.enabled,
    states: [...definitionForm.value.states],
    transitions: normalizeTransitionRules(),
  };

  submittingDefinition.value = true;
  try {
    if (editingDefinition.value) {
      await updateWorkflowDefinition(editingDefinition.value.id, payload);
      submitSuccess.value = t("system.workflow.message.definitionUpdated");
    } else {
      await createWorkflowDefinition(payload);
      submitSuccess.value = t("system.workflow.message.definitionCreated");
    }
    closeDefinitionModal();
    await loadWorkspace();
  } catch (err) {
    definitionSubmitError.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  } finally {
    submittingDefinition.value = false;
  }
}

async function handleDeleteDefinition(item: WorkflowDefinition) {
  try {
    await deleteWorkflowDefinition(item.id);
    submitSuccess.value = t("system.workflow.message.definitionDeleted");
    await loadWorkspace();
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  }
}

function openCreateInstance() {
  instanceForm.value = createEmptyInstanceForm();
  instanceFieldErrors.value = {};
  instanceSubmitError.value = "";
  instanceModalOpen.value = true;
}

function closeInstanceModal() {
  instanceModalOpen.value = false;
  instanceForm.value = createEmptyInstanceForm();
  instanceFieldErrors.value = {};
  instanceSubmitError.value = "";
}

function resetInstanceForm() {
  instanceForm.value = createEmptyInstanceForm();
  instanceFieldErrors.value = {};
}

function validateInstanceForm(): boolean {
  const errors: Record<string, string> = {};
  if (!instanceForm.value.entity_type.trim()) {
    errors.entity_type = t("system.workflow.validation.required");
  }
  if (!instanceForm.value.entity_id.trim()) {
    errors.entity_id = t("system.workflow.validation.required");
  }
  if (instanceForm.value.context_text.trim()) {
    try {
      JSON.parse(instanceForm.value.context_text);
    } catch {
      errors.context_text = t("system.workflow.validation.contextInvalid");
    }
  }
  instanceFieldErrors.value = errors;
  return Object.keys(errors).length === 0;
}

async function submitInstance() {
  instanceSubmitError.value = "";
  submitSuccess.value = "";
  if (!validateInstanceForm()) return;

  submittingInstance.value = true;
  try {
    await createWorkflowInstance({
      entity_type: instanceForm.value.entity_type.trim(),
      entity_id: instanceForm.value.entity_id.trim(),
      initial_state: instanceForm.value.initial_state.trim() || null,
      context: instanceForm.value.context_text.trim()
        ? (JSON.parse(instanceForm.value.context_text) as Record<string, unknown>)
        : {},
    });
    closeInstanceModal();
    submitSuccess.value = t("system.workflow.message.instanceCreated");
    await loadWorkspace();
  } catch (err) {
    instanceSubmitError.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  } finally {
    submittingInstance.value = false;
  }
}

async function openDetail(instance: WorkflowInstance) {
  selectedInstance.value = instance;
  selectedDefinition.value =
    definitions.value.find((item) => item.id === instance.definition_id) ?? null;
  detailOpen.value = true;
  detailLoadingMessage.value = t("system.workflow.loading");
  detailErrorMessage.value = "";

  try {
    const [transitions, history] = await Promise.all([
      fetchWorkflowAvailableTransitions(instance.id),
      fetchWorkflowHistory(instance.id),
    ]);
    availableTransitions.value = transitions;
    historyRecords.value = history;
  } catch (err) {
    detailErrorMessage.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  } finally {
    detailLoadingMessage.value = "";
  }
}

function closeDetail() {
  detailOpen.value = false;
  selectedInstance.value = null;
  selectedDefinition.value = null;
  availableTransitions.value = [];
  historyRecords.value = [];
  detailErrorMessage.value = "";
  detailLoadingMessage.value = "";
}

async function openTransitionModal(instance: WorkflowInstance) {
  selectedInstance.value = instance;
  transitionSubmitError.value = "";
  transitionForm.trigger = "";
  transitionForm.reason = "";
  try {
    availableTransitions.value = await fetchWorkflowAvailableTransitions(instance.id);
    transitionForm.trigger = availableTransitions.value[0]?.trigger ?? "";
    transitionModalOpen.value = true;
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  }
}

function closeTransitionModal() {
  transitionModalOpen.value = false;
  transitionSubmitError.value = "";
  transitionForm.trigger = "";
  transitionForm.reason = "";
}

async function submitTransition() {
  if (!selectedInstance.value || !transitionForm.trigger) return;
  submittingTransition.value = true;
  transitionSubmitError.value = "";

  try {
    const result = await transitionWorkflowInstance(selectedInstance.value.id, {
      trigger: transitionForm.trigger,
      reason: transitionForm.reason.trim() || null,
    });

    if (!result.success) {
      transitionSubmitError.value = result.error || t("system.workflow.message.transitionFailed");
      return;
    }

    submitSuccess.value = t("system.workflow.message.transitionExecuted");
    closeTransitionModal();
    await loadWorkspace();
    const refreshed =
      instances.value.find((item) => item.id === selectedInstance.value?.id) ?? selectedInstance.value;
    await openDetail(refreshed);
  } catch (err) {
    transitionSubmitError.value = err instanceof Error ? err.message : t("system.workflow.message.transitionFailed");
  } finally {
    submittingTransition.value = false;
  }
}

function formatContext(value: Record<string, unknown>): string {
  return JSON.stringify(value, null, 2);
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  try {
    const [definitionRows, instanceRows] = await Promise.all([
      fetchWorkflowDefinitions(),
      fetchWorkflowInstances({
        entity_type: filters.entityType || undefined,
      }),
    ]);
    definitions.value = definitionRows;
    instances.value = instanceRows;
  } catch (err) {
    errorMessage.value = err instanceof Error ? err.message : t("system.workflow.loadFailed");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWorkspace();
});
</script>

<style scoped>
.workflow-section-card {
  display: grid;
  gap: 1rem;
}

.workflow-editor {
  display: grid;
  gap: 0.875rem;
}

.workflow-editor-toolbar {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.workflow-chip-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.workflow-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  border: 1px solid var(--monitor-border, rgba(61, 89, 140, 0.18));
  border-radius: 999px;
  padding: 0.4rem 0.8rem;
  background: var(--monitor-surface, rgba(248, 250, 252, 0.92));
  color: var(--monitor-text-primary, #1e293b);
  cursor: pointer;
}

.workflow-transition-list {
  display: grid;
  gap: 0.875rem;
}

.workflow-transition-card {
  display: grid;
  gap: 0.875rem;
  padding: 1rem;
  border: 1px solid var(--monitor-border, rgba(61, 89, 140, 0.18));
  border-radius: 1rem;
  background: rgba(255, 255, 255, 0.88);
}

.workflow-transition-grid {
  display: grid;
  gap: 0.875rem;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.workflow-inline-field {
  display: grid;
  gap: 0.45rem;
  color: var(--monitor-text-secondary, #475569);
  font-size: 0.88rem;
}

.workflow-inline-field-wide {
  grid-column: 1 / -1;
}

.workflow-transition-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

.workflow-transition-modal {
  display: grid;
  gap: 1rem;
}

@media (max-width: 900px) {
  .workflow-editor-toolbar,
  .workflow-transition-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .workflow-transition-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
