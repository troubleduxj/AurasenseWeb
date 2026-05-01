<template>
  <WorkbenchWidgetShell
    eyebrow="Workbench"
    title="最近访问"
    description="来自框架层的路由访问记录，帮助用户快速回到最近操作页面。"
  >
    <div v-if="recentVisits.length > 0" class="recent-visit-list">
      <RouterLink
        v-for="visit in recentVisits"
        :key="visit.path"
        class="recent-visit-item"
        :to="visit.path"
      >
        <div class="recent-visit-item__topline">
          <div class="recent-visit-item__title">
            <Icon v-if="visit.icon" :icon="visit.icon" width="16" height="16" />
            <strong>{{ visit.title }}</strong>
          </div>
          <span class="recent-visit-item__time">{{ formatVisitTime(visit.visitedAt) }}</span>
        </div>
        <p>{{ visit.path }}</p>
      </RouterLink>
    </div>
    <div v-else class="base-banner base-banner-compact">
      <div class="base-banner-copy">
        <strong>最近访问尚未生成</strong>
        <p>继续浏览几个功能页面后，这里会自动沉淀你的常用访问轨迹。</p>
      </div>
    </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { Icon } from "@iconify/vue";

import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";
import {
  loadWorkbenchRecentVisits,
  WORKBENCH_RECENT_VISITS_UPDATED,
} from "@/features/workbench/recentVisits";
import { useAuthStore } from "@/store/auth";

const authStore = useAuthStore();
const refreshToken = ref(0);

const recentVisits = computed(() => {
  const _refreshToken = refreshToken.value;
  const userIdentity =
    authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
  void _refreshToken;
  return loadWorkbenchRecentVisits(userIdentity).slice(0, 6);
});

function handleRecentVisitsUpdated() {
  refreshToken.value += 1;
}

onMounted(() => {
  window.addEventListener(WORKBENCH_RECENT_VISITS_UPDATED, handleRecentVisitsUpdated);
});

onBeforeUnmount(() => {
  window.removeEventListener(WORKBENCH_RECENT_VISITS_UPDATED, handleRecentVisitsUpdated);
});

function formatVisitTime(value: string): string {
  const visitTime = Date.parse(value);
  if (Number.isNaN(visitTime)) {
    return "刚刚";
  }

  const diffMinutes = Math.max(0, Math.round((Date.now() - visitTime) / 60000));

  if (diffMinutes < 1) {
    return "刚刚";
  }

  if (diffMinutes < 60) {
    return `${diffMinutes} 分钟前`;
  }

  const diffHours = Math.floor(diffMinutes / 60);
  if (diffHours < 24) {
    return `${diffHours} 小时前`;
  }

  const diffDays = Math.floor(diffHours / 24);
  return `${diffDays} 天前`;
}
</script>

<style scoped>
.recent-visit-list {
  display: grid;
  gap: 12px;
}

.recent-visit-item {
  display: grid;
  gap: 8px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
  color: inherit;
  text-decoration: none;
  transition: transform 120ms ease, border-color 120ms ease, box-shadow 120ms ease;
}

.recent-visit-item:hover {
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--color-action-primary) 26%, var(--color-border-default));
  box-shadow: var(--shadow-soft);
}

.recent-visit-item__topline {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.recent-visit-item__title {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.recent-visit-item__title strong {
  color: var(--color-text-primary);
  font-size: 14px;
  line-height: 1.4;
}

.recent-visit-item__time,
.recent-visit-item p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
}

@media (max-width: 768px) {
  .recent-visit-item__topline {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
