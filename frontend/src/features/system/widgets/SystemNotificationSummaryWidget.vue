<template>
  <WorkbenchWidgetShell
    :eyebrow="t('home.workbench.notificationsEyebrow')"
    :title="t('home.workbench.notificationsTitle')"
    :description="t('home.workbench.notificationsDescription')"
    :link-label="t('home.workbench.openNotificationCenter')"
    link-to="/system/notification"
    :status-message="errorMessage || ''"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
    <div class="notification-overview-bar">
      <div class="notification-overview-copy">
        <strong>{{ focusStateLabel }}</strong>
        <span v-if="healthReasons.length">{{ healthReasons[0] }}</span>
        <span v-else-if="isInitialLoading">{{ t("home.workbench.notificationsLoading") }}</span>
        <span v-else>{{ t("home.workbench.notificationsSteady") }}</span>
      </div>
      <div class="notification-overview-metrics">
        <span>{{ t("home.workbench.notificationsUnread", { count: unreadCount }) }}</span>
        <span>{{ t("home.workbench.notificationsHighPriority", { count: highPriorityUnreadCount }) }}</span>
        <span>{{ t("home.workbench.notificationsIssues", { count: issueCount }) }}</span>
      </div>
    </div>

    <div class="notification-list-shell">
      <div class="widget-list">
        <article v-for="item in visibleNotifications" :key="item.id" class="widget-list-item">
          <div class="widget-list-topline">
            <strong>{{ item.title || t("notifications.title") }}</strong>
            <span class="priority-badge" :data-priority="normalizePriority(item.priority)">
              {{ formatPriority(item.priority) }}
            </span>
          </div>
          <p>{{ item.content }}</p>
          <div class="widget-list-meta">
            <div class="widget-list-meta__left">
              <span v-if="item.source_label" class="source-badge">{{ item.source_label }}</span>
              <span class="widget-meta">{{ formatDateTime(item.created_at) }}</span>
            </div>
            <a v-if="item.action_url" class="widget-action-link" :href="item.action_url">{{ t("home.workbench.handleAction") }}</a>
          </div>
        </article>
        <div v-if="!isInitialLoading && visibleNotifications.length === 0" class="empty-list-state">
          <span>{{ t("notifications.empty") }}</span>
        </div>
      </div>

      <div v-if="notifications.length > visibleNotifications.length" class="notification-list-footer">
        <span>{{ t("home.workbench.notificationsMore", { count: notifications.length - visibleNotifications.length }) }}</span>
        <RouterLink class="notification-list-footer__link" to="/system/notification">
          {{ t("home.workbench.viewAll") }}
        </RouterLink>
      </div>
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { RouterLink } from "vue-router";
import { useI18n } from "vue-i18n";

import { formatDateTime } from "@/features/monitor/formatters";
import { usePlatformSignalOverview } from "@/features/system/composables/usePlatformSignalOverview";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const { t } = useI18n();
const {
  loading,
  errorMessage,
  overview,
  unreadCount,
  highPriorityUnreadCount,
  issueCount,
  healthReasons,
  focusStateLabel,
  loadPlatformSignalOverview,
} = usePlatformSignalOverview();

const notifications = computed(() => overview.value?.notifications.recent ?? []);
const visibleNotifications = computed(() => notifications.value.slice(0, 4));
const isInitialLoading = computed(() => loading.value && !overview.value);

function normalizePriority(priority: string | null | undefined) {
  const value = (priority ?? "").toLowerCase();
  if (value === "high" || value === "critical" || value === "urgent") return "high";
  if (value === "medium") return "medium";
  if (value === "low") return "low";
  return "normal";
}

function formatPriority(priority: string | null | undefined) {
  const value = normalizePriority(priority);
  if (value === "high") return t("home.workbench.priority.high");
  if (value === "medium") return t("home.workbench.priority.medium");
  if (value === "low") return t("home.workbench.priority.low");
  return t("home.workbench.priority.normal");
}

onMounted(() => {
  void loadPlatformSignalOverview();
});
</script>

<style scoped>
.notification-overview-bar,
.widget-list-topline,
.widget-list-meta {
  display: flex;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
}

.notification-overview-bar {
  padding: 12px 14px;
  border-bottom: 1px solid color-mix(in srgb, var(--color-border-default) 82%, transparent);
  background:
    linear-gradient(90deg, color-mix(in srgb, var(--color-action-primary-soft) 44%, white) 0%, transparent 100%);
}

.notification-overview-copy {
  display: grid;
  gap: 4px;
  min-width: 0;
  flex: 1;
}

.notification-overview-copy strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.notification-overview-copy span,
.widget-list,
.widget-list-item p,
.widget-meta,
.empty-list-state {
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.55;
}

.widget-list {
  display: grid;
  gap: 12px;
}

.notification-list-shell {
  display: grid;
  gap: 12px;
  min-height: 0;
}

.notification-list-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-top: 8px;
  border-top: 1px solid color-mix(in srgb, var(--color-border-default) 70%, transparent);
  color: var(--color-text-secondary);
  font-size: 12px;
}

.notification-list-footer__link {
  color: var(--color-action-primary);
  font-weight: 700;
  text-decoration: none;
  white-space: nowrap;
}

.notification-overview-metrics {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.notification-overview-metrics span {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 0 10px;
  border: 1px solid color-mix(in srgb, var(--color-border-default) 80%, transparent);
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-bg-surface) 90%, transparent);
  color: var(--color-text-secondary);
  font-size: 12px;
  white-space: nowrap;
}

.widget-list-meta {
  flex-wrap: wrap;
}

.widget-list-meta__left {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.widget-list-item {
  display: grid;
  gap: 8px;
  padding: 14px 4px;
  border-bottom: 1px solid color-mix(in srgb, var(--color-border-default) 76%, transparent);
}

.widget-list-item:last-child {
  padding-bottom: 2px;
  border-bottom: none;
}

.widget-list-item p {
  margin: 0;
  display: -webkit-box;
  overflow: hidden;
  -webkit-box-orient: vertical;
  -webkit-line-clamp: 2;
}

.widget-list-topline strong {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.priority-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 52px;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.priority-badge[data-priority="high"] {
  background: color-mix(in srgb, var(--color-status-danger) 16%, transparent);
  color: var(--color-status-danger);
}

.priority-badge[data-priority="medium"] {
  background: color-mix(in srgb, var(--color-status-warning) 18%, transparent);
  color: var(--color-status-warning);
}

.priority-badge[data-priority="low"] {
  background: color-mix(in srgb, var(--color-status-info) 16%, transparent);
  color: var(--color-status-info);
}

.priority-badge[data-priority="normal"] {
  background: color-mix(in srgb, var(--color-border-default) 70%, transparent);
  color: var(--color-text-secondary);
}

.source-badge {
  display: inline-flex;
  align-items: center;
  min-height: 22px;
  padding: 0 8px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-action-primary-soft) 55%, white);
  color: var(--color-action-primary);
  font-size: 11px;
  font-weight: 700;
}

.widget-action-link {
  color: var(--color-action-primary);
  font-size: 12px;
  font-weight: 700;
  text-decoration: none;
}

.empty-list-state {
  padding: 12px 2px 0;
}

@media (max-width: 1024px) {
  .notification-overview-bar {
    flex-direction: column;
    align-items: flex-start;
  }

  .notification-overview-metrics {
    justify-content: flex-start;
  }

  .notification-list-footer {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
