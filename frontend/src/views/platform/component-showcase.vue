<template>
  <section class="page-container page-stack component-showcase-page">
    <MonitorPageHeader
      :title="t('platform.componentShowcase.title')"
      :description="t('platform.componentShowcase.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton variant="ghost" @click="resetFilters">
            {{ t("common.reset") }}
          </BaseButton>
          <BaseButton variant="ghost" @click="openImportModal">
            {{ t("platform.componentShowcase.actions.openImport") }}
          </BaseButton>
          <BaseButton variant="primary" @click="openCreateModal">
            {{ t("platform.componentShowcase.actions.openCrud") }}
          </BaseButton>
        </div>
      </template>
    </MonitorPageHeader>

    <BaseBanner
      tone="info"
      :title="t('platform.componentShowcase.banner.title')"
      :message="t('platform.componentShowcase.banner.message')"
      :description="t('platform.componentShowcase.banner.description')"
    />

    <BaseBanner
      v-if="feedbackMessage"
      tone="success"
      :title="t('platform.componentShowcase.feedback.title')"
      :message="feedbackMessage"
      :description="t('platform.componentShowcase.feedback.description')"
    />

    <section class="showcase-doc-section">
      <div class="showcase-doc-head">
        <span class="showcase-doc-index">01</span>
        <div class="showcase-doc-copy">
          <h2>{{ t("platform.componentShowcase.docSections.overview.title") }}</h2>
          <p>{{ t("platform.componentShowcase.docSections.overview.description") }}</p>
        </div>
      </div>

      <div class="showcase-overview-grid">
        <article class="showcase-pattern-card">
          <div class="showcase-pattern-head">
            <span class="showcase-pattern-tag">CRUD</span>
            <span class="showcase-pattern-note">
              {{ t("platform.componentShowcase.actions.viewRecipe") }}
            </span>
          </div>
          <div class="showcase-pattern-copy">
            <h3>{{ t("platform.componentShowcase.overview.crud.title") }}</h3>
            <p>{{ t("platform.componentShowcase.overview.crud.description") }}</p>
          </div>
          <div class="showcase-pill-list">
            <BaseStatusPill
              v-for="item in crudHighlights"
              :key="item"
              kind="tag"
              :label="item"
              :show-dot="false"
            />
          </div>
        </article>

        <article class="showcase-pattern-card">
          <div class="showcase-pattern-head">
            <span class="showcase-pattern-tag">DETAIL</span>
            <span class="showcase-pattern-note">
              {{ t("platform.componentShowcase.overview.detail.note") }}
            </span>
          </div>
          <div class="showcase-pattern-copy">
            <h3>{{ t("platform.componentShowcase.overview.detail.title") }}</h3>
            <p>{{ t("platform.componentShowcase.overview.detail.description") }}</p>
          </div>
          <div class="showcase-signal-grid">
            <article
              v-for="signal in detailSignals"
              :key="signal.key"
              class="showcase-signal-card"
            >
              <span>{{ signal.label }}</span>
              <strong>{{ signal.value }}</strong>
            </article>
          </div>
        </article>

        <article class="showcase-pattern-card">
          <div class="showcase-pattern-head">
            <span class="showcase-pattern-tag">ROUND 2</span>
          </div>
          <div class="showcase-pattern-copy">
            <h3>{{ t("platform.componentShowcase.overview.workflow.title") }}</h3>
            <p>{{ t("platform.componentShowcase.overview.workflow.description") }}</p>
          </div>
          <div class="showcase-stat-grid">
            <article
              v-for="stat in roundTwoStats"
              :key="stat.key"
              class="showcase-stat-card"
            >
              <span>{{ stat.label }}</span>
              <strong>{{ stat.value }}</strong>
              <small>{{ stat.note }}</small>
            </article>
          </div>
        </article>
      </div>
    </section>

    <div class="showcase-layout">
      <div class="showcase-column">
        <section class="showcase-doc-section">
          <div class="showcase-doc-head">
            <span class="showcase-doc-index">02</span>
            <div class="showcase-doc-copy">
              <h2>{{ t("platform.componentShowcase.docSections.governance.title") }}</h2>
              <p>{{ t("platform.componentShowcase.docSections.governance.description") }}</p>
            </div>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.governance.listTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.governance.listDescription") }}</p>
            </div>
            <SchemaListSection
              :title="t('platform.componentShowcase.listSection.title')"
              :description="t('platform.componentShowcase.listSection.description')"
              :rows="filteredRows"
              :columns="tableColumns"
              row-key="id"
              :toolbar-title="t('platform.componentShowcase.listSection.toolbarTitle')"
              :toolbar-description="t('platform.componentShowcase.listSection.toolbarDescription')"
              :toolbar-selection-count="selectedCount"
            >
              <template #toolbarActions>
                <BaseButton variant="ghost" @click="openDetailModal(sampleRows[0])">
                  {{ t("platform.componentShowcase.actions.openDetail") }}
                </BaseButton>
                <BaseButton variant="ghost" @click="openActionModal">
                  {{ t("platform.componentShowcase.actions.openAction") }}
                </BaseButton>
                <BaseButton variant="primary" @click="openCreateModal">
                  {{ t("platform.componentShowcase.actions.openCrud") }}
                </BaseButton>
              </template>
            </SchemaListSection>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.governance.filterTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.governance.filterDescription") }}</p>
            </div>
            <BaseCard class="page-card">
              <BaseSectionHeader
                :title="t('platform.componentShowcase.filterSection.title')"
                :description="t('platform.componentShowcase.filterSection.description')"
              />
              <SchemaFilterBar
                :fields="filterFields"
                :model-value="filters"
                @update:model-value="filters = $event"
                @submit="applyFilters"
                @reset="resetFilters"
              />
            </BaseCard>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.governance.stateTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.governance.stateDescription") }}</p>
            </div>
            <BaseCard class="page-card showcase-card-stack">
              <BaseSectionHeader
                :title="t('platform.componentShowcase.stateSection.title')"
                :description="t('platform.componentShowcase.stateSection.description')"
              />
              <div class="showcase-state-group">
                <div class="showcase-pill-list">
                  <BaseStatusPill
                    v-for="state in statePills"
                    :key="state.key"
                    :label="state.label"
                    :tone="state.tone"
                  />
                </div>
                <BaseEmptyState
                  tone="muted"
                  :title="t('platform.componentShowcase.stateSection.emptyTitle')"
                  :message="t('platform.componentShowcase.stateSection.emptyMessage')"
                  :description="t('platform.componentShowcase.stateSection.emptyDescription')"
                />
              </div>
            </BaseCard>
          </div>
        </section>
      </div>

      <div class="showcase-column">
        <section class="showcase-doc-section">
          <div class="showcase-doc-head">
            <span class="showcase-doc-index">03</span>
            <div class="showcase-doc-copy">
              <h2>{{ t("platform.componentShowcase.docSections.catalog.title") }}</h2>
              <p>{{ t("platform.componentShowcase.docSections.catalog.description") }}</p>
            </div>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.catalog.exampleTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.catalog.exampleDescription") }}</p>
            </div>
            <BaseCard class="page-card showcase-card-stack">
              <BaseSectionHeader
                :title="t('platform.componentShowcase.catalogSection.title')"
                :description="t('platform.componentShowcase.catalogSection.description')"
              />
              <div class="showcase-demo-surface showcase-demo-surface-catalog">
                <SchemaCatalogGrid
                  :items="catalogItems"
                  item-key="key"
                  :schema="catalogSchema"
                />
              </div>
            </BaseCard>
          </div>
        </section>

        <section class="showcase-doc-section">
          <div class="showcase-doc-head">
            <span class="showcase-doc-index">04</span>
            <div class="showcase-doc-copy">
              <h2>{{ t("platform.componentShowcase.docSections.delivery.title") }}</h2>
              <p>{{ t("platform.componentShowcase.docSections.delivery.description") }}</p>
            </div>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.delivery.uploadTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.delivery.uploadDescription") }}</p>
            </div>
            <BaseCard class="page-card showcase-card-stack">
              <BaseSectionHeader
                :title="t('platform.componentShowcase.uploadSection.title')"
                :description="t('platform.componentShowcase.uploadSection.description')"
              />
              <BaseUploader
                ref="uploaderRef"
                accept=".csv"
                :drag-text="t('platform.componentShowcase.uploadSection.dragText')"
                :hint="t('platform.componentShowcase.uploadSection.hint')"
                @change="handleUploaderChange"
                @remove="handleUploaderRemove"
                @exceed-size="handleUploaderExceedSize"
              />
              <div class="showcase-upload-footer">
                <BaseButton variant="ghost" @click="simulateUploadProgress">
                  {{ t("platform.componentShowcase.actions.simulateUpload") }}
                </BaseButton>
                <BaseButton variant="ghost" @click="clearUploader">
                  {{ t("platform.componentShowcase.actions.clearUpload") }}
                </BaseButton>
              </div>
              <div class="showcase-helper-list">
                <article
                  v-for="item in uploaderSummary"
                  :key="item.label"
                  class="showcase-helper-card"
                >
                  <span>{{ item.label }}</span>
                  <strong>{{ item.value }}</strong>
                </article>
              </div>
            </BaseCard>
          </div>

          <div class="showcase-example-block">
            <div class="showcase-example-head">
              <h3>{{ t("platform.componentShowcase.docSections.delivery.diffTitle") }}</h3>
              <p>{{ t("platform.componentShowcase.docSections.delivery.diffDescription") }}</p>
            </div>
            <BaseCard class="page-card showcase-card-stack">
              <BaseSectionHeader
                :title="t('platform.componentShowcase.diffSection.title')"
                :description="t('platform.componentShowcase.diffSection.description')"
              />
              <AuditDiffViewer :diff="auditDiff" />
            </BaseCard>
          </div>
        </section>
      </div>
    </div>

    <SchemaCrudModal
      :open="crudOpen"
      :is-editing="Boolean(editingRow)"
      eyebrow="SCHEMA CRUD"
      :create-title="t('platform.componentShowcase.crudModal.createTitle')"
      :edit-title="t('platform.componentShowcase.crudModal.editTitle')"
      :create-description="t('platform.componentShowcase.crudModal.createDescription')"
      :edit-description="t('platform.componentShowcase.crudModal.editDescription')"
      :model-value="crudForm"
      :sections="crudSections"
      :show-reset="true"
      :success-message="crudSuccessMessage"
      @close="closeCrudModal"
      @reset="resetCrudForm"
      @submit="submitCrudForm"
      @update:model-value="crudForm = $event"
    />

    <SchemaDetailModal
      :open="detailOpen"
      eyebrow="DETAIL"
      :title="t('platform.componentShowcase.detailModal.title')"
      :description="t('platform.componentShowcase.detailModal.description')"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      :timelines="detailTimeline"
      :timeline-title="t('platform.componentShowcase.detailModal.timelineTitle')"
      @close="closeDetailModal"
    />

    <SchemaImportModal
      :open="importOpen"
      accept=".csv"
      :hint="t('platform.componentShowcase.importSection.hint')"
      :preview-columns="importPreviewColumns"
      :validate-row="validateImportRow"
      @close="closeImportModal"
      @confirm="handleImportConfirm"
    />

    <SchemaActionModal
      :open="actionOpen"
      eyebrow="ACTION"
      :title="t('platform.componentShowcase.actionModal.title')"
      :description="t('platform.componentShowcase.actionModal.description')"
      :error-message="actionErrorMessage"
      @close="closeActionModal"
    >
      <div class="showcase-action-content">
        <div class="showcase-helper-list">
          <article
            v-for="item in actionSummary"
            :key="item.label"
            class="showcase-helper-card"
          >
            <span>{{ item.label }}</span>
            <strong>{{ item.value }}</strong>
          </article>
        </div>
        <BaseEmptyState
          tone="warning"
          :title="t('platform.componentShowcase.actionModal.warningTitle')"
          :message="t('platform.componentShowcase.actionModal.warningMessage')"
          :description="t('platform.componentShowcase.actionModal.warningDescription')"
        />
        <div class="showcase-modal-footer">
          <BaseButton variant="ghost" @click="closeActionModal">
            {{ t("common.close") }}
          </BaseButton>
          <BaseButton variant="primary" @click="confirmActionModal">
            {{ t("platform.componentShowcase.actionModal.confirm") }}
          </BaseButton>
        </div>
      </div>
    </SchemaActionModal>
  </section>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { useI18n } from "vue-i18n";

