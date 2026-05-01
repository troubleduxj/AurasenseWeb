<template>
  <WorkbenchWidgetShell
    eyebrow="System"
    title="通知摘要"
    description="聚合系统提醒与未读消息，是工作台待办区的基础入口。"
    link-label="打开通知中心"
    link-to="/system/notification"
    :status-message="loading ? '正在加载通知数据...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
      <div class="summary-strip">
        <article class="summary-card summary-card-accent">
          <label>未读通知</label>
          <strong>{{ unreadCount }}</strong>
          <p>当前仍未处理的通知数量。</p>
        </article>
        <article class="summary-card">
          <label>最近消息</label>
          <strong>{{ notifications.length }}</strong>
          <p>当前面板展示的最近通知条数。</p>
        </article>
      </div>

      <div class="widget-list">
        <article v-for="item in notifications" :key="item.id" class="widget-list-item">
          <div class="widget-list-topline">
            <strong>{{ item.title || "系统通知" }}</strong>
            <span class="priority-badge" :data-priority="item.priority">{{ item.priority }}</span>
          </div>
          <p>{{ item.content }}</p>
          <span class="widget-meta">{{ formatDateTime(item.created_at) }}</span>
        </article>
        <div v-if="notifications.length === 0" class="empty-list-state">
          <span>当前暂无通知。</span>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";

import {
  fetchWorkbenchOverview,
  type WorkbenchNotificationDigestItem,
} from "@/api/system/workbench";
import { formatDateTime } from "@/features/monitor/formatters";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const loading = ref(true);
const errorMessage = ref("");
const unreadCount = ref(0);
const notifications = ref<WorkbenchNotificationDigestItem[]>([]);

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    notifications.value = overview.notifications.recent;
    unreadCount.value = overview.notifications.unread_count;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载通知摘要失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.widget-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.widget-list-item {
  display: grid;
  gap: 6px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.widget-list-item p,
.widget-meta {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.widget-list-topline {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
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
  text-transform: capitalize;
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

@media (max-width: 768px) {
  .widget-list {
    grid-template-columns: 1fr;
  }
}
</style>
