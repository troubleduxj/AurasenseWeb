<template>
  <section class="personal-summary-grid">
    <article
      v-for="card in personalCards"
      :key="card.key"
      class="personal-summary-card"
      :class="card.tone ? `personal-summary-card-${card.tone}` : ''"
    >
      <div class="personal-summary-card__topline">
        <span>{{ card.label }}</span>
        <Icon :icon="card.icon" width="18" height="18" />
      </div>
      <strong>{{ card.value }}</strong>
      <p>{{ card.note }}</p>
    </article>
  </section>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { Icon } from "@iconify/vue";
import { useI18n } from "vue-i18n";

import {
  loadWorkbenchFavorites,
  WORKBENCH_FAVORITES_UPDATED,
} from "@/features/workbench/favorites";
import {
  loadWorkbenchRecentVisits,
  type WorkbenchRecentVisit,
  WORKBENCH_RECENT_VISITS_UPDATED,
} from "@/features/workbench/recentVisits";
import { resolveWorkbenchRouteLabels } from "@/features/workbench/routeLabels";
import { usePlatformSignalOverview } from "@/features/system/composables/usePlatformSignalOverview";
import { useAuthStore } from "@/store/auth";

const { t, locale } = useI18n();
const authStore = useAuthStore();
const refreshToken = ref(0);

const userIdentity = computed(() =>
  authStore.currentUser?.id || authStore.currentUser?.username || "anonymous",
);

const {
  unreadCount,
  highPriorityUnreadCount,
  loadPlatformSignalOverview,
} = usePlatformSignalOverview();

const recentVisits = computed<WorkbenchRecentVisit[]>(() => {
  const token = refreshToken.value;
  void token;
  return loadWorkbenchRecentVisits(userIdentity.value).map((visit) => ({
    ...visit,
    ...resolveWorkbenchRouteLabels(visit.path, visit.title, visit.path),
  }));
});

const favoriteCount = computed(() => {
  const token = refreshToken.value;
  void token;
  return loadWorkbenchFavorites(userIdentity.value).length;
});

const recentVisitCount = computed(() => recentVisits.value.length);
const recentVisitPreview = computed(() => recentVisits.value.slice(0, 3).map(item => item.title));
const remainingRecentVisitCount = computed(() =>
  Math.max(recentVisitCount.value - recentVisitPreview.value.length, 0),
);
const recentVisitNote = computed(() => {
  if (recentVisitCount.value === 0) {
    return t("home.personal.recentVisitsEmpty");
  }

  const previewText = recentVisitPreview.value.join(" / ");
  if (remainingRecentVisitCount.value > 0) {
    return `${previewText} +${remainingRecentVisitCount.value}`;
  }

  return previewText;
});

const personalCards = computed(() => [
  {
    key: "recent-visits",
    label: t("home.personal.recentVisitsLabel"),
    value: recentVisitCount.value.toLocaleString(locale.value),
    note: recentVisitNote.value,
    icon: "carbon:time",
    tone: "primary",
  },
  {
    key: "favorites",
    label: t("home.personal.favoritesLabel"),
    value: favoriteCount.value.toLocaleString(locale.value),
    note: favoriteCount.value > 0 ? t("home.personal.favoritesReady") : t("home.personal.favoritesEmpty"),
    icon: "carbon:star",
    tone: "accent",
  },
  {
    key: "messages",
    label: t("home.personal.unreadMessagesLabel"),
    value: unreadCount.value.toLocaleString(locale.value),
    note: unreadCount.value > 0 ? t("home.personal.unreadMessagesReady") : t("home.personal.unreadMessagesEmpty"),
    icon: "carbon:notification",
    tone: "warning",
  },
  {
    key: "priority",
    label: t("home.personal.priorityLabel"),
    value: highPriorityUnreadCount.value.toLocaleString(locale.value),
    note: highPriorityUnreadCount.value > 0 ? t("home.personal.priorityReady") : t("home.personal.priorityEmpty"),
    icon: "carbon:task",
    tone: highPriorityUnreadCount.value > 0 ? "warning" : "success",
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
.personal-summary-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.personal-summary-card {
  display: grid;
  gap: 10px;
  min-height: 132px;
  padding: 16px 18px;
  border: 1px solid var(--color-border-default);
  border-radius: 18px;
  background: color-mix(in srgb, var(--color-bg-surface) 94%, transparent);
  box-shadow: var(--workbench-widget-shadow, var(--panel-shadow));
}

.personal-summary-card__topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  color: var(--color-text-secondary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.06em;
}

.personal-summary-card strong {
  color: var(--color-text-primary);
  font-size: clamp(24px, 1.9vw, 30px);
  line-height: 1.1;
}

.personal-summary-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.55;
}

.personal-summary-card-primary strong,
.personal-summary-card-primary :deep(svg) {
  color: var(--color-action-primary);
}

.personal-summary-card-accent strong,
.personal-summary-card-accent :deep(svg) {
  color: color-mix(in srgb, var(--color-action-primary) 78%, #7c3aed);
}

.personal-summary-card-warning strong,
.personal-summary-card-warning :deep(svg) {
  color: var(--color-status-warning);
}

.personal-summary-card-success strong,
.personal-summary-card-success :deep(svg) {
  color: var(--color-status-success);
}

.personal-summary-card-danger strong,
.personal-summary-card-danger :deep(svg) {
  color: var(--color-status-danger);
}

:global(:root[data-theme="enterprise-pro"] .personal-summary-card) {
  border-color: rgba(206, 218, 232, 0.72);
  background: linear-gradient(180deg, rgba(249, 251, 255, 0.98) 0%, rgba(255, 255, 255, 0.98) 100%);
  box-shadow: 0 10px 22px rgba(15, 23, 42, 0.06);
}

@media (max-width: 1100px) {
  .personal-summary-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .personal-summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
