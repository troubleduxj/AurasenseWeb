<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.notification.title')"
      :description="t('system.notification.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button
            v-if="unreadCount > 0"
            class="ghost-button"
            type="button"
            :disabled="markingAll"
            @click="handleMarkAllRead"
          >
            {{ markingAll ? t('common.saving') : t('system.notification.action.markAllRead') }}
          </button>
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('system.notification.action.refresh') }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="summary-strip">
      <MonitorStatCard
        :label="t('common.itemsUnit')"
        :value="totalCount"
        note=""
        tone="accent"
      />
      <MonitorStatCard
        :label="t('system.notification.status.unread')"
        :value="unreadCount"
        note=""
        tone="warning"
      />
    </div>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="loadWorkspace"
      @reset="resetFilters"
    />

    <SchemaListSection
      :columns="tableColumns"
      :rows="notifications"
      :loading="loading"
      :error-message="errorMessage"
      :loading-text="t('system.notification.loading')"
      :empty-text="t('system.notification.empty')"
      :row-key="(item) => item.id"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
      headerless
    />

    <SchemaDetailModal
      :open="Boolean(detailItem)"
      :eyebrow="t('system.notification.field.detail')"
      :title="detailItem?.title || t('system.notification.field.detail')"
      description=""
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <button
            v-if="detailItem && !detailItem.is_read"
            class="primary-button"
            type="button"
            :disabled="marking"
            @click="markCurrentRead"
          >
            {{ marking ? t('common.saving') : t('system.notification.action.markRead') }}
          </button>
          <button class="danger-button" type="button" @click="deleteCurrent">
            {{ t('common.delete') }}
          </button>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  deleteNotification,
  fetchNotifications,
  fetchUnreadCount,
  markAllNotificationsRead,
  markNotificationHandled,
  markNotificationRead,
  type NotificationItem,
} from "@/api/system/notifications";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";

const { t } = useI18n();

const notifications = ref<NotificationItem[]>([]);
const loading = ref(false);
const errorMessage = ref("");
const page = ref(1);
const pageSize = ref(20);
const totalCount = ref(0);
const unreadCount = ref(0);
const marking = ref(false);
const markingAll = ref(false);

const filters = reactive({
  unreadOnly: false,
  handledState: "",
});

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "unreadOnly",
    label: t("system.notification.filter.unreadOnly"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("system.notification.filter.unread"), value: "true" },
    ],
  },
  {
    key: "handledState",
    label: "处理状态",
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: "待处理", value: "pending" },
      { label: "已处理", value: "handled" },
    ],
  },
]);

function applyFilterState(values: Record<string, unknown>) {
  filters.unreadOnly = values.unreadOnly === "true";
  filters.handledState = String(values.handledState ?? "");
}

function resetFilters() {
  filters.unreadOnly = false;
  filters.handledState = "";
  page.value = 1;
  loadWorkspace();
}

function handlePageSizeChange(newSize: number) {
  pageSize.value = newSize;
  page.value = 1;
  loadWorkspace();
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  try {
    const offset = (page.value - 1) * pageSize.value;
    const [items, unread] = await Promise.all([
      fetchNotifications(filters.unreadOnly, filters.handledState || undefined, pageSize.value, offset),
      fetchUnreadCount(),
    ]);
    notifications.value = items;
    unreadCount.value = unread.count;
    totalCount.value = items.length; // Approximate; backend doesn't return total yet
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.load");
  } finally {
    loading.value = false;
  }
}

