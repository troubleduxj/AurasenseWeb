<template>
  <div
    class="app-layout"
    :class="{
      'app-layout-sidebar-collapsed': sidebarCollapsed,
      'app-layout-hide-nav-icons': !navigationSettings.show_item_icon,
      'app-layout-hide-nav-groups': !showGroupedNavigation,
    }"
  >
    <aside class="shell-sidebar" :class="{ 'shell-sidebar-collapsed': sidebarCollapsed }">
      <div class="sidebar-hero">
        <div class="brand-panel">
          <button
            class="brand-mark brand-toggle"
            type="button"
            :aria-expanded="String(!sidebarCollapsed)"
            :aria-label="sidebarCollapsed ? t('layout.expandSidebar') : t('layout.collapseSidebar')"
            :title="sidebarCollapsed ? t('layout.expandSidebar') : t('layout.collapseSidebar')"
            @click="toggleSidebar"
          >
            <img src="/aurasense-logo.svg" class="brand-mark-logo" alt="" />
          </button>
          <div v-show="!sidebarCollapsed" class="brand-copy">
            <div class="brand-title">AuraSense Web</div>
          </div>
        </div>
      </div>

      <div class="shell-sidebar-scroll">
        <section
          v-for="section in sidebarSections"
          :key="section.key"
          class="nav-group"
          :class="{ 'nav-group-single': isSingleItemSection(section) }"
        >
          <RouterLink
            v-if="isSingleItemSection(section)"
            class="nav-group-head nav-group-link"
            :to="section.items[0].path"
            :title="section.items[0].title"
          >
            <span class="nav-group-head-main">
              <span v-if="navigationSettings.show_item_icon" class="nav-group-head-icon" aria-hidden="true">
                <Icon :icon="resolveSidebarIconName(resolveSectionIcon(section)) ?? 'carbon:dot-mark'" width="18" height="18" />
              </span>
              <span v-show="!sidebarCollapsed" class="nav-group-head-title">{{ section.title }}</span>
            </span>
          </RouterLink>

          <button
            v-else
            v-show="!sidebarCollapsed && showGroupedNavigation"
            class="nav-group-head nav-group-toggle"
            type="button"
            :aria-expanded="String(isSectionExpanded(section.key))"
            @click="toggleSection(section.key)"
          >
            <span class="nav-group-head-main">
              <span v-if="navigationSettings.show_item_icon" class="nav-group-head-icon" aria-hidden="true">
                <Icon :icon="resolveSidebarIconName(resolveSectionIcon(section)) ?? 'carbon:dot-mark'" width="18" height="18" />
              </span>
              <span class="nav-group-head-title">{{ section.title }}</span>
            </span>
            <span class="nav-toggle-arrow" :class="{ 'nav-toggle-arrow-expanded': isSectionExpanded(section.key) }">
              &rsaquo;
            </span>
          </button>

          <nav
            v-if="!isSingleItemSection(section)"
            v-show="sidebarCollapsed || !showGroupedNavigation || isSectionExpanded(section.key)"
            class="nav-list"
            :class="{ 'nav-list-tree': !sidebarCollapsed && showGroupedNavigation }"
          >
            <RouterLink
              v-for="item in section.items"
              :key="item.key"
              class="nav-link"
              :to="item.path"
              :title="item.title"
            >
              <span v-if="navigationSettings.show_item_icon" class="nav-link-icon" aria-hidden="true">
                <svg v-if="resolveNavIcon(item) === 'dashboard'" viewBox="0 0 16 16" fill="none">
                  <path d="M2.5 8.25L8 3L13.5 8.25" />
                  <path d="M4 7.25V13H12V7.25" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'pulse'" viewBox="0 0 16 16" fill="none">
                  <path d="M2 8H4.5L6.25 4.75L8.4 11.25L10.1 7H14" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'history'" viewBox="0 0 16 16" fill="none">
                  <path d="M3.5 4.5V1.75" />
                  <path d="M3.5 4.5H6.25" />
                  <path d="M3.9 4.3A5.25 5.25 0 1 1 2.75 8" />
                  <path d="M8 5.25V8L9.9 9.4" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'device'" viewBox="0 0 16 16" fill="none">
                  <rect x="3" y="2.5" width="10" height="11" rx="2" />
                  <path d="M6 5.5H10" />
                  <path d="M6 8H10" />
                  <path d="M6 10.5H8.75" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'layers'" viewBox="0 0 16 16" fill="none">
                  <path d="M8 2.5L13 5.25L8 8L3 5.25L8 2.5Z" />
                  <path d="M13 8.25L8 11L3 8.25" />
                  <path d="M13 11L8 13.5L3 11" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'field'" viewBox="0 0 16 16" fill="none">
                  <rect x="2.5" y="3" width="11" height="10" rx="2" />
                  <path d="M5.5 3V13" />
                  <path d="M2.5 6.5H13.5" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'database'" viewBox="0 0 16 16" fill="none">
                  <ellipse cx="8" cy="4" rx="4.75" ry="2.25" />
                  <path d="M3.25 4V8.5C3.25 9.75 5.38 10.75 8 10.75C10.62 10.75 12.75 9.75 12.75 8.5V4" />
                  <path d="M3.25 8.25V12C3.25 13.25 5.38 14.25 8 14.25C10.62 14.25 12.75 13.25 12.75 12V8.25" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'alarm'" viewBox="0 0 16 16" fill="none">
                  <path d="M8 2.5L13.25 12.5H2.75L8 2.5Z" />
                  <path d="M8 6V8.75" />
                  <path d="M8 11.1V11.25" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'rule'" viewBox="0 0 16 16" fill="none">
                  <path d="M3 4.5H13" />
                  <path d="M3 8H9.5" />
                  <path d="M3 11.5H11" />
                  <path d="M11.5 7L13.5 8.75L11.5 10.5" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'chart'" viewBox="0 0 16 16" fill="none">
                  <path d="M2.5 13.5H13.5" />
                  <path d="M4.5 12V8.5" />
                  <path d="M8 12V5" />
                  <path d="M11.5 12V7" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'users'" viewBox="0 0 16 16" fill="none">
                  <path d="M6 7.25A2.25 2.25 0 1 0 6 2.75A2.25 2.25 0 0 0 6 7.25Z" />
                  <path d="M2.75 12.75C2.75 10.96 4.21 9.5 6 9.5C7.79 9.5 9.25 10.96 9.25 12.75" />
                  <path d="M10.5 7.75A1.75 1.75 0 1 0 10.5 4.25A1.75 1.75 0 0 0 10.5 7.75Z" />
                  <path d="M9.75 9.9C11.14 10.11 12.25 11.29 12.25 12.75" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'key'" viewBox="0 0 16 16" fill="none">
                  <circle cx="5.25" cy="7.75" r="2.25" />
                  <path d="M7.25 7.75H13.5" />
                  <path d="M10.25 7.75V10" />
                  <path d="M12 7.75V9.25" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'menu'" viewBox="0 0 16 16" fill="none">
                  <path d="M3 4.5H13" />
                  <path d="M3 8H13" />
                  <path d="M3 11.5H13" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'book'" viewBox="0 0 16 16" fill="none">
                  <path d="M4 3.25H11.5C12.33 3.25 13 3.92 13 4.75V12.75H5.25C4.56 12.75 4 12.19 4 11.5V3.25Z" />
                  <path d="M4 11.5C4 10.81 4.56 10.25 5.25 10.25H13" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'settings'" viewBox="0 0 16 16" fill="none">
                  <path d="M8 5.5A2.5 2.5 0 1 0 8 10.5A2.5 2.5 0 0 0 8 5.5Z" />
                  <path d="M8 2.5V4" />
                  <path d="M8 12V13.5" />
                  <path d="M13.5 8H12" />
                  <path d="M4 8H2.5" />
                  <path d="M11.89 4.11L10.83 5.17" />
                  <path d="M5.17 10.83L4.11 11.89" />
                  <path d="M11.89 11.89L10.83 10.83" />
                  <path d="M5.17 5.17L4.11 4.11" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'plugin'" viewBox="0 0 16 16" fill="none">
                  <path d="M6.5 2.75V5.25" />
                  <path d="M9.5 2.75V5.25" />
                  <path d="M5.25 5.25H10.75C11.72 5.25 12.5 6.03 12.5 7V8.5H10.5V10.5H12.5V12C12.5 12.97 11.72 13.75 10.75 13.75H5.25C4.28 13.75 3.5 12.97 3.5 12V10.5H5.5V8.5H3.5V7C3.5 6.03 4.28 5.25 5.25 5.25Z" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'bell'" viewBox="0 0 16 16" fill="none">
                  <path d="M8 13.5C8.83 13.5 9.5 12.83 9.5 12H6.5C6.5 12.83 7.17 13.5 8 13.5Z" />
                  <path d="M4.25 11.25H11.75L10.75 9.5V7.25C10.75 5.73 9.52 4.5 8 4.5C6.48 4.5 5.25 5.73 5.25 7.25V9.5L4.25 11.25Z" />
                  <path d="M7.25 3.75H8.75" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'clock'" viewBox="0 0 16 16" fill="none">
                  <circle cx="8" cy="8" r="5.25" />
                  <path d="M8 5.25V8L9.9 9.4" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'session'" viewBox="0 0 16 16" fill="none">
                  <rect x="2.75" y="3" width="10.5" height="8" rx="2" />
                  <path d="M5 13H11" />
                  <path d="M6.25 6H9.75" />
                  <path d="M6.25 8.5H8.75" />
                </svg>
                <svg v-else-if="resolveNavIcon(item) === 'audit'" viewBox="0 0 16 16" fill="none">
                  <path d="M5 2.75H11L13 4.75V13.25H5C4.31 13.25 3.75 12.69 3.75 12V4C3.75 3.31 4.31 2.75 5 2.75Z" />
                  <path d="M10.5 2.75V5.25H13" />
                  <path d="M6 7H10.75" />
                  <path d="M6 9.5H10.75" />
                </svg>
              </span>
              <span v-show="!sidebarCollapsed" class="nav-link-body">
                <span class="nav-link-title">{{ item.title }}</span>
              </span>
            </RouterLink>
          </nav>
        </section>
      </div>
    </aside>

    <div class="workspace-shell">
      <header class="workspace-topbar">
        <div class="topbar-left">
          <button
            class="topbar-sidebar-toggle"
            type="button"
            :aria-expanded="String(!sidebarCollapsed)"
            :aria-label="sidebarCollapsed ? t('layout.expandSidebar') : t('layout.collapseSidebar')"
            :title="sidebarCollapsed ? t('layout.expandSidebar') : t('layout.collapseSidebar')"
            @click="toggleSidebar"
          >
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <line x1="3" y1="6" x2="21" y2="6" />
              <line x1="3" y1="12" x2="21" y2="12" />
              <line x1="3" y1="18" x2="21" y2="18" />
            </svg>
          </button>
          <nav class="topbar-breadcrumb" :aria-label="t('layout.breadcrumbAriaLabel')">
          <template v-for="(item, index) in breadcrumbItems" :key="`${item.label}-${index}`">
            <RouterLink v-if="item.to" class="topbar-breadcrumb-link" :to="item.to">
              {{ item.label }}
            </RouterLink>
            <span v-else class="topbar-breadcrumb-current">{{ item.label }}</span>
            <span v-if="index < breadcrumbItems.length - 1" class="topbar-divider">/</span>
          </template>
        </nav>
        </div>

        <div class="topbar-pill-row">
          <button class="topbar-action-btn" type="button" :title="t('common.search')">
            <Icon icon="carbon:search" width="18" height="18" />
          </button>
          <button
            class="topbar-action-btn"
            type="button"
            :title="isFullscreen ? t('common.exitFullscreen') : t('common.fullscreen')"
            @click="toggleFullscreen"
          >
            <Icon icon="carbon:fit-to-screen" width="18" height="18" />
          </button>
          <NotificationBell
            :items="notificationItems"
            :unread-count="notificationUnreadCount"
            @mark-read="handleMarkRead"
            @mark-all-read="handleMarkAllRead"
            @click-item="handleNotificationClick"
          />
          <button
            class="topbar-action-btn"
            type="button"
            :title="isDark ? t('layout.switchToLight') : t('layout.switchToDark')"
            @click="toggleTheme"
          >
            <Icon v-if="isDark" icon="carbon:sun" width="18" height="18" />
            <Icon v-else icon="carbon:moon" width="18" height="18" />
          </button>
          <div ref="localeMenuRef" class="topbar-locale-menu">
            <button
              class="topbar-action-btn"
              type="button"
              :aria-expanded="String(localeMenuOpen)"
              :title="t('common.language')"
              @click="toggleLocaleMenu"
            >
              <Icon icon="carbon:translate" width="18" height="18" />
            </button>

            <div v-if="localeMenuOpen" class="locale-switch-panel">
              <button
                v-for="option in localeOptions"
                :key="option.value"
                class="locale-switch-option"
                :class="{ 'locale-switch-option-active': locale === option.value }"
                type="button"
                @click="handleLocaleChange(option.value)"
              >
                <span>{{ option.label }}</span>
                <span class="locale-switch-option-note">{{ option.description }}</span>
              </button>
            </div>
          </div>
          <div ref="userMenuRef" class="topbar-user-menu">
            <button
              class="topbar-user-trigger"
              type="button"
              :aria-expanded="String(userMenuOpen)"
              :title="authStore.displayName"
              @click="toggleUserMenu"
            >
              <span class="topbar-user-badge">
                <Icon icon="carbon:user-avatar-filled-alt" width="18" height="18" />
              </span>
              <span class="topbar-user-name">{{ authStore.displayName }}</span>
            </button>

            <div v-if="userMenuOpen" class="topbar-user-panel">
              <div class="topbar-user-panel-head">
                <span class="topbar-user-panel-name">{{ authStore.displayName }}</span>
                <span class="topbar-user-panel-note">{{ currentSessionTitle }}</span>
              </div>

              <div class="topbar-user-panel-actions">
                <button
                  v-if="hasSessionEntry"
                  class="topbar-session-button"
                  type="button"
                  :title="currentSessionTitle"
                  @click="handleSessionEntry"
                >
                  {{ t("common.session") }}
                </button>
                <button class="topbar-user-action topbar-user-action-danger" type="button" @click="handleLogout">
                  {{ t("common.logout") }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </header>

      <!-- 标签页导航 -->
      <nav class="tab-bar" aria-label="页面标签">
        <div ref="tabScrollRef" class="tab-bar-scroll">
          <RouterLink
            v-for="tab in tabs"
            :key="tab.path"
            class="tab-bar-item"
            :class="{ 'tab-bar-item-active': route.path === tab.path }"
            :to="tab.path"
          >
            <Icon v-if="tab.icon" :icon="tab.icon" width="14" height="14" />
            <span class="tab-bar-item-title">{{ tab.title }}</span>
            <button
              v-if="tabs.length > 1"
              class="tab-bar-item-close"
              type="button"
              aria-label="关闭标签页"
              @click.prevent.stop="closeTab(tab.path)"
            >
              <Icon icon="carbon:close" width="12" height="12" />
            </button>
          </RouterLink>
        </div>
        <div class="tab-bar-actions">
          <button
            class="tab-bar-action"
            type="button"
            :title="currentPageFavorite ? '取消收藏当前页' : '收藏当前页'"
            @click="toggleCurrentPageFavorite"
          >
            <Icon
              :icon="currentPageFavorite ? 'carbon:star-filled' : 'carbon:star'"
              width="16"
              height="16"
            />
          </button>
          <button class="tab-bar-action" type="button" title="刷新当前页" @click="refreshCurrentPage">
            <Icon icon="carbon:renew" width="16" height="16" />
          </button>
          <button class="tab-bar-action" type="button" title="全屏" @click="toggleFullscreen">
            <Icon icon="carbon:fit-to-screen" width="16" height="16" />
          </button>
        </div>
      </nav>

      <main class="content">
        <BaseBanner v-if="sessionFlashMessage" class="shell-banner" tone="success" :message="sessionFlashMessage">
          <template #actions>
            <button class="shell-banner-dismiss" type="button" @click="dismissSessionFlash">
              {{ t("common.close") }}
            </button>
          </template>
        </BaseBanner>
        <div class="content-inner">
          <router-view />
        </div>
      </main>
      <footer class="app-footer">
        <span>Copyright MIT © 2024 AuraSense Web</span>
      </footer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { RouterLink, useRoute, useRouter } from "vue-router";

import { AUTH_INVALID_EVENT } from "@/api/http";
import {
  fetchNotifications,
  fetchUnreadCount,
  markNotificationRead,
  markAllNotificationsRead,
  type NotificationItem as ApiNotificationItem,
} from "@/api/system/notifications";
import { Icon } from "@iconify/vue";
import BaseBanner from "@/components/common/BaseBanner.vue";
import NotificationBell from "@/components/common/NotificationBell.vue";
import { hasPermission, resolveFirstAccessiblePath } from "@/features/system/access";
import {
  addWorkbenchFavorite,
  isWorkbenchFavorite,
  removeWorkbenchFavorite,
} from "@/features/workbench/favorites";
import { setLocale, type AppLocale } from "@/i18n";
import { getRegisteredPlugins } from "@/router/dynamic";
import { useAccessStore } from "@/store/access";
import { useAuthStore } from "@/store/auth";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";
import { recordWorkbenchRecentVisit } from "@/features/workbench/recentVisits";
import { useThemeContext } from "@monitor-platform/ui";

interface ShellNavItem {
  key: string;
  title: string;
  description: string;
  path: string;
  code: string;
  icon?: string | null;
  permissionCode?: string;
}

interface ShellNavSection {
  key: string;
  title: string;
  description: string;
  icon?: string | null;
  items: ShellNavItem[];
}

interface BreadcrumbItem {
  label: string;
  to?: string;
}

interface AuthInvalidEventDetail {
  reason?: string;
}

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const accessStore = useAccessStore();
const platformSettingsStore = usePlatformSettingsStore();
const { t, locale } = useI18n();
const { isDark, setMode } = useThemeContext();

function toggleTheme() {
  setMode(isDark.value ? "light" : "dark");
}
const isFullscreen = ref(false);

function toggleFullscreen() {
  if (!document.fullscreenElement) {
    void document.documentElement.requestFullscreen();
  } else {
    void document.exitFullscreen();
  }
}

function handleFullscreenChange() {
  isFullscreen.value = !!document.fullscreenElement;
}

const sidebarCollapsed = ref(false);
const sectionExpandedState = ref<Record<string, boolean>>({});
const sessionFlashMessage = ref("");
const localeMenuOpen = ref(false);
const localeMenuRef = ref<HTMLElement | null>(null);
const userMenuOpen = ref(false);
const userMenuRef = ref<HTMLElement | null>(null);
const SIDEBAR_COLLAPSED_STORAGE_KEY = "aurasenseweb-shell-sidebar-collapsed";
const SIDEBAR_SECTIONS_STORAGE_KEY = "aurasenseweb-shell-sidebar-sections";
const LOGIN_SESSION_FLASH_KEY = "aurasenseweb-login-session-flash";
const TAB_STORAGE_KEY = "aurasenseweb-shell-tabs";

interface TabItem {
  path: string;
  title: string;
  icon?: string | null;
}

const tabs = ref<TabItem[]>([]);
const tabScrollRef = ref<HTMLElement | null>(null);
const currentPageFavorite = ref(false);

async function scrollToActiveTab() {
  await nextTick();
  if (!tabScrollRef.value) return;
  const activeEl = tabScrollRef.value.querySelector<HTMLElement>(".tab-bar-item-active");
  if (!activeEl) return;
  const container = tabScrollRef.value;
  const cw = container.clientWidth;
  const sl = container.scrollLeft;
  const elLeft = activeEl.offsetLeft;
  const elW = activeEl.offsetWidth;
  const pad = 8;
  if (elLeft < sl + pad) {
    container.scrollTo({ left: Math.max(0, elLeft - pad), behavior: "smooth" });
  } else if (elLeft + elW > sl + cw - pad) {
    container.scrollTo({ left: elLeft + elW - cw + pad, behavior: "smooth" });
  }
}

function loadTabs() {
  try {
    const raw = window.sessionStorage.getItem(TAB_STORAGE_KEY);
    if (raw) {
      tabs.value = JSON.parse(raw) as TabItem[];
    }
  } catch {
    tabs.value = [];
  }
}

function saveTabs() {
  window.sessionStorage.setItem(TAB_STORAGE_KEY, JSON.stringify(tabs.value));
}

function ensureTab(path: string, title: string, icon?: string | null) {
  if (!tabs.value.some((t) => t.path === path)) {
    tabs.value.push({ path, title, icon });
    saveTabs();
  }
}

function closeTab(path: string) {
  const idx = tabs.value.findIndex((t) => t.path === path);
  if (idx === -1) return;
  const wasActive = tabs.value[idx].path === route.path;
  tabs.value.splice(idx, 1);
  saveTabs();
  if (wasActive && tabs.value.length > 0) {
    const fallback = tabs.value[Math.max(0, idx - 1)] || tabs.value[0];
    void router.push(fallback.path);
  } else if (tabs.value.length === 0) {
    void router.push("/");
  }
}

function refreshCurrentPage() {
  router.go(0);
}

function syncCurrentPageFavorite() {
  const userIdentity =
    authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
  currentPageFavorite.value = isWorkbenchFavorite(userIdentity, route.path);
}

function toggleCurrentPageFavorite() {
  const userIdentity =
    authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
  const icon = resolveRouteIcon(route.path);

  if (currentPageFavorite.value) {
    removeWorkbenchFavorite(userIdentity, route.path);
    currentPageFavorite.value = false;
    return;
  }

  addWorkbenchFavorite(userIdentity, {
    path: route.path,
    title: pageTitle.value,
    icon,
    description: breadcrumbItems.value.map(item => item.label).join(" / "),
  });
  currentPageFavorite.value = true;
}

function resolveRouteIcon(path: string): string | null {
  for (const section of sidebarSections.value) {
    for (const item of section.items) {
      if (item.path === path) {
        return resolveSidebarIconName(resolveNavIcon(item));
      }
    }
  }
  return null;
}

// Notification bell state
const notificationItems = ref<
  Array<{
    id: string;
    title: string;
    content: string;
    read: boolean;
    createdAt: string;
    actionUrl?: string | null;
  }>
>([]);
const notificationUnreadCount = ref(0);

async function loadNotifications() {
  try {
    const [items, unread] = await Promise.all([
      fetchNotifications(false, 20, 0),
      fetchUnreadCount(),
    ]);
    notificationItems.value = items.map((n: ApiNotificationItem) => ({
      id: String(n.id),
      title: n.title || "",
      content: n.content,
      read: n.is_read,
      createdAt: n.created_at,
      actionUrl: n.action_url,
    }));
    notificationUnreadCount.value = unread.count;
  } catch {
    // Silently fail; notifications are non-critical.
  }
}

async function handleMarkRead(id: string) {
  try {
    await markNotificationRead(id);
    await loadNotifications();
  } catch {
    // ignore
  }
}

async function handleMarkAllRead() {
  try {
    await markAllNotificationsRead();
    await loadNotifications();
  } catch {
    // ignore
  }
}

function handleNotificationClick(item: { id: string; actionUrl?: string | null }) {
  if (item.actionUrl) {
    router.push(item.actionUrl);
  }
}

const localeOptions = computed<Array<{ value: AppLocale; label: string; description: string }>>(() => [
  { value: "zh-CN", label: "ZH", description: t("common.chinese") },
  { value: "en-US", label: "EN", description: t("common.english") },
]);
const currentLocaleLabel = computed(
  () => localeOptions.value.find((option) => option.value === locale.value)?.label ?? "ZH",
);
const resolvedSystemTitle = computed(() => platformSettingsStore.systemTitle || t("brand.appName"));
const resolvedLogoText = computed(() => platformSettingsStore.logoText || "ASW");
const layoutSettings = computed(() => platformSettingsStore.layout);
const navigationSettings = computed(() => platformSettingsStore.navigation);
const showGroupedNavigation = computed(
  () => navigationSettings.value.sidebar_mode === "grouped" && navigationSettings.value.show_group_title,
);

const pageTitle = computed(() => translateRouteMeta("titleKey", resolvedSystemTitle.value));
const pageGroup = computed(() => translateRouteMeta("pageGroupKey", resolvedSystemTitle.value));
const pageSection = computed(() => translateRouteMeta("sectionTitleKey", "shell.sections.dashboard.title"));
const currentSectionPath = computed(() => String(route.meta.sectionPath ?? resolveFirstAccessiblePath()));
const userInitial = computed(() => authStore.displayName?.trim().slice(0, 1) || "U");
const hasSessionEntry = computed(() => hasPermission("system:session:view"));
const currentSessionTitle = computed(() => {
  const sessionId = authStore.currentUser?.current_session_id;
  return sessionId
    ? t("common.currentSessionWithId", { id: sessionId.slice(0, 8) })
    : t("common.currentSession");
});

const sidebarSections = computed<ShellNavSection[]>(() => {
  // 优先使用后端返回的动态菜单（F-06 菜单配置动态化）
  if (accessStore.menus.length > 0) {
    return buildSectionsFromMenus(accessStore.menus);
  }
  // 回退到本地静态菜单
  return buildFallbackSections();
});
const activeSidebarSection = computed(() =>
  sidebarSections.value.find((section) => section.items.some((item) => item.path === route.path)),
);
const breadcrumbItems = computed<BreadcrumbItem[]>(() => {
  const homePath = resolveFirstAccessiblePath();
  const sectionLabel = activeSidebarSection.value?.title ?? pageSection.value;
  const sectionPath = activeSidebarSection.value?.items[0]?.path ?? currentSectionPath.value;

  return [
    { label: t("common.home"), to: route.path === homePath ? undefined : homePath },
    {
      label: sectionLabel,
      to: route.path === sectionPath ? undefined : sectionPath,
    },
    { label: pageGroup.value ?? pageTitle.value },
  ];
});

function translateRouteMeta(metaKey: string, fallback: string): string {
  const value = route.meta[metaKey];
  return typeof value === "string" ? t(value) : fallback;
}

/**
 * 从后端菜单构建导航区块（F-06 菜单配置动态化）
 */
function buildSectionsFromMenus(menus: ReturnType<typeof useAccessStore>["menus"]): ShellNavSection[] {
  const sections: ShellNavSection[] = [];

  for (const menu of menus) {
    if (menu.children?.length > 0) {
      const items = menu.children
        .filter((child) => child.path && !child.path.startsWith("http"))
        .map((child) => ({
          key: child.code || child.id,
          title: child.title,
          description: child.description || "",
          path: child.path!,
          code: child.code || "",
          icon: child.icon,
          permissionCode: child.permission_code,
        }));

      if (items.length > 0) {
        sections.push({
          key: menu.code || menu.id,
          title: menu.title,
          description: menu.description || "",
          icon: menu.icon,
          items: items.map(item => ({ ...item, permissionCode: item.permissionCode || undefined })),
        });
      }
    } else if (menu.path && !menu.path.startsWith("http")) {
      sections.push({
        key: menu.code || menu.id,
        title: menu.title,
        description: menu.description || "",
        icon: menu.icon,
        items: [
          {
            key: menu.code || menu.id,
            title: menu.title,
            description: menu.description || "",
            path: menu.path,
            code: menu.code || "",
            icon: menu.icon,
            permissionCode: menu.permission_code || undefined,
          },
        ],
      });
    }
  }

  return sections;
}

function buildFallbackSections(): ShellNavSection[] {
  const sections = new Map<string, ShellNavSection>();

  for (const plugin of getRegisteredPlugins()) {
    for (const page of plugin.pages) {
      if (!hasPermission(page.permissionCode)) {
        continue;
      }

      const path = `${plugin.rootPath}/${page.path}`;
      const sectionKey = `${plugin.plugin}:${page.sectionPath}`;
      const existingSection = sections.get(sectionKey);
      const item: ShellNavItem = {
        key: page.name,
        title: t(page.navTitleKey),
        description: t(page.navDescriptionKey),
        path,
        code: page.pageCode,
        icon: page.navIcon,
        permissionCode: page.permissionCode,
      };

      if (existingSection) {
        if (!existingSection.icon && page.navIcon) {
          existingSection.icon = page.navIcon;
        }
        existingSection.items.push(item);
        continue;
      }

      sections.set(sectionKey, {
        key: sectionKey,
        title: t(page.sectionTitleKey),
        description: t(page.sectionDescriptionKey),
        icon: page.navIcon,
        items: [item],
      });
    }
  }

  return Array.from(sections.values()).filter((section) => section.items.length > 0);
}

function resolveNavIcon(item: Pick<ShellNavItem, "icon" | "path" | "code">): string {
  const iconKey = item.icon?.trim().toLowerCase();

  switch (iconKey) {
    case "dashboard":
    case "home":
      return "dashboard";
    case "pulse":
    case "realtime":
    case "activity":
      return "pulse";
    case "history":
      return "history";
    case "device":
      return "device";
    case "layers":
    case "layer":
    case "device-type":
      return "layers";
    case "field":
      return "field";
    case "database":
    case "datasource":
      return "database";
    case "alarm":
      return "alarm";
    case "rule":
      return "rule";
    case "chart":
    case "stats":
    case "statistics":
      return "chart";
    case "users":
    case "user":
      return "users";
    case "role":
    case "permission":
    case "key":
      return "key";
    case "menu":
      return "menu";
    case "book":
    case "dict":
    case "dictionary":
      return "book";
    case "settings":
    case "config":
      return "settings";
    case "plugin":
      return "plugin";
    case "bell":
    case "notification":
      return "bell";
    case "clock":
    case "task":
    case "scheduled-job":
      return "clock";
    case "session":
      return "session";
    case "audit":
      return "audit";
    default:
      if (item.path.includes("/audit")) {
        return "audit";
      }
      if (item.path.includes("/session")) {
        return "session";
      }
      if (item.path.includes("/config")) {
        return "settings";
      }
      return "settings";
  }
}

function resolveSidebarIconName(icon: string): string | null {
  const iconMap: Record<string, string> = {
    dashboard: "carbon:dashboard",
    pulse: "carbon:activity",
    history: "carbon:time",
    device: "carbon:devices",
    layers: "carbon:layers",
    field: "carbon:tag-group",
    database: "carbon:data-base",
    alarm: "carbon:warning",
    rule: "carbon:ruler",
    chart: "carbon:chart-line",
    users: "carbon:group",
    key: "carbon:password",
    menu: "carbon:menu",
    book: "carbon:book",
    settings: "carbon:settings",
    plugin: "carbon:plug",
    bell: "carbon:notification",
    clock: "carbon:time",
    session: "carbon:laptop",
    audit: "carbon:document-audit",
  };

  return iconMap[icon] || null;
}

function resolveSectionIcon(section: ShellNavSection): string {
  const sectionIcon = section.icon?.trim();
  if (sectionIcon) {
    return resolveNavIcon({
      icon: sectionIcon,
      path: section.items[0]?.path ?? "",
      code: section.key,
    });
  }

  return resolveNavIcon(section.items[0]);
}

function isSectionExpanded(sectionKey: string): boolean {
  return sectionExpandedState.value[sectionKey] === true;
}

function toggleSection(sectionKey: string) {
  sectionExpandedState.value = {
    ...sectionExpandedState.value,
    [sectionKey]: !isSectionExpanded(sectionKey),
  };
}

function isSingleItemSection(section: ShellNavSection): boolean {
  return section.items.length === 1;
}

function toggleSidebar() {
  sidebarCollapsed.value = !sidebarCollapsed.value;
}

function handleLocaleChange(nextLocale: AppLocale) {
  localeMenuOpen.value = false;
  setLocale(nextLocale);
}

function toggleLocaleMenu() {
  localeMenuOpen.value = !localeMenuOpen.value;
  if (localeMenuOpen.value) {
    userMenuOpen.value = false;
  }
}

function toggleUserMenu() {
  userMenuOpen.value = !userMenuOpen.value;
  if (userMenuOpen.value) {
    localeMenuOpen.value = false;
  }
}

function dismissSessionFlash() {
  sessionFlashMessage.value = "";
}

function goToCurrentSession() {
  userMenuOpen.value = false;
  void router.push({
    path: "/system/session",
    query: {
      status: "active",
      scope: "current",
    },
  });
}

function handleSessionEntry() {
  goToCurrentSession();
}

async function handleLogout() {
  userMenuOpen.value = false;
  await authStore.logout();
  window.location.assign("/login");
}

function handleAuthInvalid(event: Event) {
  const detail = (event as CustomEvent<AuthInvalidEventDetail>).detail;
  authStore.clearSession();
  const reason = detail?.reason === "session_revoked" ? "session_revoked" : "auth_invalid";
  window.location.assign(`/login?reason=${reason}`);
}

function handlePointerDown(event: PointerEvent) {
  const target = event.target;
  if (!(target instanceof Node)) {
    return;
  }

  if (localeMenuOpen.value && localeMenuRef.value && !localeMenuRef.value.contains(target)) {
    localeMenuOpen.value = false;
  }

  if (userMenuOpen.value && userMenuRef.value && !userMenuRef.value.contains(target)) {
    userMenuOpen.value = false;
  }
}

onMounted(() => {
  void platformSettingsStore.ensureLoaded();

  if (navigationSettings.value.remember_sidebar_state) {
    const savedState = window.localStorage.getItem(SIDEBAR_COLLAPSED_STORAGE_KEY);
    sidebarCollapsed.value = savedState === "true";
  } else {
    sidebarCollapsed.value = layoutSettings.value.sidebar_collapsed_default;
  }

  const savedSections = navigationSettings.value.remember_sidebar_state
    ? window.localStorage.getItem(SIDEBAR_SECTIONS_STORAGE_KEY)
    : null;
  if (savedSections) {
    try {
      sectionExpandedState.value = JSON.parse(savedSections) as Record<string, boolean>;
    } catch {
      sectionExpandedState.value = {};
    }
  }

  const loginSessionId = window.sessionStorage.getItem(LOGIN_SESSION_FLASH_KEY);
  if (loginSessionId) {
    sessionFlashMessage.value = t("shell.sessionCreated", { id: loginSessionId.slice(0, 8) });
    window.sessionStorage.removeItem(LOGIN_SESSION_FLASH_KEY);
  }

  window.addEventListener(AUTH_INVALID_EVENT, handleAuthInvalid as EventListener);
  window.addEventListener("pointerdown", handlePointerDown);
  document.addEventListener("fullscreenchange", handleFullscreenChange);
  loadNotifications();
  loadTabs();
  ensureTab(route.path, pageTitle.value, resolveRouteIcon(route.path));
  syncCurrentPageFavorite();
});

onBeforeUnmount(() => {
  window.removeEventListener(AUTH_INVALID_EVENT, handleAuthInvalid as EventListener);
  window.removeEventListener("pointerdown", handlePointerDown);
  document.removeEventListener("fullscreenchange", handleFullscreenChange);
});

watch(sidebarCollapsed, (value) => {
  if (navigationSettings.value.remember_sidebar_state) {
    window.localStorage.setItem(SIDEBAR_COLLAPSED_STORAGE_KEY, String(value));
  }
});

watch(
  [resolvedSystemTitle, pageTitle],
  ([systemTitle, currentPageTitle]) => {
    document.title = currentPageTitle === systemTitle ? systemTitle : `${currentPageTitle} | ${systemTitle}`;
  },
  { immediate: true },
);

watch(
  sectionExpandedState,
  (value) => {
    if (navigationSettings.value.remember_sidebar_state) {
      window.localStorage.setItem(SIDEBAR_SECTIONS_STORAGE_KEY, JSON.stringify(value));
    }
  },
  { deep: true },
);

watch(
  () => [layoutSettings.value.sidebar_collapsed_default, navigationSettings.value.remember_sidebar_state] as const,
  ([defaultCollapsed, rememberSidebarState]) => {
    if (!rememberSidebarState) {
      sidebarCollapsed.value = defaultCollapsed;
    }
  },
  { immediate: true },
);

watch(
  sidebarSections,
  (sections) => {
    const nextState = Object.fromEntries(
      sections.map((section) => [section.key, sectionExpandedState.value[section.key] === true]),
    );
    sectionExpandedState.value = nextState;
  },
  { immediate: true },
);

watch(
  () => route.path,
  (currentPath) => {
    const activeSection = sidebarSections.value.find((section) =>
      section.items.some((item) => item.path === currentPath),
    );
    if (!activeSection || sidebarCollapsed.value) {
      return;
    }

    if (!isSectionExpanded(activeSection.key)) {
      sectionExpandedState.value = {
        ...sectionExpandedState.value,
        [activeSection.key]: true,
      };
    }
  },
  { immediate: true },
);

watch(
  () => route.path,
  async (currentPath) => {
    ensureTab(currentPath, pageTitle.value, resolveRouteIcon(currentPath));
    const userIdentity =
      authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
    recordWorkbenchRecentVisit(userIdentity, {
      path: currentPath,
      title: pageTitle.value,
      icon: resolveRouteIcon(currentPath),
    });
    syncCurrentPageFavorite();
    await scrollToActiveTab();
  },
);
</script>
