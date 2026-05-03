<template>
  <WorkbenchWidgetShell
    eyebrow="Workbench"
    title="收藏入口"
    description="保留常用页面，作为稳定快捷入口。"
  >
    <div v-if="favoriteItems.length > 0" class="favorite-grid">
      <RouterLink
        v-for="item in favoriteItems"
        :key="item.path"
        class="favorite-card"
        :to="item.path"
      >
        <div class="favorite-card__topline">
          <div class="favorite-card__title">
            <Icon v-if="item.icon" :icon="item.icon" width="16" height="16" />
            <strong>{{ item.title }}</strong>
          </div>
          <button
            type="button"
            class="favorite-card__remove"
            title="取消收藏"
            @click.prevent.stop="removeFavorite(item.path)"
          >
            取消
          </button>
        </div>
        <span class="favorite-card__description">{{ item.description || item.path }}</span>
      </RouterLink>
    </div>
    <div v-else class="base-banner base-banner-compact">
      <div class="base-banner-copy">
        <strong>还没有收藏入口</strong>
        <p>顶部标签页已经支持“收藏当前页”，收藏后这里会长期保留高频页面入口。</p>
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
  loadWorkbenchFavorites,
  removeWorkbenchFavorite,
  WORKBENCH_FAVORITES_UPDATED,
} from "@/features/workbench/favorites";
import { useAuthStore } from "@/store/auth";

const authStore = useAuthStore();
const refreshToken = ref(0);

const favoriteItems = computed(() => {
  const currentRefreshToken = refreshToken.value;
  const userIdentity =
    authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
  void currentRefreshToken;
  return loadWorkbenchFavorites(userIdentity).slice(0, 4);
});

function handleFavoritesUpdated() {
  refreshToken.value += 1;
}

function removeFavorite(path: string) {
  const userIdentity =
    authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
  removeWorkbenchFavorite(userIdentity, path);
}

onMounted(() => {
  window.addEventListener(WORKBENCH_FAVORITES_UPDATED, handleFavoritesUpdated);
});

onBeforeUnmount(() => {
  window.removeEventListener(WORKBENCH_FAVORITES_UPDATED, handleFavoritesUpdated);
});
</script>

<style scoped>
.favorite-grid {
  display: grid;
  gap: 10px;
}

.favorite-card {
  display: grid;
  gap: 4px;
  padding: 10px 2px;
  border-bottom: 1px solid color-mix(in srgb, var(--color-border-default) 76%, transparent);
  color: inherit;
  text-decoration: none;
  transition: padding-left 120ms ease;
}

.favorite-card:last-child {
  border-bottom: none;
}

.favorite-card:hover {
  padding-left: 6px;
}

.favorite-card__topline {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: center;
}

.favorite-card__title {
  display: flex;
  align-items: center;
  gap: 10px;
  min-width: 0;
}

.favorite-card__title strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.favorite-card__description {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.favorite-card__remove {
  padding: 0;
  border: none;
  background: transparent;
  color: var(--color-text-muted);
  font-size: 12px;
  cursor: pointer;
}

.favorite-card__remove:hover {
  color: var(--color-status-danger);
}

:global(:root[data-theme="enterprise-pro"] .favorite-card__title strong) {
  font-size: 15px;
}

@media (max-width: 768px) {
  .favorite-card__topline {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
