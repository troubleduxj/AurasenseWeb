<template>
  <div ref="bellRef" class="notification-bell">
    <button
      type="button"
      class="notification-bell__trigger"
      :aria-label="t('notifications.title')"
      @click="toggleOpen"
    >
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" class="notification-bell__icon">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
        <path d="M13.73 21a2 2 0 0 1-3.46 0" />
      </svg>
      <span v-if="unreadCount > 0" class="notification-bell__badge">{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
    </button>

    <transition name="fade">
      <div v-if="isOpen" class="notification-bell__dropdown">
        <div class="notification-bell__header">
          <span class="notification-bell__title">{{ t('notifications.title') }}</span>
          <button v-if="unreadCount > 0" type="button" class="notification-bell__read-all" @click="markAllRead">
            {{ t('notifications.markAllRead') }}
          </button>
        </div>

        <ul v-if="items.length" class="notification-bell__list">
          <li
            v-for="item in items.slice(0, maxDisplay)"
            :key="item.id"
            class="notification-bell__item"
            :class="{ 'notification-bell__item--unread': !item.read }"
            @click="handleClick(item)"
          >
            <div class="notification-bell__item-content">
              <p v-if="item.title" class="notification-bell__item-title">{{ item.title }}</p>
              <p class="notification-bell__item-body">{{ item.content }}</p>
              <span class="notification-bell__item-time">{{ formatTime(item.createdAt) }}</span>
            </div>
            <span v-if="!item.read" class="notification-bell__item-dot" />
          </li>
        </ul>

        <div v-else class="notification-bell__empty">
          {{ t('notifications.empty') }}
        </div>

        <div v-if="items.length > maxDisplay" class="notification-bell__footer">
          <span>{{ t('notifications.more', { count: items.length - maxDisplay }) }}</span>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from "vue";

export interface NotificationItem {
  id: string;
  title?: string;
  content: string;
  read: boolean;
  createdAt: string;
  actionUrl?: string | null;
}

const props = withDefaults(
  defineProps<{
    items: NotificationItem[];
    maxDisplay?: number;
  }>(),
  {
    maxDisplay: 5,
  },
);

const emit = defineEmits<{
  (e: "mark-read", id: string): void;
  (e: "mark-all-read"): void;
  (e: "click-item", item: NotificationItem): void;
}>();

const isOpen = ref(false);
const bellRef = ref<HTMLElement | null>(null);

const unreadCount = computed(() => props.items.filter((i) => !i.read).length);

function toggleOpen() {
  isOpen.value = !isOpen.value;
}

function markAllRead() {
  emit("mark-all-read");
}

function handleClick(item: NotificationItem) {
  if (!item.read) emit("mark-read", item.id);
  emit("click-item", item);
  if (item.actionUrl) {
    window.location.href = item.actionUrl;
  }
}

function formatTime(iso: string): string {
  const date = new Date(iso);
  const now = new Date();
  const diff = Math.floor((now.getTime() - date.getTime()) / 1000);
  if (diff < 60) return "刚刚";
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  return `${date.getMonth() + 1}-${date.getDate()}`;
}

function onDocClick(event: MouseEvent) {
  if (bellRef.value && !bellRef.value.contains(event.target as Node)) {
    isOpen.value = false;
  }
}

onMounted(() => document.addEventListener("click", onDocClick));
onUnmounted(() => document.removeEventListener("click", onDocClick));

// Minimal i18n helper – real project should use vue-i18n.
function t(key: string, _params?: Record<string, unknown>) {
  const dict: Record<string, string> = {
    "notifications.title": "通知",
    "notifications.markAllRead": "全部已读",
    "notifications.empty": "暂无通知",
    "notifications.more": "还有 {count} 条…",
  };
  return dict[key] || key;
}
</script>

<style scoped>
.notification-bell {
  position: relative;
  display: inline-block;
}

.notification-bell__trigger {
  position: relative;
  background: none;
  border: none;
  padding: 6px;
  cursor: pointer;
  color: var(--color-text, #374151);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.notification-bell__trigger:hover {
  background: var(--color-bg-hover, #f3f4f6);
}

.notification-bell__icon {
  width: 20px;
  height: 20px;
  stroke-width: 2;
}

.notification-bell__badge {
  position: absolute;
  top: 2px;
  right: 2px;
  background: var(--color-danger, #ef4444);
  color: #fff;
  font-size: 10px;
  font-weight: 600;
  padding: 0 5px;
  height: 16px;
  line-height: 16px;
  border-radius: 8px;
  min-width: 16px;
  text-align: center;
}

.notification-bell__dropdown {
  position: absolute;
  top: calc(100% + 8px);
  right: 0;
  width: 320px;
  background: var(--color-surface, #fff);
  border: 1px solid var(--color-border, #e5e7eb);
  border-radius: 10px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
  z-index: 100;
  overflow: hidden;
}

.notification-bell__header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border, #e5e7eb);
}

.notification-bell__title {
  font-weight: 600;
  font-size: 14px;
}

.notification-bell__read-all {
  background: none;
  border: none;
  color: var(--color-primary, #3b82f6);
  font-size: 12px;
  cursor: pointer;
}

.notification-bell__list {
  list-style: none;
  margin: 0;
  padding: 0;
  max-height: 320px;
  overflow-y: auto;
}

.notification-bell__item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 12px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--color-border-light, #f3f4f6);
  transition: background 0.15s;
}

.notification-bell__item:hover {
  background: var(--color-bg-hover, #f9fafb);
}

.notification-bell__item--unread {
  background: var(--color-primary-50, #eff6ff);
}

.notification-bell__item-content {
  flex: 1;
  min-width: 0;
}

.notification-bell__item-title {
  font-weight: 600;
  font-size: 13px;
  margin: 0 0 2px;
}

.notification-bell__item-body {
  font-size: 13px;
  color: var(--color-text-secondary, #6b7280);
  margin: 0;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.notification-bell__item-time {
  font-size: 11px;
  color: var(--color-text-muted, #9ca3af);
  margin-top: 4px;
  display: block;
}

.notification-bell__item-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-primary, #3b82f6);
  flex-shrink: 0;
  margin-top: 4px;
}

.notification-bell__empty {
  padding: 32px 16px;
  text-align: center;
  color: var(--color-text-secondary, #6b7280);
  font-size: 13px;
}

.notification-bell__footer {
  padding: 10px 16px;
  text-align: center;
  font-size: 12px;
  color: var(--color-text-secondary, #6b7280);
  border-top: 1px solid var(--color-border, #e5e7eb);
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s, transform 0.15s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}
</style>
