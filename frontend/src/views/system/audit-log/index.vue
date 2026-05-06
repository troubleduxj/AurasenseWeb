<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.auditLog.title')"
      :description="t('system.auditLog.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard :label="t('system.auditLog.stats.events')" :value="totalLogs" :note="t('system.auditLog.stats.eventsNote')" tone="accent" />
      <MonitorStatCard :label="t('system.auditLog.stats.success')" :value="successCount" :note="t('system.auditLog.stats.successNote')" />
      <MonitorStatCard :label="t('system.auditLog.stats.failed')" :value="failedCount" :note="t('system.auditLog.stats.failedNote')" tone="warning" />
      <MonitorStatCard :label="t('system.auditLog.stats.authEvents')" :value="authEventCount" :note="t('system.auditLog.stats.authEventsNote')" />
      <MonitorStatCard :label="t('system.auditLog.stats.sessionEvents')" :value="sessionEventCount" :note="t('system.auditLog.stats.sessionEventsNote')" />
      <MonitorStatCard
        :label="t('system.auditLog.stats.revokeEvents')"
        :value="revokeEventCount"
        :note="t('system.auditLog.stats.revokeEventsNote')"
        tone="warning"
      />
    </div>

    <div v-if="copySuccessMessage" class="state-banner state-banner-success">{{ copySuccessMessage }}</div>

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
      :rows="logs"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.auditLog.loading')"
      :empty-text="t('system.auditLog.empty')"
      :row-key="(item) => item.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
      headerless
    />

    <SchemaDetailModal
      :open="Boolean(detailLog)"
      :eyebrow="t('system.auditLog.detail.eyebrow')"
      :title="t('system.auditLog.detail.title')"
      :description="t('system.auditLog.detail.description')"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template v-if="detailLog?.diff" #after>
        <div class="audit-diff-section">
          <h4 class="audit-diff-section__title">{{ t('system.auditLog.detail.diffTitle') }}</h4>
          <AuditDiffViewer :diff="detailLog.diff" />
        </div>
      </template>
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <button class="ghost-button" type="button" :disabled="!detailLog?.target_id" @click="copyCurrentTargetId">
            {{ t('system.auditLog.action.copyTargetId') }}
          </button>
          <button
            v-if="canViewSessions && detailLog?.target_type === 'session' && detailLog.target_id"
            class="ghost-button"
            type="button"
            @click="goToSession(detailLog)"
          >
            {{ t('system.auditLog.action.goToSession') }}
          </button>
          <button class="ghost-button" type="button" @click="jumpToCurrentFilter">{{ t('system.auditLog.action.backToFilter') }}</button>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";

import { fetchSystemAuditLogs, type SystemAuditLog } from "@/api/system/operations";
import AuditDiffViewer from "@/components/common/AuditDiffViewer.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";
import { hasPermission } from "@/features/system/access";
import { labelAuditAction, labelAuditModule, labelAuditTargetType } from "@/features/system/auditLabels";

interface AuditFilterState {
  module: string;
  action: string;
  status: string;
  actor: string;
  targetType: string;
  targetId: string;
  keyword: string;
}

const { t } = useI18n();
const route = useRoute();
const router = useRouter();

const loading = ref(true);
const errorMessage = ref("");
const logs = ref<SystemAuditLog[]>([]);
const totalLogs = ref(0);
const detailLog = ref<SystemAuditLog | null>(null);
const copySuccessMessage = ref("");
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("system.audit_log");

const filters = reactive<AuditFilterState>({
  module: "",
  action: "",
  status: "",
  actor: "",
  targetType: "",
  targetId: "",
  keyword: "",
});

