<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.session.title')"
      :description="t('system.session.description')"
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
      <MonitorStatCard :label="t('system.session.stats.total')" :value="summary.total" :note="t('system.session.stats.totalNote')" tone="accent" />
      <MonitorStatCard :label="t('system.session.stats.active')" :value="summary.active" :note="t('system.session.stats.activeNote')" />
      <MonitorStatCard :label="t('system.session.stats.revoked')" :value="summary.revoked" :note="t('system.session.stats.revokedNote')" tone="warning" />
      <MonitorStatCard :label="t('system.session.stats.expired')" :value="summary.expired" :note="t('system.session.stats.expiredNote')" />
      <MonitorStatCard :label="t('system.session.stats.loginEvents')" :value="auditSummary.login" :note="t('system.session.stats.loginEventsNote')" />
      <MonitorStatCard :label="t('system.session.stats.logoutEvents')" :value="auditSummary.logout" :note="t('system.session.stats.logoutEventsNote')" />
    </div>

    <div v-if="submitError" class="state-banner state-banner-error">{{ submitError }}</div>
    <div v-else-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>
    <div v-else-if="copySuccessMessage" class="state-banner state-banner-success">{{ copySuccessMessage }}</div>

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
      <MonitorSectionHeader
        :title="t('system.session.policy.title')"
        :description="t('system.session.policy.description')"
        :meta="t('system.session.policy.meta')"
      />

      <div class="catalog-grid session-policy-grid">
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.policy.timeout') }}</strong>
            <span class="catalog-tag">{{ sessionPolicy.timeoutHours }} {{ t('common.itemsUnit') }}</span>
          </div>
          <p>{{ t('system.session.policy.timeoutNote') }}</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.policy.idleTimeout') }}</strong>
            <span class="catalog-tag">{{ sessionPolicy.idleTimeoutMinutes }} {{ t('common.itemsUnit') }}</span>
          </div>
          <p>{{ t('system.session.policy.idleTimeoutNote') }}</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.policy.maxActive') }}</strong>
            <span class="catalog-tag">{{ sessionPolicy.maxActivePerUser }}</span>
          </div>
          <p>{{ t('system.session.policy.maxActiveNote') }}</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.policy.autoRefresh') }}</strong>
            <span class="catalog-tag">{{ autoRefreshEnabled ? t('system.session.policy.autoRefreshOn', { seconds: autoRefreshSeconds }) : t('system.session.policy.autoRefreshOff') }}</span>
          </div>
          <p>{{ t('system.session.policy.autoRefreshNote') }}</p>
        </article>
      </div>

    </section>

    <section class="page-card">
      <MonitorSectionHeader
        :title="t('system.session.listToolbar.title')"
        :description="t('system.session.listToolbar.description')"
        :meta="t('system.dept.list.recordCount', { count: totalSessions })"
      />

      <div class="session-quick-actions">
        <button class="ghost-button" type="button" @click="applyQuickStatus('active')">
          {{ t('system.session.statusLabel.active') }}
        </button>
        <button class="ghost-button" type="button" @click="applyQuickStatus('revoked')">
          {{ t('system.session.statusLabel.revoked') }}
        </button>
        <button class="ghost-button" type="button" @click="applyQuickStatus('closed')">
          {{ t('system.session.statusLabel.closed') }}
        </button>
        <button class="ghost-button" type="button" @click="applyCurrentScope">
          {{ t('system.session.scopeFilter.current') }}
        </button>
        <button class="ghost-button" type="button" :disabled="loading" @click="resetFilters">
          {{ t('common.reset') }}
        </button>
      </div>

      <SchemaListToolbar
        :selection-count="selectedSessionIds.length"
        :selection-unit="t('system.session.listToolbar.unit')"
      >
        <template #leading>
          <span class="session-toolbar-leading">{{ t('system.session.listToolbar.leading', { count: selectableSessionIds.length }) }}</span>
          <button
            class="ghost-button"
            type="button"
            :disabled="selectableSessionIds.length === 0"
            @click="toggleAllVisibleSessions"
          >
            {{ allVisibleSelected ? t('system.session.listToolbar.clearSelection') : t('system.session.listToolbar.selectVisible') }}
          </button>
        </template>

        <template #actions>
          <label class="inline-control">
            <input v-model="autoRefreshEnabled" type="checkbox" />
            <span>{{ t('system.session.listToolbar.autoRefresh') }}</span>
          </label>

          <label class="inline-control">
            <span>{{ t('system.session.listToolbar.interval') }}</span>
            <select v-model="autoRefreshSeconds" class="form-select compact-select">
              <option :value="15">{{ t('system.session.listToolbar.seconds', { n: 15 }) }}</option>
              <option :value="30">{{ t('system.session.listToolbar.seconds', { n: 30 }) }}</option>
              <option :value="60">{{ t('system.session.listToolbar.seconds', { n: 60 }) }}</option>
            </select>
          </label>

          <button class="ghost-button" type="button" :disabled="selectedSessionIds.length === 0" @click="clearSelectedSessions">
            {{ t('system.session.listToolbar.clearSelection') }}
          </button>
          <button
            v-if="canRevokeSession"
            class="danger-button"
            type="button"
            :disabled="selectedSessionIds.length === 0"
            @click="startBulkRevoke"
          >
            {{ t('system.session.listToolbar.bulkRevoke') }}
          </button>
        </template>
      </SchemaListToolbar>

      <SchemaDataTable
        :columns="tableColumns"
        :error-message="errorMessage"
        :loading="loading"
        :loading-text="t('system.session.loading')"
        :empty-text="t('system.session.empty')"
        :on-row-click="openDetail"
        row-key="id"
        paginated
        :page="sessionPage"
        :page-size="sessionPageSize"
        :page-size-options="sessionPageSizeOptions"
        :rows="displayedSessions"
        @update:page="sessionPage = $event"
        @update:page-size="handleSessionPageSizeChange"
      >
        <template #cell-select="{ row }">
          <input
            :checked="selectedSessionIds.includes(row.id)"
            :disabled="row.status !== 'active'"
            type="checkbox"
            @click.stop
            @change.stop="toggleSessionSelection(row.id)"
          />
        </template>

        <template #cell-user="{ row }">
          <strong>{{ row.display_name }}</strong>
          <div class="table-meta">{{ row.username }}</div>
        </template>

        <template #cell-status="{ row }">
          <div class="session-status-stack">
            <span class="status-pill" :data-status="statusTone(row)">
              {{ statusLabel(row) }}
            </span>
            <span v-if="row.is_current" class="catalog-tag">{{ t('system.session.scopeFilter.current') }}</span>
          </div>
        </template>

        <template #cell-client="{ row }">
          <strong>{{ row.ip_address || "-" }}</strong>
          <div class="table-meta">{{ compactUserAgent(row.user_agent) }}</div>
        </template>

        <template #cell-fingerprint="{ row }">
          <code class="value-preview">{{ row.session_key }}</code>
          <div class="table-meta">{{ compactToken(row.token_jti) }}</div>
        </template>
      </SchemaDataTable>
    </section>

    <section class="page-card">
      <MonitorSectionHeader
        :title="t('system.session.auditTrail.title')"
        :description="t('system.session.auditTrail.description')"
        :meta="t('system.dept.list.recordCount', { count: auditSummary.total })"
      />

      <div class="catalog-grid session-audit-grid">
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.auditTrail.loginEvents') }}</strong>
            <span class="catalog-tag">{{ auditSummary.login }}</span>
          </div>
          <p>{{ t('system.session.auditTrail.loginEventsNote') }}</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.auditTrail.logoutEvents') }}</strong>
            <span class="catalog-tag">{{ auditSummary.logout }}</span>
          </div>
          <p>{{ t('system.session.auditTrail.logoutEventsNote') }}</p>
        </article>
        <article class="catalog-card">
          <div class="catalog-topline">
            <strong>{{ t('system.session.auditTrail.revokeEvents') }}</strong>
            <span class="catalog-tag">{{ auditSummary.revoke }}</span>
          </div>
          <p>{{ t('system.session.auditTrail.revokeEventsNote') }}</p>
        </article>
        <button class="catalog-card catalog-card-button session-audit-link-card" type="button" @click="goToAuditLog">
          <div class="catalog-topline">
            <strong>{{ t('system.session.auditTrail.openAuditLog') }}</strong>
            <span class="catalog-tag">{{ t('system.session.auditTrail.go') }}</span>
          </div>
          <p>{{ t('system.session.auditTrail.logoutEventsNote') }}</p>
        </button>
      </div>
    </section>

    <SchemaDetailModal
      :open="Boolean(detailSession)"
      :eyebrow="t('system.session.eyebrow')"
      :title="t('system.session.detailTitle')"
      :description="t('system.session.detailDescription')"
      @close="closeDetail"
    >
      <SchemaDetailPanel
        :sections="detailSections"
        :summary-items="detailSummaryItems"
        :timelines="detailTimelineItems"
        :timeline-title="t('system.session.detailPanel.recentAuditTitle')"
      >
        <template #toolbar>
          <div class="page-toolbar detail-toolbar">
            <button class="ghost-button" type="button" @click="copySessionValue(t('system.session.detailField.sessionKey'), detailSession!.session_key)">
              {{ t('system.session.actionLabel.copySessionKey') }}
            </button>
            <button class="ghost-button" type="button" @click="copySessionValue(t('system.session.detailField.tokenJti'), detailSession!.token_jti)">
              {{ t('system.session.actionLabel.copyTokenJti') }}
            </button>
            <button class="ghost-button" type="button" @click="goToSessionAudit(detailSession!)">{{ t('system.session.actionLabel.viewAuditTrail') }}</button>
            <button class="ghost-button" type="button" :disabled="detailAuditLoading" @click="refreshDetailAudit">
              {{ detailAuditLoading ? t('common.loading') : t('system.session.actionLabel.refreshAudit') }}
            </button>
          </div>
        </template>
      </SchemaDetailPanel>

      <div v-if="detailAuditError" class="state-banner state-banner-error detail-state-banner">{{ detailAuditError }}</div>
      <div v-else-if="detailAuditLoading" class="state-banner detail-state-banner">{{ t('system.session.detailPanel.loadingAudit') }}</div>
      <div v-else-if="detailTimelineItems.length === 0" class="state-banner detail-state-banner">{{ t('system.session.detailPanel.noAuditEvents') }}</div>
    </SchemaDetailModal>

    <SchemaActionModal
      v-if="bulkModalOpen"
      :open="true"
      :eyebrow="t('system.session.eyebrow')"
      :title="t('system.session.bulkRevokeTitle')"
      :description="t('system.session.bulkRevokeDescription')"
      @close="closeBulkRevoke"
    >
      <form class="form-grid session-revoke-form" @submit.prevent="submitBulkRevoke">
        <article class="detail-card form-field-full session-revoke-summary-card">
          <span class="detail-label">{{ t('system.session.revokeForm.selectedSessions') }}</span>
          <strong>{{ selectedSessionIds.length }}</strong>
        </article>

        <label class="form-field form-field-full">
          <span class="form-label">{{ t('system.session.revokeForm.reasonLabel') }}</span>
          <textarea
            v-model="bulkRevokeReason"
            class="form-input form-textarea"
            :placeholder="t('system.session.revokeForm.reasonPlaceholder')"
            rows="4"
          />
        </label>

        <div class="form-actions form-field-full">
          <button class="danger-button" type="submit" :disabled="submitting">
            {{ submitting ? t('system.session.revokeForm.processing') : t('system.session.revokeForm.confirm') }}
          </button>
          <button class="ghost-button" type="button" :disabled="submitting" @click="closeBulkRevoke">{{ t('system.session.revokeForm.cancel') }}</button>
        </div>
      </form>
    </SchemaActionModal>

    <SchemaActionModal
      v-if="revokeTarget"
      :open="true"
      :eyebrow="t('system.session.eyebrow')"
      :title="t('system.session.revokeTitle')"
      :description="t('system.session.revokeDescription')"
      @close="closeRevoke"
    >
      <form class="form-grid session-revoke-form" @submit.prevent="submitRevoke">
        <article class="detail-card form-field-full session-revoke-summary-card">
          <span class="detail-label">{{ t('system.session.revokeForm.targetSession') }}</span>
          <strong>{{ revokeTarget.display_name }} / {{ revokeTarget.username }}</strong>
        </article>

        <label class="form-field form-field-full">
          <span class="form-label">{{ t('system.session.revokeForm.reasonLabel') }}</span>
          <textarea
            v-model="revokeReason"
            class="form-input form-textarea"
            :placeholder="t('system.session.revokeForm.reasonPlaceholder')"
            rows="4"
          />
        </label>

        <div class="form-actions form-field-full">
          <button class="danger-button" type="submit" :disabled="submitting">
            {{ submitting ? t('system.session.revokeForm.processing') : t('system.session.revokeForm.confirm') }}
          </button>
          <button class="ghost-button" type="button" :disabled="submitting" @click="closeRevoke">{{ t('system.session.revokeForm.cancel') }}</button>
        </div>
      </form>
    </SchemaActionModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useI18n } from "vue-i18n";

