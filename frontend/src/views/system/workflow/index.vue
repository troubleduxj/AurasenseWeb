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
          <BaseButton
            v-if="activeView === 'definitions' && canCreateDefinition"
            variant="primary"
            @click="openCreateDefinition"
          >
            {{ t("system.workflow.action.createDefinition") }}
          </BaseButton>
          <BaseButton
            v-if="activeView === 'instances' && canCreateDefinition"
            variant="primary"
            @click="openCreateInstance"
          >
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

    <BaseCard class="page-card workflow-view-switch-card">
      <div class="workflow-view-switch" role="tablist" :aria-label="t('system.workflow.viewSwitchLabel')">
        <button
          v-for="item in workflowViewOptions"
          :key="item.value"
          class="workflow-view-switch__item"
          :class="{ 'workflow-view-switch__item-active': activeView === item.value }"
          type="button"
          role="tab"
          :aria-selected="activeView === item.value"
          @click="setActiveView(item.value)"
        >
          <span class="workflow-view-switch__title">{{ item.label }}</span>
          <span class="workflow-view-switch__description">{{ item.description }}</span>
        </button>
      </div>
    </BaseCard>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="loadWorkspace"
      @reset="resetFilters"
    />

    <BaseCard v-if="activeView === 'definitions'" class="page-card workflow-section-card">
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

    <BaseCard v-else class="page-card workflow-section-card">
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
        <div class="workflow-flow-shell">
          <div class="workflow-flow-topbar">
            <div>
              <strong>{{ t("system.workflow.flow.title") }}</strong>
              <p>{{ t("system.workflow.flow.description") }}</p>
            </div>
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
          </div>

          <div class="workflow-flow-layout">
            <div class="workflow-flow-board workflow-flow-canvas">
              <BaseEmptyState
                v-if="!flowNodes.length"
                class="workflow-flow-empty-state"
                tone="muted"
                :title="t('system.workflow.flow.emptyCanvasTitle')"
                :message="t('system.workflow.flow.emptyCanvasMessage')"
                :description="t('system.workflow.flow.emptyCanvasDescription')"
              />
              <svg
                v-if="flowEdges.length"
                class="workflow-flow-svg"
                :viewBox="`0 0 ${flowCanvasWidth} ${flowCanvasHeight}`"
                preserveAspectRatio="xMidYMid meet"
                role="presentation"
              >
                <defs>
                  <marker
                    id="workflow-flow-arrow"
                    markerWidth="10"
                    markerHeight="10"
                    refX="8"
                    refY="3"
                    orient="auto"
                    markerUnits="strokeWidth"
                  >
                    <path d="M0,0 L0,6 L9,3 z" fill="currentColor" />
                  </marker>
                </defs>
                <g
                  v-for="edge in flowEdges"
                  :key="edge.uid"
                  class="workflow-flow-edge"
                  :class="{
                    'workflow-flow-edge-active': selectedFlowState === edge.from,
                    'workflow-flow-edge-selected': selectedFlowEdgeUid === edge.uid,
                  }"
                  @click="selectFlowEdge(edge.uid)"
                >
                  <path
                    :d="edge.path"
                    class="workflow-flow-edge__hit"
                  />
                  <path
                    :d="edge.path"
                    class="workflow-flow-edge__line"
                    marker-end="url(#workflow-flow-arrow)"
                  />
                  <text
                    :x="edge.labelX"
                    :y="edge.labelY"
                    class="workflow-flow-edge__label"
                    text-anchor="middle"
                  >
                    {{ edge.label }}
                  </text>
                </g>
              </svg>

              <div
                v-for="node in flowNodes"
                :key="node.state"
                class="workflow-flow-node-shell"
                :style="{
                  left: `${node.x}px`,
                  top: `${node.y}px`,
                }"
              >
                <button
                  class="workflow-flow-node"
                  :class="{
                    'workflow-flow-node-active': selectedFlowState === node.state,
                    'workflow-flow-node-default': definitionForm.default_state === node.state,
                  }"
                  type="button"
                  @click="selectFlowState(node.state)"
                >
                  <span class="workflow-flow-node__title">{{ node.state }}</span>
                  <span v-if="definitionForm.default_state === node.state" class="workflow-flow-node__meta">
                    {{ t("system.workflow.flow.defaultStateBadge") }}
                  </span>
                  <span class="workflow-flow-node__meta">
                    {{
                      t("system.workflow.flow.outgoingCount", {
                        count: getStateOutgoingTransitions(node.state).length,
                      })
                    }}
                  </span>
                </button>
                <button
                  class="workflow-flow-node__quick-action"
                  type="button"
                  @click.stop="appendTransitionForState(node.state, setValue)"
                >
                  {{ t("system.workflow.action.addTransition") }}
                </button>
              </div>
            </div>

            <div class="workflow-flow-inspector">
              <div class="workflow-flow-inspector__header">
                <div>
                  <strong>
                    {{
                      selectedFlowState
                        ? t("system.workflow.flow.inspectorTitle", { state: selectedFlowState })
                        : t("system.workflow.flow.emptyTitle")
                    }}
                  </strong>
                  <p>
                    {{
                      selectedFlowState
                        ? t("system.workflow.flow.inspectorDescription")
                        : t("system.workflow.flow.emptyDescription")
                    }}
                  </p>
                </div>
                <div v-if="selectedFlowState" class="workflow-flow-inspector__actions">
                  <BaseButton variant="secondary" @click="setDefaultState(selectedFlowState)">
                    {{ t("system.workflow.action.setDefaultState") }}
                  </BaseButton>
                  <BaseButton variant="danger" @click="removeState(selectedFlowState, setValue)">
                    {{ t("common.delete") }}
                  </BaseButton>
                </div>
              </div>

              <div v-if="selectedFlowState" class="workflow-flow-edges">
                <div class="workflow-flow-edges__toolbar">
                  <BaseButton variant="secondary" @click="appendTransitionForState(selectedFlowState, setValue)">
                    {{ t("system.workflow.action.addTransition") }}
                  </BaseButton>
                </div>

                <div v-if="selectedStateTransitions.length" class="workflow-transition-list">
                  <div
                    v-for="transition in selectedStateTransitions"
                    :key="transition.uid"
                    class="workflow-transition-card"
                    :class="{ 'workflow-transition-card-selected': selectedFlowEdgeUid === transition.uid }"
                    @click="selectedFlowEdgeUid = transition.uid"
                  >
                    <div class="workflow-transition-card__summary">
                      <strong>{{ transition.from_state }} → {{ transition.to_state || "?" }}</strong>
                      <span>{{ transition.trigger || t("system.workflow.flow.triggerPlaceholder") }}</span>
                    </div>
                    <div class="workflow-transition-grid">
                      <label class="workflow-inline-field">
                        <span>{{ t("system.workflow.field.toState") }}</span>
                        <BaseSelect
                          :model-value="transition.to_state"
                          :options="stateOptions"
                          @update:model-value="updateTransitionByUid(transition.uid, 'to_state', String($event), setValue)"
                        />
                      </label>
                      <label class="workflow-inline-field">
                        <span>{{ t("system.workflow.field.trigger") }}</span>
                        <BaseInput
                          :model-value="transition.trigger"
                          :placeholder="t('system.workflow.placeholder.trigger')"
                          @update:model-value="updateTransitionByUid(transition.uid, 'trigger', $event, setValue)"
                        />
                      </label>
                      <label class="workflow-inline-field workflow-inline-field-wide">
                        <span>{{ t("system.workflow.field.permissions") }}</span>
                        <BaseInput
                          :model-value="transition.permissionsText"
                          :placeholder="t('system.workflow.placeholder.permissions')"
                          @update:model-value="updateTransitionByUid(transition.uid, 'permissionsText', $event, setValue)"
                        />
                      </label>
                    </div>
                    <div class="workflow-transition-actions">
                      <BaseButton variant="danger" @click="removeTransitionByUid(transition.uid, setValue)">
                        {{ t("common.delete") }}
                      </BaseButton>
                    </div>
                  </div>
                </div>
                <BaseEmptyState
                  v-else
                  tone="muted"
                  :message="t('system.workflow.flow.emptyTransitions')"
                />
              </div>
              <BaseEmptyState
                v-else
                class="workflow-flow-inspector-empty"
                tone="muted"
                :title="t('system.workflow.flow.emptyTitle')"
                :message="t('system.workflow.flow.emptyDescription')"
              />
            </div>
          </div>

          <div class="workflow-flow-links">
            <div v-for="transition in transitionList" :key="transition.uid" class="workflow-flow-link">
              <strong>{{ transition.from_state || "?" }}</strong>
              <span>→</span>
              <strong>{{ transition.to_state || "?" }}</strong>
              <span class="workflow-flow-link__meta">
                {{ transition.trigger || t("system.workflow.flow.triggerPlaceholder") }}
              </span>
            </div>
          </div>
        </div>
      </template>

      <template #field-transitions>
        <div class="workflow-editor workflow-transition-editor">
          <BaseBanner
            tone="info"
            compact
            :title="t('system.workflow.flow.bannerTitle')"
            :description="t('system.workflow.flow.bannerDescription')"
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
  completed: string;
}

