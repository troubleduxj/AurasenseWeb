<template>
  <WorkbenchWidgetShell
    eyebrow="System"
    title="会话与审计治理"
    description="用于承接平台安全治理、会话活跃度和审计异常摘要。"
    :status-message="loading ? '正在加载治理数据...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <template #actions>
      <div class="widget-actions">
        <RouterLink v-if="canViewSessions" class="widget-link" to="/system/session">会话管理</RouterLink>
        <RouterLink v-if="canViewAuditLog" class="widget-link" to="/system/audit-log">审计日志</RouterLink>
      </div>
    </template>

      <div class="summary-strip">
        <article v-if="canViewSessions" class="summary-card summary-card-accent">
          <label>活动会话</label>
          <strong>{{ activeSessionCount }}</strong>
          <p>当前仍处于活动中的用户会话数量。</p>
        </article>
        <article v-if="canViewAuditLog" class="summary-card base-card-warning">
          <label>登录失败</label>
          <strong>{{ loginFailedCount }}</strong>
          <p>近期审计样本中失败登录次数。</p>
        </article>
        <article v-if="canViewAuditLog" class="summary-card">
          <label>强制下线</label>
          <strong>{{ revokedAuditCount }}</strong>
          <p>近期会话治理中的强制下线次数。</p>
        </article>
      </div>

      <div class="governance-list">
        <div v-if="canViewSessions" class="governance-row">
          <strong>会话状态</strong>
          <span>{{ activeSessionCount }} 个活动会话正在运行</span>
        </div>
        <div v-if="canViewAuditLog" class="governance-row">
          <strong>认证风险</strong>
          <span>{{ loginFailedCount }} 次失败认证，{{ revokedAuditCount }} 次强制下线</span>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";

import { fetchWorkbenchOverview } from "@/api/system/workbench";
import { hasPermission } from "@/features/system/access";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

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
    errorMessage.value = error instanceof Error ? error.message : "加载治理摘要失败。";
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