import { fetchSystemUsers, type SystemUser } from "@/api/system/management";
import { fetchSystemAuditLogs, fetchSystemConfigs, type SystemAuditLog, type SystemConfigEntry } from "@/api/system/operations";
import {
  bulkRevokeSystemSessions,
  fetchSystemSessions,
  revokeSystemSession,
  type SystemSession,
  type SystemSessionSummary,
} from "@/api/system/sessions";
import SchemaActionModal from "@/components/common/SchemaActionModal.vue";
import SchemaDataTable from "@/components/common/SchemaDataTable.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaDetailPanel from "@/components/common/SchemaDetailPanel.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListToolbar from "@/components/common/SchemaListToolbar.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem, SchemaDetailTimelineItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { formatDateTime } from "@/features/monitor/formatters";
import { hasPermission } from "@/features/system/access";
import { labelAuditAction, labelAuditModule } from "@/features/system/auditLabels";

const { t } = useI18n();

interface SessionFilterState {
  userId: string;
  status: string;
  keyword: string;
  scope: string;
  targetId: string;
}

interface SessionAuditSummary {
  total: number;
  login: number;
  logout: number;
  revoke: number;
}

const route = useRoute();
const router = useRouter();
const showSummaryCards = useSummaryCardVisibility("system.session");