type WorkflowView = "definitions" | "instances";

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

interface WorkflowFlowNode {
  state: string;
  x: number;
  y: number;
  level: number;
}

interface WorkflowFlowEdge {
  uid: string;
  from: string;
  to: string;
  label: string;
  path: string;
  labelX: number;
  labelY: number;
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
const selectedFlowState = ref("");
const selectedFlowEdgeUid = ref("");
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("system.workflow");
const activeView = ref<WorkflowView>("definitions");

const definitionFieldErrors = ref<Record<string, string>>({});
const instanceFieldErrors = ref<Record<string, string>>({});

const filters = reactive<WorkflowFilterState>({
  entityType: "",
  keyword: "",
  enabled: "",
  completed: "",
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
const workflowViewOptions = computed(() => [
  {
    value: "definitions" as const,
    label: t("system.workflow.view.definitions"),
    description: t("system.workflow.view.definitionsDescription"),
  },
  {
    value: "instances" as const,
    label: t("system.workflow.view.instances"),
    description: t("system.workflow.view.instancesDescription"),
  },
]);

const entityTypeOptions = computed(() => {
  const values = new Set<string>();
  definitions.value.forEach((item) => values.add(item.entity_type));
  instances.value.forEach((item) => values.add(item.entity_type));
  return [
    { label: t("common.all"), value: "" },
    ...Array.from(values).sort().map((value) => ({ label: value, value })),
  ];
});

const filterFields = computed<SchemaFilterField[]>(() =>
  activeView.value === "definitions"
    ? [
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
          placeholder: t("system.workflow.placeholder.definitionKeyword"),
        },
      ]
    : [
        {
          key: "entityType",
          label: t("system.workflow.field.entityType"),
          type: "select",
          options: entityTypeOptions.value,
        },
        {
          key: "keyword",
          label: t("common.search"),
          placeholder: t("system.workflow.placeholder.instanceKeyword"),
        },
        {
          key: "completed",
          label: t("system.workflow.field.completedAt"),
          type: "select",
          options: [
            { label: t("common.all"), value: "" },
            { label: t("system.workflow.status.active"), value: "active" },
            { label: t("system.workflow.status.completed"), value: "completed" },
          ],
        },
      ],
);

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
    if (filters.completed === "active" && item.completed_at) return false;
    if (filters.completed === "completed" && !item.completed_at) return false;
    if (!filters.keyword) return true;
    const keyword = filters.keyword.toLowerCase();
    return [item.entity_type, item.entity_id, item.current_state].some((value) =>
      value.toLowerCase().includes(keyword),
    );
  });
});

