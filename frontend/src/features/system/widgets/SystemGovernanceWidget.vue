<template>
  <WorkbenchWidgetShell
    :title="t('dashboard.widgets.systemGovernance.title')"
    :description="t('dashboard.widgets.systemGovernance.description')"
    :status-message="loading ? t('dashboard.widgets.systemGovernance.loading') : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <template #actions>
      <div class="widget-actions">
        <RouterLink v-if="canViewSessions" class="widget-link" to="/system/session">{{ t("dashboard.widgets.systemGovernance.links.sessions") }}</RouterLink>
        <RouterLink v-if="canViewAuditLog" class="widget-link" to="/system/audit-log">{{ t("dashboard.widgets.systemGovernance.links.auditLog") }}</RouterLink>
      </div>
    </template>

      <div class="summary-strip">
        <article v-if="canViewSessions" class="summary-card summary-card-accent">
          <label>{{ t("dashboard.widgets.systemGovernance.cards.activeSessions.label") }}</label>
          <strong>{{ activeSessionCount }}</strong>
          <p>{{ t("dashboard.widgets.systemGovernance.cards.activeSessions.note") }}</p>
        </article>
        <article v-if="canViewAuditLog" class="summary-card base-card-warning">
          <label>{{ t("dashboard.widgets.systemGovernance.cards.loginFailed.label") }}</label>
          <strong>{{ loginFailedCount }}</strong>
          <p>{{ t("dashboard.widgets.systemGovernance.cards.loginFailed.note") }}</p>
        </article>
        <article v-if="canViewAuditLog" class="summary-card">
          <label>{{ t("dashboard.widgets.systemGovernance.cards.revoked.label") }}</label>
          <strong>{{ revokedAuditCount }}</strong>
          <p>{{ t("dashboard.widgets.systemGovernance.cards.revoked.note") }}</p>
        </article>
      </div>

      <div class="governance-list">
        <div v-if="canViewSessions" class="governance-row">
          <strong>{{ t("dashboard.widgets.systemGovernance.rows.sessionState.label") }}</strong>
          <span>{{ t("dashboard.widgets.systemGovernance.rows.sessionState.value", { count: activeSessionCount }) }}</span>
        </div>
        <div v-if="canViewAuditLog" class="governance-row">
          <strong>{{ t("dashboard.widgets.systemGovernance.rows.authRisk.label") }}</strong>
          <span>{{ t("dashboard.widgets.systemGovernance.rows.authRisk.value", { failed: loginFailedCount, revoked: revokedAuditCount }) }}</span>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink } from "vue-router";

import { fetchWorkbenchOverview } from "@/api/system/workbench";
import { hasPermission } from "@/features/system/access";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const { t } = useI18n();
const canViewSessions = hasPermission("system:session:view");
const canViewAuditLog = hasPermission("system:audit-log:view");

const loading = ref(true);
const errorMessage = ref("");
const activeSessionCount = ref(0);
const loginFailedCount = ref(0);
const revokedAuditCount = ref(0);

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );

    activeSessionCount.value = canViewSessions ? Number(overview.sessions?.active_count ?? 0) : 0;
    loginFailedCount.value = canViewAuditLog ? Number(overview.audit?.failed_login_count ?? 0) : 0;
    revokedAuditCount.value = canViewAuditLog ? Number(overview.audit?.revoked_session_count ?? 0) : 0;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("dashboard.widgets.systemGovernance.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.widget-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.widget-link {
  color: var(--color-action-primary);
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
}

.governance-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.governance-row {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.governance-row strong {
  color: var(--color-text-primary);
}

.governance-row span {
  color: var(--color-text-secondary);
  font-size: 13px;
}

@media (max-width: 768px) {
  .governance-list {
    grid-template-columns: 1fr;
  }
}
</style>