import AuditDiffViewer, {
  type DiffRecord,
} from "@/components/common/AuditDiffViewer.vue";
import BaseBanner from "@/components/common/BaseBanner.vue";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseCard from "@/components/common/BaseCard.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import BaseUploader, {
  type UploadFile,
} from "@/components/common/BaseUploader.vue";
import SchemaActionModal from "@/components/common/SchemaActionModal.vue";
import SchemaCatalogGrid from "@/components/common/SchemaCatalogGrid.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaImportModal from "@/components/common/SchemaImportModal.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type {
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineItem,
} from "@/components/common/detailSchema";
import type {
  SchemaCatalogCardSchema,
  SchemaTableColumn,
} from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";

interface ShowcaseRow {
  id: string;
  name: string;
  category: string;
  owner: string;
  status: "enabled" | "draft" | "warning";
  updatedAt: string;
}

interface CatalogItem {
  key: string;
  title: string;
  tag: string;
  status: string;
  tone: string;
  description: string;
  usage: string;
  target: string;
}

interface SummaryMetric {
  label: string;
  value: string;
}

const { t } = useI18n();

const sampleRows = ref<ShowcaseRow[]>([
  {
    id: "CMP-001",
    name: "设备台账标准页",
    category: "CRUD",
    owner: "Platform UI",
    status: "enabled",
    updatedAt: "2026-05-02 10:20",
  },
  {
    id: "CMP-002",
    name: "工作流审批列表页",
    category: "Workflow",
    owner: "Platform API",
    status: "draft",
    updatedAt: "2026-05-01 17:45",
  },
  {
    id: "CMP-003",
    name: "系统诊断概览页",
    category: "Dashboard",
    owner: "Platform Ops",
    status: "warning",
    updatedAt: "2026-05-02 08:30",
  },
]);

