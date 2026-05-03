<template>
  <section class="welcome-widget" :class="{ 'welcome-widget-enterprise': isEnterprisePro }">
    <div class="welcome-widget__hero">
      <div class="welcome-widget__identity">
        <BaseAvatar :seed="displayName" :size="avatarSize" fallback="initials" />
        <div class="welcome-widget__copy">
          <p class="welcome-widget__eyebrow">Workbench</p>
          <h2 class="welcome-widget__greeting">{{ greeting }}，{{ displayName }}</h2>
          <p class="welcome-widget__subtitle">{{ weatherLikeLine }}</p>
        </div>
      </div>

      <div class="welcome-widget__summary">
        <div v-for="item in headerStats" :key="item.key" class="welcome-widget__summary-item">
          <span>{{ item.label }}</span>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";
import { useThemeContext } from "@monitor-platform/ui";

import BaseAvatar from "@/components/common/BaseAvatar.vue";
import {
  loadWorkbenchFavorites,
  WORKBENCH_FAVORITES_UPDATED,
} from "@/features/workbench/favorites";
import {
  loadWorkbenchRecentVisits,
  WORKBENCH_RECENT_VISITS_UPDATED,
} from "@/features/workbench/recentVisits";
import { usePlatformSignalOverview } from "@/features/system/composables/usePlatformSignalOverview";
import { useAuthStore } from "@/store/auth";

const { t } = useI18n();
const authStore = useAuthStore();
const { preset } = useThemeContext();
const isEnterprisePro = computed(() => preset.value === "enterprise-pro");
const refreshToken = ref(0);

const displayName = computed(() => authStore.displayName || t("common.userFallback", "用户"));
const userIdentity = computed(() =>
  authStore.currentUser?.id || authStore.currentUser?.username || "anonymous",
);

const greeting = computed(() => {
  const hour = new Date().getHours();
  if (hour < 12) return t("home.greeting.morning");
  if (hour < 18) return t("home.greeting.afternoon");
  return t("home.greeting.evening");
});

const avatarSize = computed(() => (isEnterprisePro.value ? 52 : 64));
const {
  unreadCount,
  highPriorityUnreadCount,
  issueCount,
  loadPlatformSignalOverview,
} = usePlatformSignalOverview();

const recentVisitCount = computed(() => {
  const token = refreshToken.value;
  void token;
  return loadWorkbenchRecentVisits(userIdentity.value).length;
});

const weatherLikeLine = computed(() => {
  if (highPriorityUnreadCount.value > 0) {
    return `当前有 ${highPriorityUnreadCount.value} 条高优先级提醒，建议先处理最重要的事项。`;
  }

  if (issueCount.value > 0) {
    return `平台当前存在 ${issueCount.value} 项风险信号，建议稍后进入系统看板进一步查看。`;
  }

  if (unreadCount.value > 0) {
    return `目前仍有 ${unreadCount.value} 条未读通知，今天可以先从待处理消息开始。`;
  }

  return "今天节奏平稳，适合从常用入口继续推进你的当前任务。";
});

const headerStats = computed(() => [
  {
    key: "projects",
    label: "最近访问",
    value: recentVisitCount.value.toLocaleString("zh-CN"),
  },
  {
    key: "pending",
    label: "待办",
    value: `${highPriorityUnreadCount.value}/${unreadCount.value}`,
  },
  {
    key: "messages",
    label: "消息",
    value: unreadCount.value.toLocaleString("zh-CN"),
  },
]);

function handleWorkbenchCollectionUpdated() {
  refreshToken.value += 1;
}

onMounted(() => {
  void loadPlatformSignalOverview();
  window.addEventListener(WORKBENCH_RECENT_VISITS_UPDATED, handleWorkbenchCollectionUpdated);
  window.addEventListener(WORKBENCH_FAVORITES_UPDATED, handleWorkbenchCollectionUpdated);
});

onBeforeUnmount(() => {
  window.removeEventListener(WORKBENCH_RECENT_VISITS_UPDATED, handleWorkbenchCollectionUpdated);
  window.removeEventListener(WORKBENCH_FAVORITES_UPDATED, handleWorkbenchCollectionUpdated);
});
</script>

<style scoped>
.welcome-widget {
  display: grid;
  gap: 18px;
  padding: 22px 26px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: var(--workbench-widget-radius, 22px);
  background:
    radial-gradient(circle at 88% 18%, color-mix(in srgb, var(--workbench-highlight-bg, rgba(47, 108, 174, 0.14)) 86%, transparent) 0%, transparent 24%),
    linear-gradient(135deg, color-mix(in srgb, var(--workbench-widget-bg, #fff) 96%, white) 0%, var(--workbench-panel-bg, #f7f9fc) 100%);
  box-shadow: var(--workbench-widget-shadow, var(--panel-shadow));
}

.welcome-widget-enterprise {
  padding: 18px 22px;
  border-color: rgba(206, 218, 232, 0.72);
  background:
    radial-gradient(circle at 86% 18%, rgba(37, 99, 235, 0.08) 0%, transparent 22%),
    linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 251, 255, 0.98) 100%);
  box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
}

.welcome-widget__hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.welcome-widget__identity {
  display: flex;
  align-items: center;
  gap: 18px;
  min-width: 0;
}

.welcome-widget__copy {
  display: grid;
  gap: 8px;
}

.welcome-widget__eyebrow {
  margin: 0;
  color: var(--workbench-accent-color, var(--color-action-primary));
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.welcome-widget__greeting {
  margin: 0;
  color: var(--color-text-primary);
  font-size: clamp(24px, 2.8vw, 36px);
  font-weight: 800;
  line-height: 1.08;
  letter-spacing: -0.02em;
}

.welcome-widget__subtitle {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.6;
}

.welcome-widget__summary {
  display: flex;
  align-items: center;
  gap: 28px;
  flex-wrap: wrap;
}

.welcome-widget__summary-item {
  display: grid;
  gap: 8px;
  justify-items: end;
}

.welcome-widget__summary-item span {
  color: var(--color-text-secondary);
  font-size: 12px;
}

.welcome-widget__summary-item strong {
  color: var(--color-text-primary);
  font-size: 18px;
  line-height: 1;
}

@media (max-width: 1100px) {
  .welcome-widget__hero {
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-widget__summary {
    gap: 20px;
  }
}

@media (max-width: 640px) {
  .welcome-widget {
    padding: 20px;
  }

  .welcome-widget__identity {
    align-items: flex-start;
  }

  .welcome-widget__greeting {
    font-size: 28px;
  }

  .welcome-widget__summary {
    width: 100%;
    justify-content: space-between;
  }

  .welcome-widget__summary-item {
    justify-items: start;
  }
}
</style>