const selectedStateTransitions = computed(() =>
  transitionList.value.filter((item) => item.from_state === selectedFlowState.value),
);

const flowCanvasWidth = computed(() => {
  if (!flowNodes.value.length) return 920;
  return Math.max(920, ...flowNodes.value.map((node) => node.x + 220 + 48));
});

const flowCanvasHeight = computed(() => {
  if (!flowNodes.value.length) return 520;
  return Math.max(520, ...flowNodes.value.map((node) => node.y + 122 + 40));
});

const flowNodes = computed<WorkflowFlowNode[]>(() => {
  const states = stateList.value;
  const offsetX = 32;
  const offsetY = 28;
  const gapX = 264;
  const gapY = 132;

  if (!states.length) return [];

  const adjacency = new Map<string, string[]>();
  states.forEach((state) => adjacency.set(state, []));
  transitionList.value.forEach((transition) => {
    if (!transition.from_state || !transition.to_state) return;
    if (!adjacency.has(transition.from_state)) return;
    adjacency.get(transition.from_state)?.push(transition.to_state);
  });

  const levelMap = new Map<string, number>();
  const queue: string[] = [];
  const defaultState = definitionForm.value.default_state;

  if (defaultState && adjacency.has(defaultState)) {
    levelMap.set(defaultState, 0);
    queue.push(defaultState);
  }

  while (queue.length) {
    const current = queue.shift();
    if (!current) continue;
    const currentLevel = levelMap.get(current) ?? 0;
    for (const next of adjacency.get(current) ?? []) {
      if (!adjacency.has(next) || levelMap.has(next)) continue;
      levelMap.set(next, currentLevel + 1);
      queue.push(next);
    }
  }

  let fallbackLevel = levelMap.size ? Math.max(...levelMap.values()) + 1 : 0;
  for (const state of states) {
    if (!levelMap.has(state)) {
      levelMap.set(state, fallbackLevel);
      fallbackLevel += 1;
    }
  }

  const grouped = new Map<number, string[]>();
  states.forEach((state) => {
    const level = levelMap.get(state) ?? 0;
    const list = grouped.get(level) ?? [];
    list.push(state);
    grouped.set(level, list);
  });

  return Array.from(grouped.entries())
    .sort(([left], [right]) => left - right)
    .flatMap(([level, bucket]) =>
      bucket.map((state, index) => ({
        state,
        level,
        x: offsetX + level * gapX,
        y: offsetY + index * gapY,
      })),
    );
});
const flowEdges = computed<WorkflowFlowEdge[]>(() => {
  const nodeMap = new Map(flowNodes.value.map((node) => [node.state, node]));
  const nodeWidth = 220;
  const nodeHeight = 84;

  return transitionList.value
    .filter((item) => item.from_state && item.to_state)
    .map((item) => {
      const fromNode = nodeMap.get(item.from_state);
      const toNode = nodeMap.get(item.to_state);
      if (!fromNode || !toNode) return null;

      const startX = fromNode.x + nodeWidth / 2;
      const startY = fromNode.y + nodeHeight / 2;
      const endX = toNode.x + nodeWidth / 2;
      const endY = toNode.y + nodeHeight / 2;
      const horizontalDirection = endX >= startX ? 1 : -1;
      const curve = Math.max(48, Math.abs(endX - startX) * 0.35);
      const controlStartX = startX + curve * horizontalDirection;
      const controlEndX = endX - curve * horizontalDirection;
      const path = `M ${startX} ${startY} C ${controlStartX} ${startY}, ${controlEndX} ${endY}, ${endX} ${endY}`;

      return {
        uid: item.uid,
        from: item.from_state,
        to: item.to_state,
        label: item.trigger || t("system.workflow.flow.triggerPlaceholder"),
        path,
        labelX: (startX + endX) / 2,
        labelY: (startY + endY) / 2,
      };
    })
    .filter((edge): edge is WorkflowFlowEdge => Boolean(edge));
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
  filters.enabled = activeView.value === "definitions" ? String(value.enabled ?? "") : "";
  filters.completed = activeView.value === "instances" ? String(value.completed ?? "") : "";
}

function resetFilters() {
  filters.entityType = "";
  filters.keyword = "";
  filters.enabled = "";
  filters.completed = "";
  void loadWorkspace();
}

function setActiveView(view: WorkflowView) {
  if (activeView.value === view) return;
  activeView.value = view;
  filters.keyword = "";
  filters.enabled = "";
  filters.completed = "";
  page.value = 1;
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
  selectedFlowState.value = "";
  selectedFlowEdgeUid.value = "";
}

function closeDefinitionModal() {
  definitionModalOpen.value = false;
  editingDefinition.value = null;
  resetDefinitionForm();
}

function openCreateDefinition() {
  editingDefinition.value = null;
  resetDefinitionForm();
  selectFlowState(definitionForm.value.states[0] ?? "");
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
  selectFlowState(item.states[0] ?? "");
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
  selectFlowState(next);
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
  if (selectedFlowState.value === state) {
    selectFlowState(nextStates[0] ?? "");
  }
  if (selectedFlowEdgeUid.value) {
    const edgeStillExists = definitionForm.value.transitions.some((item) => item.uid === selectedFlowEdgeUid.value);
    if (!edgeStillExists) {
      selectedFlowEdgeUid.value = "";
    }
  }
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

function appendTransitionForState(fromState: string, setValue: (value: unknown) => void) {
  selectFlowState(fromState);
  const created = createTransitionEditorState({
    from_state: fromState,
    to_state: "",
    trigger: "",
    permissions: [],
    guard_expression: null,
  });
  const nextTransitions = [
    ...transitionList.value,
    created,
  ];
  definitionForm.value.transitions = nextTransitions;
  selectedFlowEdgeUid.value = created.uid;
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

function updateTransitionByUid(
  uid: string,
  key: keyof TransitionEditorState,
  value: string,
  setValue: (value: unknown) => void,
) {
  const nextTransitions = transitionList.value.map((item) =>
    item.uid === uid ? { ...item, [key]: value } : item,
  );
  definitionForm.value.transitions = nextTransitions;
  setValue(nextTransitions);
}

function removeTransitionByUid(uid: string, setValue: (value: unknown) => void) {
  const nextTransitions = transitionList.value.filter((item) => item.uid !== uid);
  definitionForm.value.transitions = nextTransitions;
  if (selectedFlowEdgeUid.value === uid) {
    selectedFlowEdgeUid.value = "";
  }
  setValue(nextTransitions);
}

function setDefaultState(state: string) {
  definitionForm.value.default_state = state;
}

function selectFlowState(state: string) {
  selectedFlowState.value = state;
  selectedFlowEdgeUid.value = "";
}

function selectFlowEdge(uid: string) {
  const edge = transitionList.value.find((item) => item.uid === uid);
  if (!edge) return;
  selectedFlowState.value = edge.from_state;
  selectedFlowEdgeUid.value = uid;
}

function getStateOutgoingTransitions(state: string) {
  return transitionList.value.filter((item) => item.from_state === state);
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

.workflow-flow-shell {
  display: grid;
  gap: 1rem;
  --workflow-accent: var(--color-action-primary);
  --workflow-accent-strong: var(--color-action-primary-strong);
  --workflow-accent-soft: var(--color-action-primary-soft);
  --workflow-border: color-mix(in srgb, var(--workflow-accent) 16%, var(--color-border-default));
  --workflow-border-strong: color-mix(in srgb, var(--workflow-accent) 28%, var(--color-border-default));
  --workflow-surface: color-mix(in srgb, var(--color-bg-surface) 94%, white);
  --workflow-surface-soft: color-mix(in srgb, var(--color-bg-page-muted, var(--color-bg-surface-alt)) 72%, white);
  --workflow-accent-bg: color-mix(in srgb, var(--workflow-accent-soft) 72%, white);
  --workflow-accent-bg-strong: color-mix(in srgb, var(--workflow-accent-soft) 90%, white);
}

.workflow-flow-topbar {
  display: grid;
  gap: 0.875rem;
  padding: 1rem;
  border: 1px solid var(--workflow-border);
  border-radius: 1rem;
  background:
    radial-gradient(circle at top right, color-mix(in srgb, var(--workflow-accent-soft) 64%, white), transparent 38%),
    color-mix(in srgb, var(--workflow-surface) 96%, white);
}

.workflow-flow-topbar strong,
.workflow-flow-inspector__header strong,
.workflow-transition-card__summary strong {
  color: var(--monitor-text-primary, #1e293b);
}

.workflow-flow-topbar p,
.workflow-flow-inspector__header p,
.workflow-transition-card__summary span {
  margin: 0.35rem 0 0;
  color: var(--monitor-text-secondary, #475569);
  font-size: 0.88rem;
  line-height: 1.6;
}

.workflow-flow-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(300px, 0.8fr);
  gap: 1rem;
  align-items: start;
}

.workflow-flow-board,
.workflow-flow-inspector,
.workflow-flow-links {
  padding: 1rem;
  border: 1px solid var(--workflow-border);
  border-radius: 1rem;
  background: color-mix(in srgb, var(--workflow-surface) 96%, white);
}

.workflow-flow-board {
  display: grid;
  gap: 0.75rem;
  align-content: start;
}

.workflow-flow-canvas {
  position: relative;
  min-height: 520px;
  overflow: auto;
}

.workflow-flow-empty-state {
  min-height: 280px;
  place-content: center;
  align-items: center;
  text-align: center;
  border: 1px dashed var(--workflow-border-strong);
  border-radius: 1rem;
  background:
    radial-gradient(circle at top, color-mix(in srgb, var(--workflow-accent-soft) 62%, white), transparent 52%),
    color-mix(in srgb, var(--workflow-surface-soft) 88%, white);
}

.workflow-flow-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  color: color-mix(in srgb, var(--workflow-accent) 72%, transparent);
}

.workflow-flow-edge {
  cursor: pointer;
}

.workflow-flow-edge__hit {
  fill: none;
  stroke: transparent;
  stroke-width: 18;
}

.workflow-flow-edge__line {
  fill: none;
  stroke: currentColor;
  stroke-width: 2.4;
  opacity: 0.72;
}

.workflow-flow-edge-active .workflow-flow-edge__line {
  opacity: 1;
  stroke-width: 3;
}

.workflow-flow-edge-selected .workflow-flow-edge__line {
  opacity: 1;
  stroke-width: 3.4;
  color: color-mix(in srgb, var(--workflow-accent-strong) 74%, white);
}

.workflow-flow-edge__label {
  fill: color-mix(in srgb, var(--color-text-secondary) 92%, transparent);
  font-size: 12px;
  font-weight: 700;
}

.workflow-flow-edge-selected .workflow-flow-edge__label {
  fill: var(--workflow-accent-strong);
}

.workflow-flow-node-shell {
  position: absolute;
  display: grid;
  gap: 0.55rem;
}

.workflow-flow-node {
  display: grid;
  gap: 0.35rem;
  justify-items: start;
  width: 220px;
  min-height: 84px;
  padding: 0.95rem 1rem;
  border: 1px solid var(--workflow-border);
  border-radius: 0.95rem;
  background:
    linear-gradient(
      180deg,
      color-mix(in srgb, var(--workflow-surface) 98%, white) 0%,
      color-mix(in srgb, var(--workflow-surface-soft) 94%, white) 100%
    );
  color: var(--monitor-text-primary, #1e293b);
  text-align: left;
  cursor: pointer;
  transition: border-color 120ms ease, box-shadow 120ms ease, transform 120ms ease;
}

.workflow-flow-node:hover {
  border-color: color-mix(in srgb, var(--workflow-accent) 28%, transparent);
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.08);
  transform: translateY(-1px);
}

.workflow-flow-node-active {
  border-color: color-mix(in srgb, var(--workflow-accent) 42%, transparent);
  background:
    radial-gradient(circle at top right, color-mix(in srgb, var(--workflow-accent-soft) 76%, white), transparent 48%),
    linear-gradient(
      180deg,
      color-mix(in srgb, var(--workflow-surface) 98%, white) 0%,
      color-mix(in srgb, var(--workflow-accent-bg) 88%, white) 100%
    );
  box-shadow: 0 16px 34px color-mix(in srgb, var(--workflow-accent) 14%, transparent);
}

.workflow-flow-node__quick-action {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 32px;
  padding: 0 0.8rem;
  border: 1px dashed color-mix(in srgb, var(--workflow-accent) 32%, transparent);
  border-radius: 999px;
  background: color-mix(in srgb, var(--workflow-accent-bg) 92%, white);
  color: var(--workflow-accent-strong);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
  transition: border-color 120ms ease, background-color 120ms ease, transform 120ms ease;
}

.workflow-flow-node__quick-action:hover {
  border-color: color-mix(in srgb, var(--workflow-accent) 48%, transparent);
  background: color-mix(in srgb, var(--workflow-accent-bg-strong) 94%, white);
  transform: translateY(-1px);
}

.workflow-flow-node-default {
  position: relative;
}

.workflow-flow-node-default::before {
  content: "";
  position: absolute;
  left: 0.7rem;
  top: 0.7rem;
  bottom: 0.7rem;
  width: 3px;
  border-radius: 999px;
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--workflow-accent) 88%, white) 0%,
    color-mix(in srgb, var(--workflow-accent-strong) 76%, white) 100%
  );
}

.workflow-flow-node__title {
  padding-left: 0.6rem;
  font-size: 0.96rem;
  font-weight: 700;
}

.workflow-flow-node__meta {
  padding-left: 0.6rem;
  color: var(--monitor-text-secondary, #64748b);
  font-size: 0.78rem;
}

.workflow-flow-inspector {
  display: grid;
  gap: 1rem;
}

.workflow-flow-inspector-empty {
  min-height: 180px;
  align-items: center;
}

.workflow-flow-inspector__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.workflow-flow-inspector__actions,
.workflow-flow-edges__toolbar {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.workflow-flow-edges {
  display: grid;
  gap: 0.875rem;
}

.workflow-transition-card__summary {
  display: grid;
  gap: 0.25rem;
}

.workflow-flow-links {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.workflow-flow-link {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  min-height: 36px;
  padding: 0 0.85rem;
  border: 1px dashed var(--workflow-border-strong);
  border-radius: 999px;
  background: color-mix(in srgb, var(--workflow-surface-soft) 88%, white);
  color: var(--monitor-text-primary, #1e293b);
  font-size: 0.85rem;
}

.workflow-flow-link__meta {
  color: var(--monitor-text-secondary, #64748b);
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
  border: 1px solid var(--workflow-border);
  border-radius: 999px;
  padding: 0.4rem 0.8rem;
  background: color-mix(in srgb, var(--workflow-surface-soft) 92%, white);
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
  border: 1px solid var(--workflow-border);
  border-radius: 1rem;
  background: color-mix(in srgb, var(--workflow-surface) 94%, white);
  transition: border-color 120ms ease, box-shadow 120ms ease;
}

.workflow-transition-card-selected {
  border-color: color-mix(in srgb, var(--workflow-accent) 36%, transparent);
  box-shadow: 0 12px 28px color-mix(in srgb, var(--workflow-accent) 12%, transparent);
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
  .workflow-flow-layout {
    grid-template-columns: minmax(0, 1fr);
  }

  .workflow-flow-canvas {
    min-height: 680px;
  }

  .workflow-flow-inspector__header,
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