const filters = ref<Record<string, string>>({
  keyword: "",
  category: "",
  status: "",
});

const appliedFilters = ref<Record<string, string>>({
  keyword: "",
  category: "",
  status: "",
});

const crudOpen = ref(false);
const detailOpen = ref(false);
const importOpen = ref(false);
const actionOpen = ref(false);
const editingRow = ref<ShowcaseRow | null>(null);
const detailRow = ref<ShowcaseRow | null>(sampleRows.value[0] ?? null);
const crudSuccessMessage = ref("");
const importSuccessMessage = ref("");
const actionErrorMessage = ref("");
const actionSuccessMessage = ref("");
const uploaderFiles = ref<UploadFile[]>([]);
const uploaderRef = ref<InstanceType<typeof BaseUploader> | null>(null);
const crudForm = ref<Record<string, unknown>>({
  name: "",
  category: "CRUD",
  owner: "",
  status: "enabled",
  description: "",
  trackWorkflow: true,
});

const importPreviewColumns = ["name", "category", "owner", "status"];

const crudHighlights = computed(() => [
  "SchemaFilterBar",
  "SchemaListSection",
  "SchemaCrudModal",
  "SchemaDetailModal",
]);

const detailSignals = computed(() => [
  {
    key: "summary",
    label: t("platform.componentShowcase.overview.detail.summary"),
    value: "4",
  },
  {
    key: "section",
    label: t("platform.componentShowcase.overview.detail.section"),
    value: "2",
  },
  {
    key: "timeline",
    label: t("platform.componentShowcase.overview.detail.timeline"),
    value: "3",
  },
]);