const loading = ref(true);
const submitting = ref(false);
const errorMessage = ref("");
const submitError = ref("");
const submitSuccess = ref("");
const copySuccessMessage = ref("");
const sessions = ref<SystemSession[]>([]);
const totalSessions = ref(0);
const users = ref<SystemUser[]>([]);
const sessionConfigs = ref<SystemConfigEntry[]>([]);
const detailSession = ref<SystemSession | null>(null);
const detailAuditLogs = ref<SystemAuditLog[]>([]);
const detailAuditLoading = ref(false);
const detailAuditError = ref("");
const revokeTarget = ref<SystemSession | null>(null);
const bulkModalOpen = ref(false);
const bulkRevokeReason = ref("");
const selectedSessionIds = ref<string[]>([]);
const autoRefreshEnabled = ref(false);
const autoRefreshSeconds = ref(30);
const revokeReason = ref("");
const sessionPage = ref(1);
const sessionPageSize = ref(20);
const sessionPageSizeOptions = [10, 20, 30, 50];
const summary = ref<SystemSessionSummary>({
  total: 0,
  active: 0,
  revoked: 0,
  closed: 0,
  expired: 0,
});
const auditSummary = ref<SessionAuditSummary>({
  total: 0,
  login: 0,
  logout: 0,
  revoke: 0,
});

