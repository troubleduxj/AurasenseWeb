<template>
  <div ref="bellRef" class="notification-bell">
    <button
      type="button"
      class="notification-bell__trigger topbar-action-btn"
      :aria-label="t('notifications.title')"
      :aria-expanded="String(isOpen)"
      @click="toggleOpen"
    >
      <Icon icon="lucide:bell" width="17" height="17" class="notification-bell__icon" />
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

        <div v-if="highPriorityCount > 0 || issueCount > 0" class="notification-bell__summary">
          <span v-if="highPriorityCount > 0" class="notification-bell__summary-pill notification-bell__summary-pill-danger">
            {{ t("notifications.highPriority", { count: highPriorityCount }) }}
          </span>
          <span v-if="issueCount > 0" class="notification-bell__summary-pill notification-bell__summary-pill-warning">
            {{ t("notifications.issues", { count: issueCount }) }}
          </span>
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
              <div class="notification-bell__item-topline">
                <p v-if="item.title" class="notification-bell__item-title">{{ item.title }}</p>
                <span
                  v-if="item.priorityLabel"
                  class="notification-bell__item-priority"
                  :data-priority="item.priority || 'normal'"
                >
                  {{ item.priorityLabel }}
                </span>
              </div>
              <span v-if="item.sourceLabel" class="notification-bell__item-source">{{ item.sourceLabel }}</span>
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
import { Icon } from "@iconify/vue";

export interface NotificationItem {
  id: string;
  title?: string;
  content: string;
  read: boolean;
  createdAt: string;
  actionUrl?: string | null;
  priority?: string;
  priorityLabel?: string;
  sourceLabel?: string;
  eventType?: string;
}

const props = withDefaults(
  defineProps<{
    items: NotificationItem[];
    unreadCount?: number;
    highPriorityCount?: number;
    issueCount?: number;
    maxDisplay?: number;
  }>(),
  {
    unreadCount: undefined,
    highPriorityCount: 0,
    issueCount: 0,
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

const unreadCount = computed(() => props.unreadCount ?? props.items.filter((i) => !i.read).length);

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
    "notifications.highPriority": "高优先级 {count}",
    "notifications.issues": "风险项 {count}",
  };
  const template = dict[key] || key;
  if (!_params) return template;
  return Object.entries(_params).reduce(
    (result, [name, value]) => result.replace(`{${name}}`, String(value)),
    template,
  );
}
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.15s, transform 0.15s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

.notification-bell__summary {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}

.notification-bell__summary-pill,
.notification-bell__item-priority {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 24px;
  padding: 0 8px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
}

.notification-bell__summary-pill-danger,
.notification-bell__item-priority[data-priority="high"] {
  background: color-mix(in srgb, var(--color-status-danger) 16%, transparent);
  color: var(--color-status-danger);
}

.notification-bell__summary-pill-warning,
.notification-bell__item-priority[data-priority="medium"] {
  background: color-mix(in srgb, var(--color-status-warning) 18%, transparent);
  color: var(--color-status-warning);
}

.notification-bell__item-priority[data-priority="low"] {
  background: color-mix(in srgb, var(--color-status-info) 16%, transparent);
  color: var(--color-status-info);
}

.notification-bell__item-priority[data-priority="normal"] {
  background: color-mix(in srgb, var(--color-border-default) 70%, transparent);
  color: var(--color-text-secondary);
}

.notification-bell__item-topline {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}

.notification-bell__item-source {
  display: inline-flex;
  align-items: center;
  width: fit-content;
  min-height: 22px;
  padding: 0 7px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-action-primary-soft) 55%, white);
  color: var(--color-action-primary);
  font-size: 11px;
  font-weight: 700;
}
</style>