const roundTwoStats = computed(() => [
  {
    key: "import",
    label: t("platform.componentShowcase.overview.workflow.import"),
    value: "CSV",
    note: t("platform.componentShowcase.overview.workflow.importNote"),
  },
  {
    key: "action",
    label: t("platform.componentShowcase.overview.workflow.action"),
    value: "Modal",
    note: t("platform.componentShowcase.overview.workflow.actionNote"),
  },
  {
    key: "diff",
    label: t("platform.componentShowcase.overview.workflow.diff"),
    value: "Audit",
    note: t("platform.componentShowcase.overview.workflow.diffNote"),
  },
]);

const feedbackMessage = computed(
  () => actionSuccessMessage.value || importSuccessMessage.value || "",
);

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("platform.componentShowcase.filters.keyword"),
    placeholder: t("platform.componentShowcase.filters.keywordPlaceholder"),
  },
  {
    key: "category",
    label: t("platform.componentShowcase.filters.category"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: "CRUD", value: "CRUD" },
      { label: "Workflow", value: "Workflow" },
      { label: "Dashboard", value: "Dashboard" },
    ],
  },
  {
    key: "status",
    label: t("platform.componentShowcase.filters.status"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("common.enabled"), value: "enabled" },
      { label: t("platform.componentShowcase.status.draft"), value: "draft" },
      { label: t("platform.componentShowcase.status.warning"), value: "warning" },
    ],
  },
]);