const filters = reactive<SessionFilterState>({
  userId: "",
  status: "",
  keyword: "",
  scope: "",
  targetId: "",
});

const canRevokeSession = computed(() => hasPermission("system:session:update"));
const userOptions = computed(() => users.value.filter((item) => item.is_active));
const selectableSessionIds = computed(() => sessions.value.filter((item) => item.status === "active").map((item) => item.id));
const allVisibleSelected = computed(
  () => selectableSessionIds.value.length > 0 && selectableSessionIds.value.every((item) => selectedSessionIds.value.includes(item)),
);
const displayedSessions = computed(() => sessions.value);
const sessionPolicy = computed(() => ({
  timeoutHours: getConfigNumber("security.session_timeout_hours", 8),
  idleTimeoutMinutes: getConfigNumber("security.session_idle_timeout_minutes", 30),
  maxActivePerUser: getConfigNumber("security.session_max_active_per_user", 3),
  autoRefreshSeconds: getConfigNumber("security.session_auto_refresh_seconds", 30),
}));

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "userId",
    label: t("system.session.field.user"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...userOptions.value.map((item) => ({
        label: `${item.display_name} (${item.username})`,
        value: item.id,
      })),
    ],
  },
  {
    key: "status",
    label: t("system.session.field.status"),
    type: "select",
    options: [
      { label: t("system.session.statusFilter.all"), value: "" },
      { label: t("system.session.statusLabel.active"), value: "active" },
      { label: t("system.session.statusLabel.revoked"), value: "revoked" },
      { label: t("system.session.statusLabel.closed"), value: "closed" },
    ],
  },
  {
    key: "targetId",
    label: t("system.session.field.targetId"),
    placeholder: "Exact session ID",
  },
  {
    key: "keyword",
    label: t("system.session.field.keyword"),
    placeholder: "Search IP, client, revoke reason, or session key",
    fullWidth: true,
  },
]);