const successCount = computed(() => logs.value.filter((item) => item.status === "success").length);
const failedCount = computed(() => logs.value.filter((item) => item.status === "failed").length);
const authEventCount = computed(() => logs.value.filter((item) => item.module === "auth").length);
const sessionEventCount = computed(() => logs.value.filter((item) => item.target_type === "session").length);
const revokeEventCount = computed(() => logs.value.filter((item) => item.action === "revoke").length);
const moduleOptions = computed(() => Array.from(new Set(logs.value.map((item) => item.module))).sort());
const actionOptions = computed(() => Array.from(new Set(logs.value.map((item) => item.action))).sort());
const targetTypeOptions = computed(() =>
  Array.from(new Set(logs.value.map((item) => item.target_type).filter((item): item is string => Boolean(item)))).sort(),
);
const canViewSessions = computed(() => hasPermission("system:session:view"));

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "module",
    label: t("system.auditLog.field.module"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...moduleOptions.value.map((item) => ({ label: labelAuditModule(item), value: item })),
    ],
  },
  {
    key: "action",
    label: t("system.auditLog.field.action"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...actionOptions.value.map((item) => ({ label: labelAuditAction(item), value: item })),
    ],
  },
  {
    key: "targetType",
    label: t("system.auditLog.field.targetType"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...targetTypeOptions.value.map((item) => ({ label: labelAuditTargetType(item), value: item })),
    ],
  },
  {
    key: "status",
    label: t("system.auditLog.field.status"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("system.auditLog.status.success"), value: "success" },
      { label: t("system.auditLog.status.failed"), value: "failed" },
    ],
  },
  {
    key: "actor",
    label: t("system.auditLog.field.actor"),
    placeholder: t("system.auditLog.placeholder.actor"),
  },
  {
    key: "targetId",
    label: t("system.auditLog.field.targetId"),
    placeholder: t("system.auditLog.placeholder.targetId"),
  },
  {
    key: "keyword",
    label: t("system.auditLog.field.keyword"),
    placeholder: t("system.auditLog.placeholder.keyword"),
  },
]);