const filteredRows = computed(() => {
  const keyword = appliedFilters.value.keyword.trim().toLowerCase();
  const category = appliedFilters.value.category;
  const status = appliedFilters.value.status;

  return sampleRows.value.filter((row) => {
    const matchesKeyword =
      !keyword ||
      row.name.toLowerCase().includes(keyword) ||
      row.owner.toLowerCase().includes(keyword) ||
      row.id.toLowerCase().includes(keyword);
    const matchesCategory = !category || row.category === category;
    const matchesStatus = !status || row.status === status;
    return matchesKeyword && matchesCategory && matchesStatus;
  });
});

const selectedCount = computed(() => filteredRows.value.length);

const tableColumns = computed<SchemaTableColumn<ShowcaseRow>[]>(() => [
  {
    key: "name",
    label: t("platform.componentShowcase.table.name"),
    kind: "meta",
    strong: true,
    meta: (row) => `${row.id} · ${row.owner}`,
  },
  {
    key: "category",
    label: t("platform.componentShowcase.table.category"),
    kind: "tag",
  },
  {
    key: "status",
    label: t("platform.componentShowcase.table.status"),
    kind: "status",
    value: (row) => resolveStatusLabel(row.status),
    tone: (row) => resolveStatusTone(row.status),
  },
  {
    key: "updatedAt",
    label: t("platform.componentShowcase.table.updatedAt"),
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "280px",
    actions: [
      {
        key: "detail",
        label: t("platform.componentShowcase.actions.openDetail"),
        onClick: (row) => openDetailModal(row),
      },
      {
        key: "action",
        label: t("platform.componentShowcase.actions.openAction"),
        onClick: () => openActionModal(),
      },
      {
        key: "edit",
        label: t("common.edit"),
        buttonType: "primary",
        onClick: (row) => startEdit(row),
      },
    ],
  },
]);

const catalogItems = computed<CatalogItem[]>(() => [
  {
    key: "catalog-1",
    title: "SchemaCrudModal",
    tag: "Modal",
    status: t("platform.componentShowcase.catalog.ready"),
    tone: "success",
    description: t("platform.componentShowcase.catalog.crudDescription"),
    usage: "System / Plugin",
    target: "Create / Edit",
  },
  {
    key: "catalog-2",
    title: "SchemaImportModal",
    tag: "Import",
    status: t("platform.componentShowcase.catalog.recommended"),
    tone: "warning",
    description: t("platform.componentShowcase.catalog.importDescription"),
    usage: "Ledger / Batch",
    target: "CSV Import",
  },
  {
    key: "catalog-3",
    title: "AuditDiffViewer",
    tag: "Audit",
    status: t("platform.componentShowcase.catalog.home"),
    tone: "info",
    description: t("platform.componentShowcase.catalog.diffDescription"),
    usage: "Review / Approval",
    target: "Change Review",
  },
  {
    key: "catalog-4",
    title: "WorkbenchWidgetShell",
    tag: "Widget",
    status: t("platform.componentShowcase.catalog.ready"),
    tone: "success",
    description: t("platform.componentShowcase.catalog.widgetDescription"),
    usage: "Home / Dashboard",
    target: "Surface",
  },
]);

const catalogSchema = computed<SchemaCatalogCardSchema<CatalogItem>>(() => ({
  title: (item) => item.title,
  tag: (item) => item.tag,
  description: (item) => item.description,
  badge: {
    label: (item) => item.status,
    tone: (item) => item.tone,
    mode: "status",
  },
  metaFields: [
    {
      key: "usage",
      label: t("platform.componentShowcase.catalog.usage"),
      value: (item) => item.usage,
    },
    {
      key: "target",
      label: t("platform.componentShowcase.catalog.target"),
      value: (item) => item.target,
    },
  ],
}));

const statePills = computed(() => [
  { key: "enabled", label: t("common.enabled"), tone: "success" },
  {
    key: "draft",
    label: t("platform.componentShowcase.status.draft"),
    tone: "warning",
  },
  {
    key: "warning",
    label: t("platform.componentShowcase.status.warning"),
    tone: "danger",
  },
]);

const crudSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("platform.componentShowcase.crudModal.basicTitle"),
    description: t("platform.componentShowcase.crudModal.basicDescription"),
    fields: [
      {
        key: "name",
        label: t("platform.componentShowcase.crudModal.fields.name"),
        required: true,
        fullWidth: true,
      },
      {
        key: "category",
        label: t("platform.componentShowcase.crudModal.fields.category"),
        type: "select",
        options: [
          { label: "CRUD", value: "CRUD" },
          { label: "Workflow", value: "Workflow" },
          { label: "Dashboard", value: "Dashboard" },
        ],
      },
      {
        key: "status",
        label: t("platform.componentShowcase.crudModal.fields.status"),
        type: "select",
        options: [
          { label: t("common.enabled"), value: "enabled" },
          { label: t("platform.componentShowcase.status.draft"), value: "draft" },
          { label: t("platform.componentShowcase.status.warning"), value: "warning" },
        ],
      },
      {
        key: "owner",
        label: t("platform.componentShowcase.crudModal.fields.owner"),
      },
    ],
  },
  {
    key: "advanced",
    title: t("platform.componentShowcase.crudModal.advancedTitle"),
    description: t("platform.componentShowcase.crudModal.advancedDescription"),
    fields: [
      {
        key: "description",
        label: t("platform.componentShowcase.crudModal.fields.description"),
        type: "textarea",
        rows: 4,
        fullWidth: true,
      },
      {
        key: "trackWorkflow",
        label: t("platform.componentShowcase.crudModal.fields.trackWorkflow"),
        type: "checkbox",
        hint: t("platform.componentShowcase.crudModal.fields.trackWorkflowHint"),
        fullWidth: true,
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailRow.value) {
    return [];
  }

  return [
    {
      key: "name",
      label: t("platform.componentShowcase.table.name"),
      value: detailRow.value.name,
    },
    {
      key: "category",
      label: t("platform.componentShowcase.table.category"),
      value: detailRow.value.category,
    },
    {
      key: "status",
      label: t("platform.componentShowcase.table.status"),
      value: resolveStatusLabel(detailRow.value.status),
    },
    {
      key: "owner",
      label: t("platform.componentShowcase.table.owner"),
      value: detailRow.value.owner,
    },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailRow.value) {
    return [];
  }

  return [
    {
      key: "base",
      title: t("platform.componentShowcase.detailModal.sectionBase"),
      fields: [
        { key: "id", label: "ID", value: detailRow.value.id },
        {
          key: "updatedAt",
          label: t("platform.componentShowcase.table.updatedAt"),
          value: detailRow.value.updatedAt,
        },
      ],
    },
    {
      key: "guideline",
      title: t("platform.componentShowcase.detailModal.sectionGuideline"),
      fields: [
        {
          key: "rule1",
          label: t("platform.componentShowcase.detailModal.guidelineTitle"),
          value: t("platform.componentShowcase.detailModal.guidelineValue"),
        },
      ],
    },
  ];
});

const detailTimeline = computed<SchemaDetailTimelineItem[]>(() => [
  {
    key: "step-1",
    label: t("platform.componentShowcase.detailModal.timeline.design"),
    value: "SchemaListSection",
    description: t("platform.componentShowcase.detailModal.timeline.designDescription"),
    tone: "info",
  },
  {
    key: "step-2",
    label: t("platform.componentShowcase.detailModal.timeline.implement"),
    value: "SchemaCrudModal",
    description: t("platform.componentShowcase.detailModal.timeline.implementDescription"),
    tone: "success",
  },
  {
    key: "step-3",
    label: t("platform.componentShowcase.detailModal.timeline.verify"),
    value: "Regression",
    description: t("platform.componentShowcase.detailModal.timeline.verifyDescription"),
    tone: "warning",
  },
]);

const auditDiff = computed<DiffRecord>(() => ({
  status: { old: "draft", new: "enabled" },
  owner: { old: "Platform API", new: "Platform UI" },
  trackWorkflow: { old: false, new: true },
  description: {
    old: "仅支持表单展示",
    new: "补齐导入、动作确认、上传与差异展示能力",
  },
}));

const uploaderSummary = computed<SummaryMetric[]>(() => [
  {
    label: t("platform.componentShowcase.uploadSection.summary.files"),
    value: String(uploaderFiles.value.length),
  },
  {
    label: t("platform.componentShowcase.uploadSection.summary.success"),
    value: String(
      uploaderFiles.value.filter((item) => item.status === "success").length,
    ),
  },
  {
    label: t("platform.componentShowcase.uploadSection.summary.pending"),
    value: String(
      uploaderFiles.value.filter(
        (item) => item.status === "ready" || item.status === "uploading",
      ).length,
    ),
  },
]);