const tableColumns = computed<SchemaTableColumn<SystemSession>[]>(() => [
  {
    key: "select",
    label: "",
    width: "52px",
    align: "center",
  },
  {
    key: "user",
    label: t("system.session.field.user"),
    width: "16%",
  },
  {
    key: "status",
    label: t("system.session.field.status"),
    width: "140px",
  },
  {
    key: "client",
    label: t("system.session.field.client"),
    width: "20%",
  },
  {
    key: "fingerprint",
    label: t("system.session.field.fingerprint"),
    width: "20%",
  },
  {
    key: "lastSeenAt",
    label: t("system.session.field.lastSeen"),
    value: (item) => formatDateTime(item.last_seen_at),
    width: "160px",
  },
  {
    key: "expiresAt",
    label: t("system.session.field.expiresAt"),
    value: (item) => formatDateTime(item.expires_at),
    width: "160px",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "180px",
    actions: [
      {
        key: "detail",
        label: t("common.detail"),
        onClick: (item) => openDetail(item),
      },
      {
        key: "revoke",
        label: t("system.session.actionLabel.revoke"),
        buttonType: "danger",
        visible: () => canRevokeSession.value,
        disabled: (item) => item.status !== "active",
        onClick: (item) => startRevoke(item),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailSession.value) {
    return [];
  }

  return [
    { key: "displayName", label: t("system.session.detailField.displayName"), value: detailSession.value.display_name },
    { key: "status", label: t("system.session.detailField.status"), value: statusLabel(detailSession.value) },
    { key: "createdAt", label: t("system.session.detailField.createdAt"), value: formatDateTime(detailSession.value.created_at) },
    { key: "lastSeenAt", label: t("system.session.detailField.lastSeenAt"), value: formatDateTime(detailSession.value.last_seen_at) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailSession.value) {
    return [];
  }

  return [
    {
      key: "identity",
      title: t("system.session.detailPanel.identityTitle"),
      fields: [
        { key: "username", label: t("system.session.detailField.username"), value: detailSession.value.username },
        { key: "ipAddress", label: t("system.session.detailField.ipAddress"), value: detailSession.value.ip_address || "-" },
        { key: "userAgent", label: t("system.session.detailField.userAgent"), value: detailSession.value.user_agent || "-" },
        { key: "isCurrent", label: t("system.session.detailField.isCurrent"), value: detailSession.value.is_current },
      ],
    },
    {
      key: "tracking",
      title: t("system.session.detailPanel.trackingTitle"),
      fields: [
        { key: "sessionKey", label: t("system.session.detailField.sessionKey"), value: detailSession.value.session_key },
        { key: "tokenJti", label: t("system.session.detailField.tokenJti"), value: detailSession.value.token_jti },
        { key: "expiresAt", label: t("system.session.detailField.expiresAt"), value: formatDateTime(detailSession.value.expires_at) },
        {
          key: "loggedOutAt",
          label: t("system.session.detailField.loggedOutAt"),
          value: detailSession.value.logged_out_at ? formatDateTime(detailSession.value.logged_out_at) : "-",
        },
        {
          key: "revokedAt",
          label: t("system.session.detailField.revokedAt"),
          value: detailSession.value.revoked_at ? formatDateTime(detailSession.value.revoked_at) : "-",
        },
        { key: "revokeReason", label: t("system.session.detailField.revokeReason"), value: detailSession.value.revoke_reason || "-" },
      ],
    },
  ];
});

const detailTimelineItems = computed<SchemaDetailTimelineItem[]>(() =>
  detailAuditLogs.value.map((item) => ({
    key: item.id,
    label: formatAuditLabel(item),
    value: formatDateTime(item.created_at),
    meta: item.status === "success" ? t("system.session.timelineMeta.success") : item.status === "failed" ? t("system.session.timelineMeta.failed") : item.status,
    description: formatAuditDescription(item),
    tone: auditTimelineTone(item),
    actions: [
      {
        key: "copy",
        label: t("system.session.actionLabel.copyEventId"),
        onClick: () => copyAuditEventId(item),
      },
      {
        key: "open",
        label: t("system.session.actionLabel.viewInAuditLog"),
        onClick: () => openAuditEventInLog(item),
      },
    ],
  })),
);

let autoRefreshTimer: number | null = null;

function applyFilterState(next: Record<string, string>) {
  filters.userId = next.userId ?? "";
  filters.status = next.status ?? "";
  filters.keyword = next.keyword ?? "";
  filters.scope = next.scope ?? filters.scope;
  filters.targetId = next.targetId ?? "";
  sessionPage.value = 1;
}

function handleSessionPageSizeChange(nextSize: number) {
  sessionPageSize.value = nextSize;
  sessionPage.value = 1;
}

function compactUserAgent(value: string | null): string {
  if (!value) {
    return "Unknown";
  }

  return value.length > 48 ? `${value.slice(0, 48)}...` : value;
}

function compactToken(value: string): string {
  return value.length > 24 ? `${value.slice(0, 24)}...` : value;
}

function getConfigNumber(key: string, fallback: number): number {
  const config = sessionConfigs.value.find((item) => item.key === key && item.enabled);
  if (!config) {
    return fallback;
  }

  const parsed = Number(config.value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

function statusTone(item: SystemSession): string {
  if (item.status === "revoked") {
    return "alarm";
  }
  if (item.status === "closed" || item.is_expired) {
    return "offline";
  }
  return "online";
}

function statusLabel(item: SystemSession): string {
  if (item.status === "revoked") {
    return t("system.session.statusLabel.revoked");
  }
  if (item.status === "closed") {
    return t("system.session.statusLabel.closed");
  }
  if (item.is_expired) {
    return t("system.session.statusLabel.expired");
  }
  return t("system.session.statusLabel.active");
}

function formatAuditLabel(item: SystemAuditLog): string {
  if (item.module === "auth" && item.action === "login" && item.status === "success") {
    return t("system.session.auditLabel.loginSuccess");
  }
  if (item.module === "auth" && item.action === "login" && item.status === "failed") {
    return t("system.session.auditLabel.loginFailed");
  }
  if (item.module === "auth" && item.action === "logout") {
    return t("system.session.auditLabel.logout");
  }
  if (item.module === "system.session" && item.action === "revoke") {
    return t("system.session.auditLabel.revoked");
  }
  return `${labelAuditModule(item.module)} / ${labelAuditAction(item.action)}`;
}

function formatAuditDescription(item: SystemAuditLog): string {
  const parts = [item.actor_username, item.ip_address, item.message].filter((value): value is string => Boolean(value && value.trim()));
  return parts.length > 0 ? parts.join(" · ") : t("system.session.auditDescriptionFallback");
}

function auditTimelineTone(item: SystemAuditLog): SchemaDetailTimelineItem["tone"] {
  if (item.module === "auth" && item.action === "login" && item.status === "failed") {
    return "alarm";
  }
  if (item.module === "system.session" && item.action === "revoke") {
    return "warning";
  }
  if (item.module === "auth" && item.action === "logout") {
    return "info";
  }
  if (item.module === "auth" && item.action === "login" && item.status === "success") {
    return "success";
  }
  return "default";
}

function openDetail(item: SystemSession) {
  detailSession.value = item;
}

function closeDetail() {
  detailSession.value = null;
  detailAuditLogs.value = [];
  detailAuditError.value = "";
}

async function copySessionValue(label: string, value: string) {
  await navigator.clipboard.writeText(value);
  copySuccessMessage.value = t("system.session.copied", { label, value });
  window.setTimeout(() => {
    if (copySuccessMessage.value === t("system.session.copied", { label, value })) {
      copySuccessMessage.value = "";
    }
  }, 2000);
}

async function copyAuditEventId(item: SystemAuditLog) {
  await copySessionValue(t("system.session.auditEventIdCopied"), item.id);
}

function openAuditEventInLog(item: SystemAuditLog) {
  void router.push({
    path: "/system/audit-log",
    query: {
      open_detail: "true",
      event_id: item.id,
      target_type: "session",
      target_id: item.target_id ?? detailSession.value?.id ?? "",
      module: item.module,
      action: item.action,
    },
  });
}

async function loadDetailAudit(sessionId: string) {
  detailAuditLoading.value = true;
  detailAuditError.value = "";
  detailAuditLogs.value = [];

  try {
    const result = await fetchSystemAuditLogs({
      target_type: "session",
      target_id: sessionId,
      page: 1,
      page_size: 10,
    });
    detailAuditLogs.value = result.items;
  } catch (error) {
    detailAuditError.value = error instanceof Error ? error.message : t("system.session.detailPanel.loadAuditError");
    detailAuditLogs.value = [];
  } finally {
    detailAuditLoading.value = false;
  }
}

function refreshDetailAudit() {
  if (!detailSession.value) {
    return;
  }
  void loadDetailAudit(detailSession.value.id);
}

function selectVisibleSessions() {
  selectedSessionIds.value = Array.from(new Set([...selectedSessionIds.value, ...selectableSessionIds.value]));
}

function clearSelectedSessions() {
  selectedSessionIds.value = [];
}

function toggleSessionSelection(sessionId: string) {
  selectedSessionIds.value = selectedSessionIds.value.includes(sessionId)
    ? selectedSessionIds.value.filter((item) => item !== sessionId)
    : [...selectedSessionIds.value, sessionId];
}

function toggleAllVisibleSessions() {
  if (allVisibleSelected.value) {
    selectedSessionIds.value = selectedSessionIds.value.filter((item) => !selectableSessionIds.value.includes(item));
    return;
  }
  selectVisibleSessions();
}

function startRevoke(item: SystemSession) {
  revokeTarget.value = item;
  revokeReason.value = "";
  submitError.value = "";
}

function closeRevoke() {
  revokeTarget.value = null;
  revokeReason.value = "";
}

function startBulkRevoke() {
  bulkModalOpen.value = true;
  bulkRevokeReason.value = "";
  submitError.value = "";
}

function closeBulkRevoke() {
  bulkModalOpen.value = false;
  bulkRevokeReason.value = "";
}

function applyQuickStatus(status: string) {
  filters.scope = "";
  filters.targetId = "";
  filters.status = status;
  sessionPage.value = 1;
  void loadWorkspace();
}

function applyCurrentScope() {
  filters.scope = "current";
  filters.targetId = "";
  filters.status = "active";
  sessionPage.value = 1;
  void loadWorkspace();
}

function resetFilters() {
  filters.userId = "";
  filters.status = "";
  filters.keyword = "";
  filters.scope = "";
  filters.targetId = "";
  sessionPage.value = 1;
  void loadWorkspace();
}

function goToAuditLog() {
  void router.push({
    path: "/system/audit-log",
    query: {
      target_type: "session",
    },
  });
}

function goToSessionAudit(item: SystemSession) {
  void router.push({
    path: "/system/audit-log",
    query: {
      target_type: "session",
      target_id: item.id,
    },
  });
}

function syncFiltersFromQuery() {
  filters.userId = typeof route.query.user_id === "string" ? route.query.user_id : "";
  filters.status = typeof route.query.status === "string" ? route.query.status : "";
  filters.keyword = typeof route.query.keyword === "string" ? route.query.keyword : "";
  filters.scope = typeof route.query.scope === "string" ? route.query.scope : "";
  filters.targetId = typeof route.query.target_id === "string" ? route.query.target_id : "";
}

function pushFilterQuery() {
  const query: Record<string, string> = {};

  if (filters.userId) {
    query.user_id = filters.userId;
  }
  if (filters.status) {
    query.status = filters.status;
  }
  if (filters.keyword.trim()) {
    query.keyword = filters.keyword.trim();
  }
  if (filters.scope) {
    query.scope = filters.scope;
  }
  if (filters.targetId.trim()) {
    query.target_id = filters.targetId.trim();
  }
  if (route.query.open_detail === "true") {
    query.open_detail = "true";
  }

  void router.replace({ path: route.path, query });
}

function maybeOpenDetailFromQuery() {
  if (route.query.open_detail !== "true") {
    return;
  }

  const targetId = typeof route.query.target_id === "string" ? route.query.target_id : "";
  if (!targetId) {
    return;
  }

  const target = sessions.value.find((item) => item.id === targetId);
  if (!target) {
    return;
  }

  detailSession.value = target;
  const nextQuery = { ...route.query };
  delete nextQuery.open_detail;

  void router.replace({
    path: route.path,
    query: nextQuery,
  });
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  pushFilterQuery();

  try {
    const [result, auditLogResult] = await Promise.all([
      fetchSystemSessions({
        user_id: filters.userId || undefined,
        status: filters.status || undefined,
        session_id: filters.targetId.trim() || undefined,
        keyword: filters.keyword.trim() || undefined,
        current_only: filters.scope === "current",
        page: sessionPage.value,
        page_size: sessionPageSize.value,
      }),
      fetchSystemAuditLogs({
        target_type: "session",
        page: 1,
        page_size: 200,
      }),
    ]);
    const auditLogs = auditLogResult.items;

    sessions.value = result.items;
    totalSessions.value = result.total;
    sessionPage.value = result.page;
    sessionPageSize.value = result.page_size;
    selectedSessionIds.value = selectedSessionIds.value.filter((item) => result.items.some((session) => session.id === item));
    summary.value = result.summary;
    auditSummary.value = {
      total: auditLogResult.total,
      login: auditLogs.filter((item) => item.module === "auth" && item.action === "login" && item.status === "success").length,
      logout: auditLogs.filter((item) => item.module === "auth" && item.action === "logout").length,
      revoke: auditLogs.filter((item) => item.module === "system.session" && item.action === "revoke").length,
    };

    if (detailSession.value) {
      detailSession.value = result.items.find((item) => item.id === detailSession.value?.id) ?? detailSession.value;
    }

    maybeOpenDetailFromQuery();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.session.loadError");
  } finally {
    loading.value = false;
  }
}

async function loadSupportData() {
  try {
    const [userRows, configRows] = await Promise.all([
      hasPermission("system:user:view") ? fetchSystemUsers() : Promise.resolve([]),
      hasPermission("system:config:view")
        ? fetchSystemConfigs({ category: "security", keyword: "session" })
        : Promise.resolve([]),
    ]);

    users.value = userRows;
    sessionConfigs.value = configRows;
    autoRefreshSeconds.value = sessionPolicy.value.autoRefreshSeconds;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.session.loadError");
  }
}

async function submitRevoke() {
  if (!revokeTarget.value) {
    return;
  }

  submitting.value = true;
  submitError.value = "";
  submitSuccess.value = "";

  try {
    const revoked = await revokeSystemSession(revokeTarget.value.id, {
      reason: revokeReason.value.trim() || null,
    });
    await loadWorkspace();
    closeRevoke();
    submitSuccess.value = t("system.session.success.revoked", { key: revoked.session_key });
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.session.saveError");
  } finally {
    submitting.value = false;
  }
}

async function submitBulkRevoke() {
  if (selectedSessionIds.value.length === 0) {
    return;
  }

  submitting.value = true;
  submitError.value = "";
  submitSuccess.value = "";

  try {
    const result = await bulkRevokeSystemSessions({
      session_ids: selectedSessionIds.value,
      reason: bulkRevokeReason.value.trim() || null,
    });
    await loadWorkspace();
    closeBulkRevoke();
    clearSelectedSessions();
    submitSuccess.value =
      result.skipped_count > 0
        ? t("system.session.success.bulkRevokedWithSkipped", { revoked: result.revoked_count, skipped: result.skipped_count })
        : t("system.session.success.bulkRevoked", { count: result.revoked_count });
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.session.saveError");
  } finally {
    submitting.value = false;
  }
}

function startAutoRefresh() {
  stopAutoRefresh();
  if (!autoRefreshEnabled.value) {
    return;
  }
  autoRefreshTimer = window.setInterval(() => {
    void loadWorkspace();
  }, Math.max(15, autoRefreshSeconds.value) * 1000);
}

function stopAutoRefresh() {
  if (autoRefreshTimer !== null) {
    window.clearInterval(autoRefreshTimer);
    autoRefreshTimer = null;
  }
}

onMounted(() => {
  syncFiltersFromQuery();
  void loadSupportData();
  void loadWorkspace();
});

onBeforeUnmount(() => {
  stopAutoRefresh();
});

watch(
  () => route.query,
  () => {
    syncFiltersFromQuery();
    sessionPage.value = 1;
  },
);

watch([autoRefreshEnabled, autoRefreshSeconds], () => {
  startAutoRefresh();
});

watch([sessionPage, sessionPageSize], ([page, pageSize], [prevPage, prevPageSize]) => {
  if (page === prevPage && pageSize === prevPageSize) {
    return;
  }
  void loadWorkspace();
});

watch(
  detailSession,
  (value) => {
    if (!value) {
      detailAuditLogs.value = [];
      detailAuditError.value = "";
      detailAuditLoading.value = false;
      return;
    }
    void loadDetailAudit(value.id);
  },
);
</script>

