<template>
  <WorkbenchWidgetShell
    eyebrow="Workbench"
    title="收藏入口"
    description="为高频页面提供固定入口，作为最近访问之外的长期快捷方式。"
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
        <p>{{ item.description || item.path }}</p>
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
  return loadWorkbenchFavorites(userIdentity).slice(0, 6);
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
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

.favorite-card {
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

.favorite-card:hover {
  transform: translateY(-1px);
  border-color: color-mix(in srgb, var(--color-action-primary) 26%, var(--color-border-default));
  box-shadow: var(--shadow-soft);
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

.favorite-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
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

@media (max-width: 768px) {
  .favorite-grid {
    grid-template-columns: 1fr;
  }

  .favorite-card__topline {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