const actionSummary = computed<SummaryMetric[]>(() => [
  {
    label: t("platform.componentShowcase.actionModal.summary.scope"),
    value: "CMP-001 / CMP-003",
  },
  {
    label: t("platform.componentShowcase.actionModal.summary.impact"),
    value: t("platform.componentShowcase.actionModal.summary.impactValue"),
  },
  {
    label: t("platform.componentShowcase.actionModal.summary.audit"),
    value: t("platform.componentShowcase.actionModal.summary.auditValue"),
  },
]);

function resolveStatusTone(status: ShowcaseRow["status"]) {
  if (status === "enabled") return "success";
  if (status === "draft") return "warning";
  return "danger";
}

function resolveStatusLabel(status: ShowcaseRow["status"]) {
  if (status === "enabled") return t("common.enabled");
  if (status === "draft") return t("platform.componentShowcase.status.draft");
  return t("platform.componentShowcase.status.warning");
}

function applyFilters() {
  appliedFilters.value = { ...filters.value };
}

function resetFilters() {
  filters.value = { keyword: "", category: "", status: "" };
  appliedFilters.value = { ...filters.value };
}

function resetCrudForm() {
  crudForm.value = {
    name: "",
    category: "CRUD",
    owner: "",
    status: "enabled",
    description: "",
    trackWorkflow: true,
  };
  crudSuccessMessage.value = "";
}

function openCreateModal() {
  editingRow.value = null;
  resetCrudForm();
  crudOpen.value = true;
}

function startEdit(row: ShowcaseRow) {
  editingRow.value = row;
  crudForm.value = {
    name: row.name,
    category: row.category,
    owner: row.owner,
    status: row.status,
    description: `${row.name} - ${t("platform.componentShowcase.crudModal.mockDescriptionSuffix")}`,
    trackWorkflow: row.category === "Workflow",
  };
  crudSuccessMessage.value = "";
  crudOpen.value = true;
}

function closeCrudModal() {
  crudOpen.value = false;
}

function submitCrudForm() {
  crudSuccessMessage.value = t("platform.componentShowcase.crudModal.success");
}

function openDetailModal(row: ShowcaseRow) {
  detailRow.value = row;
  detailOpen.value = true;
}

function closeDetailModal() {
  detailOpen.value = false;
}

function openImportModal() {
  importSuccessMessage.value = "";
  importOpen.value = true;
}

function closeImportModal() {
  importOpen.value = false;
}

function validateImportRow(row: Record<string, unknown>) {
  if (!String(row.name ?? "").trim()) {
    return t("platform.componentShowcase.importSection.validation.nameRequired");
  }
  if (!String(row.owner ?? "").trim()) {
    return t("platform.componentShowcase.importSection.validation.ownerRequired");
  }
  return null;
}

function handleImportConfirm(rows: Record<string, unknown>[]) {
  importSuccessMessage.value = t(
    "platform.componentShowcase.importSection.success",
    { count: rows.length },
  );
}

function openActionModal() {
  actionErrorMessage.value = "";
  actionSuccessMessage.value = "";
  actionOpen.value = true;
}

function closeActionModal() {
  actionOpen.value = false;
}

function confirmActionModal() {
  actionSuccessMessage.value = t("platform.componentShowcase.actionModal.success");
  actionOpen.value = false;
}

function handleUploaderChange(files: UploadFile[]) {
  uploaderFiles.value = [...files];
}

function handleUploaderRemove() {
  uploaderFiles.value = uploaderRef.value?.fileList
    ? [...uploaderRef.value.fileList]
    : [];
}

function handleUploaderExceedSize(file: File) {
  actionErrorMessage.value = t(
    "platform.componentShowcase.uploadSection.exceedSize",
    { name: file.name },
  );
}

function simulateUploadProgress() {
  const files = uploaderRef.value?.fileList ?? [];
  files.forEach((_, index) => {
    uploaderRef.value?.updateFileStatus(index, "uploading", 45 + index * 10);
    uploaderRef.value?.updateFileStatus(index, "success", 100);
  });
  uploaderFiles.value = [...files];
}

function clearUploader() {
  uploaderRef.value?.clear();
  uploaderFiles.value = [];
}
</script>

<style scoped>
.component-showcase-page {
  display: grid;
  gap: 20px;
}