const tableColumns = computed<SchemaTableColumn<SystemAuditLog>[]>(() => [
  {
    key: "createdAt",
    label: t("system.auditLog.field.time"),
    value: (item) => formatDateTime(item.created_at),
    width: "180px",
    cellClassName: "table-cell-nowrap",
  },
  {
    key: "module",
    label: t("system.auditLog.field.module"),
    value: (item) => labelAuditModule(item.module),
    width: "110px",
    cellClassName: "table-cell-compact",
  },
  {
    key: "action",
    label: t("system.auditLog.field.action"),
    value: (item) => labelAuditAction(item.action),
    width: "96px",
    cellClassName: "table-cell-compact",
  },
  {
    key: "actor",
    label: t("system.auditLog.field.actor"),
    value: (item) => item.actor_username || "-",
    width: "120px",
    cellClassName: "table-cell-nowrap",
  },
  {
    key: "target",
    label: t("system.auditLog.field.target"),
    kind: "meta",
    value: (item) => item.target_name || "-",
    meta: (item) => {
      const targetType = item.target_type ? labelAuditTargetType(item.target_type) : t("system.auditLog.noTargetType");
      const targetId = item.target_id || "-";
      return `${targetType} / ${targetId}`;
    },
    width: "220px",
    cellClassName: "table-cell-target",
  },
  {
    key: "status",
    label: t("system.auditLog.field.status"),
    kind: "status",
    value: (item) => statusLabel(item),
    tone: (item) => statusTone(item.status),
    align: "center",
    width: "136px",
  },
  {
    key: "ip",
    label: "IP",
    value: (item) => item.ip_address || "-",
    width: "110px",
    cellClassName: "table-cell-nowrap",
  },
  {
    key: "message",
    label: t("system.auditLog.field.message"),
    value: (item) => item.message || "-",
    width: "28%",
    cellClassName: "table-cell-message",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "110px",
    actions: [
      {
        key: "detail",
        label: t("common.detail"),
        onClick: (item) => openDetail(item),
      },
      {
        key: "session",
        label: t("system.auditLog.field.session"),
        visible: (item) => canViewSessions.value && item.target_type === "session" && Boolean(item.target_id),
        onClick: (item) => goToSession(item),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailLog.value) {
    return [];
  }

  return [
    { key: "createdAt", label: t("system.auditLog.field.time"), value: formatDateTime(detailLog.value.created_at) },
    { key: "module", label: t("system.auditLog.field.module"), value: labelAuditModule(detailLog.value.module) },
    { key: "action", label: t("system.auditLog.field.action"), value: labelAuditAction(detailLog.value.action) },
    { key: "status", label: t("system.auditLog.field.status"), value: statusLabel(detailLog.value) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailLog.value) {
    return [];
  }

  return [
    {
      key: "identity",
      title: t("system.auditLog.detail.identityTitle"),
      fields: [
        { key: "actor", label: t("system.auditLog.field.actor"), value: detailLog.value.actor_username || "-" },
        {
          key: "targetType",
          label: t("system.auditLog.field.targetType"),
          value: detailLog.value.target_type ? labelAuditTargetType(detailLog.value.target_type) : "-",
        },
        { key: "targetName", label: t("system.auditLog.field.targetName"), value: detailLog.value.target_name || "-" },
        { key: "targetId", label: t("system.auditLog.field.targetId"), value: detailLog.value.target_id || "-" },
      ],
    },
    {
      key: "payload",
      title: t("system.auditLog.detail.payloadTitle"),
      fields: [
        { key: "message", label: t("system.auditLog.field.message"), value: detailLog.value.message || "-" },
        { key: "ip", label: t("system.auditLog.field.ip"), value: detailLog.value.ip_address || "-" },
        {
          key: "detail",
          label: t("system.auditLog.field.detailJson"),
          value: formatJson(detailLog.value.detail),
          preformatted: true,
        },
      ],
    },
  ];
});

function applyFilterState(next: Record<string, string>) {
  filters.module = next.module ?? "";
  filters.action = next.action ?? "";
  filters.status = next.status ?? "";
  filters.actor = next.actor ?? "";
  filters.targetType = next.targetType ?? "";
  filters.targetId = next.targetId ?? "";
  filters.keyword = next.keyword ?? "";
  page.value = 1;
}

function statusTone(status: string): string {
  return status === "success" ? "online" : "alarm";
}

function statusLabel(item: SystemAuditLog): string {
  if (item.module === "auth" && item.action === "login" && item.status === "success") {
    return t("system.auditLog.status.loginSuccess");
  }
  if (item.module === "auth" && item.action === "login" && item.status === "failed") {
    return t("system.auditLog.status.loginFailed");
  }
  if (item.module === "auth" && item.action === "logout") {
    return t("system.auditLog.status.logout");
  }
  if (item.module === "system.session" && item.action === "revoke") {
    return t("system.auditLog.status.revoked");
  }

  return item.status === "success"
    ? t("system.auditLog.status.success")
    : item.status === "failed"
      ? t("system.auditLog.status.failed")
      : item.status;
}

function formatJson(value: Record<string, unknown>): string {
  return JSON.stringify(value ?? {}, null, 2);
}

function openDetail(item: SystemAuditLog) {
  detailLog.value = item;
}

function closeDetail() {
  detailLog.value = null;
}

async function copyTargetId(item: SystemAuditLog) {
  if (!item.target_id) {
    return;
  }

  await navigator.clipboard.writeText(item.target_id);
  copySuccessMessage.value = t("system.auditLog.copySuccess", { targetId: item.target_id });
  window.setTimeout(() => {
    copySuccessMessage.value = "";
  }, 2000);
}

async function copyCurrentTargetId() {
  if (!detailLog.value) {
    return;
  }

  await copyTargetId(detailLog.value);
}

function resetFilters() {
  filters.module = "";
  filters.action = "";
  filters.status = "";
  filters.actor = "";
  filters.targetType = "";
  filters.targetId = "";
  filters.keyword = "";
  page.value = 1;
  void loadWorkspace();
}

function syncFiltersFromQuery() {
  filters.module = typeof route.query.module === "string" ? route.query.module : "";
  filters.action = typeof route.query.action === "string" ? route.query.action : "";
  filters.status = typeof route.query.status === "string" ? route.query.status : "";
  filters.actor = typeof route.query.actor === "string" ? route.query.actor : "";
  filters.targetType = typeof route.query.target_type === "string" ? route.query.target_type : "";
  filters.targetId = typeof route.query.target_id === "string" ? route.query.target_id : "";
  filters.keyword = typeof route.query.keyword === "string" ? route.query.keyword : "";
}

function maybeOpenDetailFromQuery() {
  if (route.query.open_detail !== "true") {
    return;
  }

  const eventId = typeof route.query.event_id === "string" ? route.query.event_id : "";
  if (!eventId) {
    return;
  }

  const target = logs.value.find((item) => item.id === eventId);
  if (!target) {
    return;
  }

  detailLog.value = target;

  const nextQuery = { ...route.query };
  delete nextQuery.open_detail;
  delete nextQuery.event_id;

  void router.replace({
    path: route.path,
    query: nextQuery,
  });
}

function pushFilterQuery() {
  const query: Record<string, string> = {};

  if (filters.module) {
    query.module = filters.module;
  }
  if (filters.action) {
    query.action = filters.action;
  }
  if (filters.status) {
    query.status = filters.status;
  }
  if (filters.actor.trim()) {
    query.actor = filters.actor.trim();
  }
  if (filters.targetType) {
    query.target_type = filters.targetType;
  }
  if (filters.targetId.trim()) {
    query.target_id = filters.targetId.trim();
  }
  if (filters.keyword.trim()) {
    query.keyword = filters.keyword.trim();
  }

  void router.replace({ path: route.path, query });
}

function applyQuickModule(moduleName: string) {
  filters.module = moduleName;
  filters.action = "";
  filters.targetType = "";
  filters.targetId = "";
  page.value = 1;
  void loadWorkspace();
}

function applySessionEvents() {
  filters.module = "";
  filters.action = "";
  filters.targetType = "session";
  filters.targetId = "";
  page.value = 1;
  void loadWorkspace();
}

function applySessionRevokes() {
  filters.module = "system.session";
  filters.action = "revoke";
  filters.targetType = "session";
  filters.targetId = "";
  page.value = 1;
  void loadWorkspace();
}

function handlePageSizeChange(value: number) {
  pageSize.value = value;
  page.value = 1;
}

function goToSession(item: SystemAuditLog) {
  if (!item.target_id) {
    return;
  }

  void router.push({
    path: "/system/session",
    query: {
      target_id: item.target_id,
      open_detail: "true",
    },
  });
}

function jumpToCurrentFilter() {
  closeDetail();
  void router.replace({
    path: route.path,
    query: {
      ...route.query,
    },
  });
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  pushFilterQuery();

  try {
    const result = await fetchSystemAuditLogs({
      module: filters.module || undefined,
      action: filters.action || undefined,
      status: filters.status || undefined,
      actor: filters.actor.trim() || undefined,
      target_type: filters.targetType || undefined,
      target_id: filters.targetId.trim() || undefined,
      keyword: filters.keyword.trim() || undefined,
      page: page.value,
      page_size: pageSize.value,
    });
    logs.value = result.items;
    totalLogs.value = result.total;
    page.value = result.page;
    pageSize.value = result.page_size;
    maybeOpenDetailFromQuery();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.auditLog.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  syncFiltersFromQuery();
  void loadWorkspace();
});

watch(
  () => route.query,
  () => {
    syncFiltersFromQuery();
    page.value = 1;
  },
);

watch([page, pageSize], ([nextPage, nextPageSize], [prevPage, prevPageSize]) => {
  if (nextPage === prevPage && nextPageSize === prevPageSize) {
    return;
  }
  void loadWorkspace();
});
</script>