const tableColumns = computed<SchemaTableColumn<NotificationItem>[]>(() => [
  {
    key: "title",
    label: t("system.notification.field.title"),
    kind: "text",
    value: (row) => row.title || t("system.notification.noTitle"),
  },
  {
    key: "content",
    label: t("system.notification.field.content"),
    kind: "text",
    value: (row) => row.content,
  },
  {
    key: "priority",
    label: t("system.notification.field.priority"),
    kind: "tag",
    value: (row) => row.priority,
    tone: (row) => {
      if (row.priority === "high") return "danger";
      if (row.priority === "normal") return "neutral";
      return "neutral";
    },
  },
  {
    key: "category",
    label: "事件分类",
    kind: "tag",
    value: (row) => row.category,
    tone: () => "neutral",
  },
  {
    key: "handled_state",
    label: "处理状态",
    kind: "tag",
    value: (row) => (row.handled_state === "handled" ? "已处理" : "待处理"),
    tone: (row) => (row.handled_state === "handled" ? "success" : "warning"),
  },
  {
    key: "is_read",
    label: t("system.notification.field.status"),
    kind: "tag",
    value: (row) => (row.is_read ? t("system.notification.status.read") : t("system.notification.status.unread")),
    tone: (row) => (row.is_read ? "neutral" : "warning"),
  },
  {
    key: "created_at",
    label: t("system.notification.field.createdAt"),
    kind: "text",
    value: (row) => formatTime(row.created_at),
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    actions: [
      {
        key: "view",
        label: t("system.notification.action.view"),
        buttonType: "primary",
        onClick: (row) => openDetail(row),
      },
      {
        key: "markRead",
        label: t("system.notification.action.markRead"),
        visible: (row) => !row.is_read,
        onClick: (row) => handleMarkRead(row.id),
      },
      {
        key: "markHandled",
        label: "标记已处理",
        visible: (row) => row.handled_state !== "handled",
        onClick: (row) => handleMarkHandled(row.id),
      },
      {
        key: "delete",
        label: t("common.delete"),
        buttonType: "danger",
        onClick: (row) => handleDelete(row.id),
      },
    ],
  },
]);

const detailItem = ref<NotificationItem | null>(null);

function openDetail(item: NotificationItem) {
  detailItem.value = item;
}

function closeDetail() {
  detailItem.value = null;
}

const detailSummaryItems = computed(() => {
  if (!detailItem.value) return [];
  return [
    { label: t("system.notification.field.title"), value: detailItem.value.title || t("system.notification.noTitle") },
    { label: t("system.notification.field.priority"), value: detailItem.value.priority },
    { label: "事件分类", value: detailItem.value.category },
    { label: "处理状态", value: detailItem.value.handled_state === "handled" ? "已处理" : "待处理" },
    { label: t("system.notification.field.channel"), value: detailItem.value.channel },
    { label: t("system.notification.field.createdAt"), value: formatTime(detailItem.value.created_at) },
  ];
});

const detailSections = computed(() => {
  if (!detailItem.value) return [];
  return [
    {
      title: t("system.notification.field.content"),
      fields: [
        { key: "content", label: t("system.notification.field.content"), value: detailItem.value.content },
        { key: "targetRoute", label: "处理路由", value: detailItem.value.target_route || detailItem.value.action_url || "-" },
        { key: "targetLabel", label: "处理目标", value: detailItem.value.target_label || detailItem.value.target_id || "-" },
      ],
    },
  ];
});

async function handleMarkRead(id: string) {
  try {
    await markNotificationRead(id);
    await loadWorkspace();
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.markRead");
  }
}

async function handleMarkAllRead() {
  markingAll.value = true;
  try {
    await markAllNotificationsRead();
    await loadWorkspace();
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.markAllRead");
  } finally {
    markingAll.value = false;
  }
}

async function handleMarkHandled(id: string) {
  try {
    await markNotificationHandled(id);
    await loadWorkspace();
  } catch (err: any) {
    errorMessage.value = err?.message || "标记已处理失败";
  }
}

async function handleDelete(id: string) {
  if (!window.confirm(t("system.notification.confirm.delete"))) return;
  try {
    await deleteNotification(id);
    if (detailItem.value?.id === id) closeDetail();
    await loadWorkspace();
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.delete");
  }
}

async function markCurrentRead() {
  if (!detailItem.value) return;
  marking.value = true;
  try {
    await markNotificationRead(detailItem.value.id);
    await loadWorkspace();
    closeDetail();
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.markRead");
  } finally {
    marking.value = false;
  }
}

async function deleteCurrent() {
  if (!detailItem.value) return;
  if (!window.confirm(t("system.notification.confirm.delete"))) return;
  try {
    await deleteNotification(detailItem.value.id);
    closeDetail();
    await loadWorkspace();
  } catch (err: any) {
    errorMessage.value = err?.message || t("system.notification.error.delete");
  }
}

function formatTime(iso: string): string {
  const d = new Date(iso);
  return d.toLocaleString();
}

onMounted(() => {
  loadWorkspace();
});
</script>