.showcase-doc-section {
  display: grid;
  gap: 16px;
}

.showcase-doc-head {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  gap: 14px;
  align-items: start;
}

.showcase-doc-index {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 42px;
  height: 42px;
  border-radius: 12px;
  background: color-mix(
    in srgb,
    var(--color-primary-500) 12%,
    var(--color-bg-surface) 88%
  );
  color: var(--color-primary-700);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.showcase-doc-copy {
  display: grid;
  gap: 6px;
}

.showcase-doc-copy h2,
.showcase-example-head h3 {
  margin: 0;
  color: var(--color-text-primary);
}

.showcase-doc-copy p,
.showcase-example-head p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.6;
}

.showcase-overview-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
}

.showcase-pattern-card {
  display: grid;
  gap: 14px;
  padding: 20px 22px;
  border: 1px solid color-mix(in srgb, var(--color-border-default) 90%, transparent);
  border-radius: 20px;
  background: linear-gradient(
    180deg,
    color-mix(in srgb, var(--color-bg-surface) 96%, var(--color-primary-100) 4%) 0%,
    color-mix(in srgb, var(--color-bg-surface) 90%, var(--color-primary-100) 10%) 100%
  );
}

.showcase-pattern-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.showcase-pattern-tag {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 0 10px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-primary-500) 12%, transparent);
  color: var(--color-primary-700);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.showcase-pattern-note {
  color: var(--color-text-muted);
  font-size: 12px;
}

.showcase-pattern-copy {
  display: grid;
  gap: 6px;
}

.showcase-pattern-copy h3 {
  margin: 0;
  color: var(--color-text-primary);
  font-size: 20px;
}

.showcase-pattern-copy p {
  margin: 0;
  color: var(--color-text-secondary);
  line-height: 1.7;
}

.showcase-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 20px;
  align-items: start;
}

.showcase-column {
  display: grid;
  gap: 20px;
}

.showcase-card-stack {
  display: grid;
  gap: 16px;
}

.showcase-example-block {
  display: grid;
  gap: 12px;
}

.showcase-demo-surface {
  padding: 18px;
  border: 1px solid color-mix(in srgb, var(--color-border-default) 88%, transparent);
  border-radius: 18px;
  background: color-mix(
    in srgb,
    var(--color-bg-surface) 86%,
    var(--color-primary-100) 14%
  );
}

.showcase-demo-surface-catalog {
  max-width: 1080px;
}

.showcase-demo-surface-catalog :deep(.catalog-grid) {
  grid-template-columns: repeat(2, minmax(260px, 360px));
  justify-content: start;
  gap: 18px;
}

.showcase-demo-surface-catalog :deep(.base-card) {
  min-height: 240px;
}

.showcase-demo-surface-catalog :deep(.catalog-topline) {
  gap: 18px;
}

.showcase-demo-surface-catalog :deep(.catalog-topline-main p) {
  line-height: 1.65;
}

.showcase-demo-surface-catalog :deep(.catalog-meta) {
  gap: 14px;
}

.showcase-demo-surface-catalog :deep(.catalog-meta div) {
  gap: 6px;
}

.showcase-example-head {
  display: grid;
  gap: 4px;
}

.showcase-pill-list {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.showcase-signal-grid,
.showcase-stat-grid,
.showcase-helper-list {
  display: grid;
  gap: 12px;
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.showcase-signal-card,
.showcase-stat-card,
.showcase-helper-card {
  display: grid;
  gap: 4px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(
    in srgb,
    var(--color-bg-surface) 94%,
    var(--color-primary-100) 6%
  );
}

.showcase-signal-card span,
.showcase-stat-card span,
.showcase-stat-card small,
.showcase-helper-card span {
  color: var(--color-text-secondary);
}

.showcase-signal-card strong,
.showcase-stat-card strong,
.showcase-helper-card strong {
  color: var(--color-text-primary);
  font-size: 20px;
}

.showcase-state-group,
.showcase-action-content {
  display: grid;
  gap: 16px;
}

.showcase-upload-footer,
.showcase-modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

@media (max-width: 900px) {
  .showcase-doc-head {
    grid-template-columns: minmax(0, 1fr);
  }

  .showcase-demo-surface-catalog :deep(.catalog-grid) {
    grid-template-columns: minmax(0, 1fr);
  }

  .showcase-signal-grid,
  .showcase-stat-grid,
  .showcase-helper-list {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
