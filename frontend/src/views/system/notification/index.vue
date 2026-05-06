<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.notification.title')"
      :description="t('system.notification.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <BaseButton
            v-if="activeTab === 'channels'"
            variant="primary"
            :disabled="loading"
            @click="openChannelCreateDialog"
          >
            {{ t("system.notification.channel.action.create") }}
          </BaseButton>
          <BaseButton variant="ghost" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t("common.loading") : t("system.notification.action.refresh") }}
          </BaseButton>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="summary-strip">
      <MonitorStatCard :label="t('system.notification.summary.notifications')" :value="totalCount" note="" tone="accent" />
      <MonitorStatCard :label="t('system.notification.summary.unread')" :value="unreadCount" note="" tone="warning" />
      <MonitorStatCard :label="t('system.notification.summary.channels')" :value="channelCount" note="" tone="success" />
      <MonitorStatCard :label="t('system.notification.summary.failures')" :value="failedDeliveryCount" note="" tone="danger" />
    </div>

    <div class="notification-workspace-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="notification-tab-button"
        :data-active="activeTab === tab.key"
        type="button"
        @click="switchTab(tab.key)"
      >
        <strong>{{ tab.label }}</strong>
        <span>{{ tab.description }}</span>
      </button>
    </div>

    <template v-if="activeTab === 'notifications'">
      <SchemaFilterBar
        class="page-card"
        :fields="notificationFilterFields"
        :loading="loading"
        :model-value="notificationFilters"
        @update:model-value="applyNotificationFilterState"
        @submit="loadWorkspace"
        @reset="resetNotificationFilters"
      />

      <SchemaListSection
        :columns="notificationColumns"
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
        @update:page-size="handleNotificationPageSizeChange"
        headerless
      />
    </template>

    <template v-else-if="activeTab === 'channels'">
      <SchemaFilterBar
        class="page-card"
        :fields="channelFilterFields"
        :loading="loading"
        :model-value="channelFilters"
        @update:model-value="applyChannelFilterState"
        @submit="loadWorkspace"
        @reset="resetChannelFilters"
      />

      <div class="channel-insight-grid">
        <MonitorStatCard
          :label="t('system.notification.channel.summary.enabled')"
          :value="channelEnabledCount"
          note=""
          tone="success"
        />
        <MonitorStatCard
          :label="t('system.notification.channel.summary.healthy')"
          :value="channelHealthyCount"
          note=""
          tone="accent"
        />
        <MonitorStatCard
          :label="t('system.notification.channel.summary.attention')"
          :value="channelAttentionCount"
          note=""
          tone="danger"
        />
        <MonitorStatCard
          :label="t('system.notification.channel.summary.untested')"
          :value="channelUntestedCount"
          note=""
          tone="warning"
        />
      </div>

      <section v-for="group in channelGroups" :key="group.key" class="page-card page-stack">
        <MonitorPageHeader
          :title="group.title"
          :description="t('system.notification.channel.groupDescription', { count: group.rows.length })"
        />

        <SchemaListSection
          :columns="channelColumns"
          :rows="group.rows"
          :loading="loading"
          :error-message="errorMessage"
          :loading-text="t('system.notification.channel.loading')"
          :empty-text="t('system.notification.channel.empty')"
          :row-key="(item) => item.id"
          :on-row-click="openChannelSnapshot"
          headerless
        />
      </section>
    </template>

    <template v-else>
      <SchemaFilterBar
        class="page-card"
        :fields="deliveryFilterFields"
        :loading="loading"
        :model-value="deliveryFilters"
        @update:model-value="applyDeliveryFilterState"
        @submit="loadWorkspace"
        @reset="resetDeliveryFilters"
      />

      <SchemaListSection
        :columns="deliveryColumns"
        :rows="deliveryLogs"
        :loading="loading"
        :error-message="errorMessage"
        :loading-text="t('system.notification.delivery.loading')"
        :empty-text="t('system.notification.delivery.empty')"
        :row-key="(item) => item.id"
        :on-row-click="openDeliveryDetail"
        paginated
        :page="deliveryPage"
        :page-size="deliveryPageSize"
        :page-size-options="[10, 20, 50, 100]"
        @update:page="deliveryPage = $event"
        @update:page-size="handleDeliveryPageSizeChange"
        headerless
      />

      <div class="delivery-insight-grid">
        <MonitorStatCard
          :label="t('system.notification.delivery.summary.total')"
          :value="deliveryStats.total"
          note=""
          tone="accent"
        />
        <MonitorStatCard
          :label="t('system.notification.delivery.summary.success')"
          :value="deliveryStats.success"
          :note="t('system.notification.delivery.summary.successRate', { rate: deliveryStats.successRate })"
          tone="success"
        />
        <MonitorStatCard
          :label="t('system.notification.delivery.summary.failed')"
          :value="deliveryStats.failed"
          :note="t('system.notification.delivery.summary.failureRate', { rate: deliveryStats.failureRate })"
          tone="danger"
        />
        <MonitorStatCard
          :label="t('system.notification.delivery.summary.pending')"
          :value="deliveryStats.pending"
          note=""
          tone="warning"
        />
      </div>
    </template>

    <SchemaCrudModal
      :open="showChannelModal"
      :is-editing="Boolean(editingChannel)"
      :create-title="t('system.notification.channel.action.create')"
      :edit-title="t('system.notification.channel.action.edit')"
      :create-description="t('system.notification.channel.description')"
      :edit-description="t('system.notification.channel.description')"
      :sections="channelFormSections"
      :error-message="submitError"
      :success-message="submitSuccess"
      v-model="channelForm"
      @submit="handleSaveChannel"
      @close="closeChannelDialog"
    />

    <SchemaCrudModal
      :open="showChannelTestModal"
      :is-editing="false"
      :create-title="t('system.notification.channel.action.test')"
      :edit-title="t('system.notification.channel.action.test')"
      :create-description="t('system.notification.channel.testDescription')"
      :edit-description="t('system.notification.channel.testDescription')"
      :sections="channelTestSections"
      :error-message="submitError"
      :success-message="submitSuccess"
      v-model="channelTestForm"
      @submit="handleTestChannel"
      @close="closeChannelTestDialog"
    />

    <SchemaDetailModal
      :open="Boolean(detailNotification)"
      :eyebrow="t('system.notification.field.detail')"
      :title="detailNotification?.title || t('system.notification.field.detail')"
      description=""
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton
            v-if="detailNotification && !detailNotification.is_read"
            variant="primary"
            :disabled="marking"
            @click="markCurrentRead"
          >
            {{ marking ? t('common.saving') : t('system.notification.action.markRead') }}
          </BaseButton>
          <BaseButton variant="danger" @click="deleteCurrent">
            {{ t('common.delete') }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>

    <SchemaDetailModal
      :open="Boolean(detailDelivery)"
      :eyebrow="t('system.notification.delivery.detailEyebrow')"
      :title="detailDelivery?.title || t('system.notification.delivery.detailTitle')"
      :description="t('system.notification.delivery.detailDescription')"
      :summary-items="deliveryDetailSummaryItems"
      :sections="deliveryDetailSections"
      :timelines="deliveryDetailTimelines"
      :timeline-title="t('system.notification.delivery.timelineTitle')"
      @close="closeDeliveryDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton
            v-if="detailDelivery?.status === 'failed'"
            variant="primary"
            @click="retryCurrentDelivery"
          >
            {{ t('system.notification.delivery.action.retry') }}
          </BaseButton>
          <BaseButton
            v-if="detailDelivery"
            variant="ghost"
            @click="copyDeliverySummary"
          >
            {{ t('system.notification.delivery.action.copySummary') }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>

    <SchemaDetailModal
      :open="Boolean(detailChannel)"
      :eyebrow="t('system.notification.channel.detailEyebrow')"
      :title="detailChannel?.name || t('system.notification.channel.detailTitle')"
      :description="t('system.notification.channel.detailDescription')"
      :summary-items="channelDetailSummaryItems"
      :sections="channelDetailSections"
      :timelines="channelDetailTimelines"
      :timeline-title="t('system.notification.channel.timelineTitle')"
      @close="closeChannelDetail"
    >
      <template #toolbar>
        <div class="page-toolbar detail-toolbar">
          <BaseButton
            v-if="detailChannel"
            variant="primary"
            @click="openChannelTestDialog(detailChannel)"
          >
            {{ t('system.notification.channel.action.test') }}
          </BaseButton>
          <BaseButton
            v-if="detailChannel"
            variant="ghost"
            @click="copyChannelSummary"
          >
            {{ t('system.notification.channel.action.copySummary') }}
          </BaseButton>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaDetailTimelineItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import {
  deleteNotification,
  fetchNotifications,
  fetchUnreadCount,
  markNotificationHandled,
  markNotificationRead,
  type NotificationItem,
} from "@/api/system/notifications";
import {
  createNotificationChannel,
  deleteNotificationChannel,
  fetchNotificationChannels,
  fetchNotificationDeliveryLogs,
  retryNotificationDelivery,
  testNotificationChannel,
  updateNotificationChannel,
  type NotificationChannelConfig,
  type NotificationDeliveryLog,
} from "@/api/system/notification-channels";

type WorkspaceTab = "notifications" | "channels" | "deliveries";

const { t } = useI18n();

const activeTab = ref<WorkspaceTab>("notifications");
const loading = ref(false);
const errorMessage = ref("");
const submitError = ref("");
const submitSuccess = ref("");
const marking = ref(false);
const copySuccessMessage = ref("");

const notifications = ref<NotificationItem[]>([]);
const channels = ref<NotificationChannelConfig[]>([]);
const deliveryLogs = ref<NotificationDeliveryLog[]>([]);
const page = ref(1);
const pageSize = ref(20);
const deliveryPage = ref(1);
const deliveryPageSize = ref(20);
const totalCount = ref(0);
const unreadCount = ref(0);
const detailNotification = ref<NotificationItem | null>(null);
const detailDelivery = ref<NotificationDeliveryLog | null>(null);
const detailChannel = ref<ChannelWorkspaceRow | null>(null);
const failedDeliveryCount = computed(() => deliveryLogs.value.filter((item) => item.status === "failed").length);
const channelCount = computed(() => channels.value.length);

const showChannelModal = ref(false);
const showChannelTestModal = ref(false);
const editingChannel = ref<NotificationChannelConfig | null>(null);
const testingChannel = ref<NotificationChannelConfig | null>(null);
const lastTestMessage = ref("");

const notificationFilters = reactive({
  unreadOnly: false,
  handledState: "",
});

const channelFilters = reactive({
  keyword: "",
});

const deliveryFilters = reactive({
  keyword: "",
  channelType: "",
  status: "",
});

type ChannelHealthTone = "success" | "warning" | "danger" | "neutral";
type ChannelHealthStatus = "healthy" | "attention" | "untested" | "disabled";

interface ChannelWorkspaceRow extends NotificationChannelConfig {
  healthStatus: ChannelHealthStatus;
  healthLabel: string;
  healthTone: ChannelHealthTone;
  latestDelivery: NotificationDeliveryLog | null;
  latestDeliveryText: string;
  latestDeliveryMeta: string;
}

interface ChannelGroup {
  key: string;
  title: string;
  rows: ChannelWorkspaceRow[];
}

const channelForm = ref<Record<string, unknown>>({
  code: "",
  name: "",
  channel_type: "email",
  enabled: true,
  description: "",
  host: "",
  port: "587",
  username: "",
  password: "",
  from_email: "",
  use_tls: true,
  webhook_url: "",
});

const channelTestForm = ref<Record<string, unknown>>({
  recipient: "",
  title: "",
  content: "",
});

const tabs = computed(() => [
  {
    key: "notifications" as const,
    label: t("system.notification.workspace.notifications"),
    description: t("system.notification.workspace.notificationsDescription"),
  },
  {
    key: "channels" as const,
    label: t("system.notification.workspace.channels"),
    description: t("system.notification.workspace.channelsDescription"),
  },
  {
    key: "deliveries" as const,
    label: t("system.notification.workspace.deliveries"),
    description: t("system.notification.workspace.deliveriesDescription"),
  },
]);

const notificationFilterFields = computed<SchemaFilterField[]>(() => [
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
    label: t("system.notification.filter.handledState"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("system.notification.status.pending"), value: "pending" },
      { label: t("system.notification.status.handled"), value: "handled" },
    ],
  },
]);

const channelFilterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("common.search"),
    placeholder: t("system.notification.channel.searchPlaceholder"),
  },
]);

const deliveryLogsByChannelId = computed(() => {
  const result = new Map<string, NotificationDeliveryLog[]>();
  for (const log of deliveryLogs.value) {
    if (!log.channel_config_id) continue;
    const current = result.get(log.channel_config_id) ?? [];
    current.push(log);
    result.set(log.channel_config_id, current);
  }
  for (const [key, logs] of result.entries()) {
    logs.sort((left, right) => Date.parse(right.created_at) - Date.parse(left.created_at));
    result.set(key, logs);
  }
  return result;
});

const channelRows = computed<ChannelWorkspaceRow[]>(() =>
  channels.value.map((channel) => {
    const latestDelivery = deliveryLogsByChannelId.value.get(channel.id)?.[0] ?? null;
    if (!channel.enabled) {
      return {
        ...channel,
        healthStatus: "disabled",
        healthLabel: t("system.notification.channel.health.disabled"),
        healthTone: "neutral",
        latestDelivery,
        latestDeliveryText: latestDelivery ? deliveryStatusLabel(latestDelivery.status) : t("system.notification.channel.health.noCheck"),
        latestDeliveryMeta: latestDelivery ? formatTime(latestDelivery.created_at) : t("system.notification.channel.health.noCheckMeta"),
      };
    }

    if (!latestDelivery) {
      return {
        ...channel,
        healthStatus: "untested",
        healthLabel: t("system.notification.channel.health.untested"),
        healthTone: "warning",
        latestDelivery,
        latestDeliveryText: t("system.notification.channel.health.noCheck"),
        latestDeliveryMeta: t("system.notification.channel.health.noCheckMeta"),
      };
    }

    if (latestDelivery.status === "failed") {
      return {
        ...channel,
        healthStatus: "attention",
        healthLabel: t("system.notification.channel.health.attention"),
        healthTone: "danger",
        latestDelivery,
        latestDeliveryText: deliveryStatusLabel(latestDelivery.status),
        latestDeliveryMeta: formatTime(latestDelivery.created_at),
      };
    }

    return {
      ...channel,
      healthStatus: "healthy",
      healthLabel: t("system.notification.channel.health.healthy"),
      healthTone: "success",
      latestDelivery,
      latestDeliveryText: deliveryStatusLabel(latestDelivery.status),
      latestDeliveryMeta: formatTime(latestDelivery.created_at),
    };
  }),
);

const channelEnabledCount = computed(() => channelRows.value.filter((item) => item.enabled).length);
const channelHealthyCount = computed(() => channelRows.value.filter((item) => item.healthStatus === "healthy").length);
const channelAttentionCount = computed(() => channelRows.value.filter((item) => item.healthStatus === "attention").length);
const channelUntestedCount = computed(() => channelRows.value.filter((item) => item.healthStatus === "untested").length);

const channelGroups = computed<ChannelGroup[]>(() => {
  const groupLabels: Record<string, string> = {
    email: t("system.notification.channel.group.email"),
    webhook: t("system.notification.channel.group.webhook"),
    dingtalk: t("system.notification.channel.group.dingtalk"),
    wecom: t("system.notification.channel.group.wecom"),
  };
  const grouped = new Map<string, ChannelWorkspaceRow[]>();
  for (const row of channelRows.value) {
    const current = grouped.get(row.channel_type) ?? [];
    current.push(row);
    grouped.set(row.channel_type, current);
  }
  return Array.from(grouped.entries()).map(([key, rows]) => ({
    key,
    title: groupLabels[key] ?? key,
    rows,
  }));
});

const deliveryStats = computed(() => {
  const total = deliveryLogs.value.length;
  const success = deliveryLogs.value.filter((item) => item.status === "success").length;
  const failed = deliveryLogs.value.filter((item) => item.status === "failed").length;
  const pending = deliveryLogs.value.filter((item) => item.status === "pending").length;
  const successRate = total > 0 ? Math.round((success / total) * 100) : 0;
  const failureRate = total > 0 ? Math.round((failed / total) * 100) : 0;
  return {
    total,
    success,
    failed,
    pending,
    successRate,
    failureRate,
  };
});

const deliveryFilterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("common.search"),
    placeholder: t("system.notification.delivery.searchPlaceholder"),
  },
  {
    key: "channelType",
    label: t("system.notification.field.channel"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: "Email", value: "email" },
      { label: "Webhook", value: "webhook" },
      { label: "DingTalk", value: "dingtalk" },
      { label: "WeCom", value: "wecom" },
    ],
  },
  {
    key: "status",
    label: t("common.status"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      { label: t("system.notification.delivery.status.success"), value: "success" },
      { label: t("system.notification.delivery.status.failed"), value: "failed" },
      { label: t("system.notification.delivery.status.pending"), value: "pending" },
    ],
  },
]);

const channelFormSections = computed<SchemaFormSection[]>(() => [
  {
    key: "basic",
    title: t("system.notification.channel.section.basic"),
    fields: [
      {
        key: "code",
        label: t("system.notification.channel.field.code"),
        type: "text",
        required: true,
        disabled: Boolean(editingChannel.value),
      },
      {
        key: "name",
        label: t("system.notification.channel.field.name"),
        type: "text",
        required: true,
      },
      {
        key: "channel_type",
        label: t("system.notification.channel.field.type"),
        type: "select",
        required: true,
        disabled: Boolean(editingChannel.value),
        hint: t("system.notification.channel.hint.type"),
        options: [
          { label: "Email", value: "email" },
          { label: "Webhook", value: "webhook" },
          { label: "DingTalk", value: "dingtalk" },
          { label: "WeCom", value: "wecom" },
        ],
      },
      {
        key: "enabled",
        label: t("system.notification.channel.field.enabled"),
        type: "checkbox",
      },
      {
        key: "description",
        label: t("system.notification.channel.field.description"),
        type: "textarea",
        rows: 2,
        fullWidth: true,
        placeholder: t("system.notification.channel.placeholder.description"),
      },
    ],
  },
  {
    key: "email",
    title: t("system.notification.channel.section.email"),
    description: t("system.notification.channel.sectionDescription.email"),
    visibleWhen: { key: "channel_type", equals: "email" },
    fields: [
      { key: "host", label: t("system.notification.channel.field.host"), type: "text", required: true, placeholder: "smtp.example.com" },
      { key: "port", label: t("system.notification.channel.field.port"), type: "number", required: true, placeholder: "587" },
      { key: "username", label: t("system.notification.channel.field.username"), type: "text", placeholder: "notice@example.com" },
      { key: "password", label: t("system.notification.channel.field.password"), type: "password", hint: Boolean(editingChannel.value) ? t("system.notification.channel.hint.keepSecret") : t("system.notification.channel.hint.password") },
      { key: "from_email", label: t("system.notification.channel.field.fromEmail"), type: "email", required: true, placeholder: "notice@example.com" },
      { key: "use_tls", label: t("system.notification.channel.field.useTls"), type: "checkbox", hint: t("system.notification.channel.hint.useTls") },
    ],
  },
  {
    key: "webhook",
    title: t("system.notification.channel.section.webhook"),
    description: t("system.notification.channel.sectionDescription.webhook"),
    visibleWhen: (model) => ["webhook", "dingtalk", "wecom"].includes(String(model.channel_type ?? "")),
    fields: [
      {
        key: "webhook_url",
        label: t("system.notification.channel.field.webhookUrl"),
        type: "textarea",
        rows: 3,
        required: true,
        fullWidth: true,
        placeholder: "https://example.com/webhook",
        hint: Boolean(editingChannel.value) ? t("system.notification.channel.hint.keepSecret") : t("system.notification.channel.hint.webhook"),
      },
    ],
  },
]);

const channelTestSections = computed<SchemaFormSection[]>(() => [
  {
    key: "test",
    title: t("system.notification.channel.section.test"),
    description: testingChannel.value
      ? t("system.notification.channel.sectionDescription.test", { channel: testingChannel.value.name })
      : t("system.notification.channel.testDescription"),
    fields: [
      { key: "recipient", label: t("system.notification.channel.testRecipient"), type: "text", required: true, placeholder: testRecipientPlaceholder() },
      { key: "title", label: t("system.notification.channel.testTitle"), type: "text", placeholder: t("system.notification.channel.placeholder.testTitle") },
      {
        key: "content",
        label: t("system.notification.channel.testContent"),
        type: "textarea",
        rows: 4,
        required: true,
        fullWidth: true,
        placeholder: t("system.notification.channel.placeholder.testContent"),
      },
    ],
  },
]);

const notificationColumns = computed<SchemaTableColumn<NotificationItem>[]>(() => [
  { key: "title", label: t("system.notification.field.title"), kind: "text", value: (row) => row.title || t("system.notification.noTitle") },
  { key: "content", label: t("system.notification.field.content"), kind: "text", value: (row) => row.content },
  { key: "channel", label: t("system.notification.field.channel"), kind: "tag", value: (row) => row.channel, tone: () => "neutral", width: "120px" },
  { key: "handled_state", label: t("system.notification.filter.handledState"), kind: "tag", value: (row) => row.handled_state === "handled" ? t("system.notification.status.handled") : t("system.notification.status.pending"), tone: (row) => row.handled_state === "handled" ? "success" : "warning", width: "120px" },
  { key: "is_read", label: t("system.notification.field.status"), kind: "tag", value: (row) => row.is_read ? t("system.notification.status.read") : t("system.notification.status.unread"), tone: (row) => row.is_read ? "neutral" : "warning", width: "120px" },
  { key: "created_at", label: t("system.notification.field.createdAt"), kind: "text", value: (row) => formatTime(row.created_at), width: "180px" },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "240px",
    actions: [
      { key: "view", label: t("system.notification.action.view"), buttonType: "primary", onClick: (row) => openDetail(row) },
      { key: "markRead", label: t("system.notification.action.markRead"), visible: (row) => !row.is_read, onClick: (row) => handleMarkRead(row.id) },
      { key: "markHandled", label: t("system.notification.action.markHandled"), visible: (row) => row.handled_state !== "handled", onClick: (row) => handleMarkHandled(row.id) },
      { key: "delete", label: t("common.delete"), buttonType: "danger", onClick: (row) => handleDelete(row.id) },
    ],
  },
]);

const channelColumns = computed<SchemaTableColumn<NotificationChannelConfig>[]>(() => [
  {
    key: "name",
    label: t("system.notification.channel.field.name"),
    kind: "meta",
    value: (row) => row.name,
    meta: (row) => `${row.code} · ${row.channel_type}`,
    width: "220px",
  },
  {
    key: "health",
    label: t("system.notification.channel.field.health"),
    kind: "status",
    value: (row) => buildChannelRow(row).healthLabel,
    tone: (row) => buildChannelRow(row).healthTone,
    width: "140px",
  },
  {
    key: "latest_delivery",
    label: t("system.notification.channel.field.lastCheck"),
    kind: "meta",
    value: (row) => buildChannelRow(row).latestDeliveryText,
    meta: (row) => buildChannelRow(row).latestDeliveryMeta,
    width: "160px",
  },
  { key: "enabled", label: t("common.status"), kind: "tag", value: (row) => row.enabled ? t("common.enabled") : t("common.disabled"), tone: (row) => row.enabled ? "success" : "neutral", width: "120px" },
  { key: "config", label: t("system.notification.channel.field.configSummary"), kind: "text", value: (row) => summarizeChannelConfig(row) },
  { key: "description", label: t("system.notification.channel.field.description"), kind: "text", value: (row) => row.description || "-" },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "320px",
    actions: [
      { key: "edit", label: t("common.edit"), onClick: (row) => openChannelEditDialog(row) },
      { key: "test", label: t("system.notification.channel.action.test"), buttonType: "primary", onClick: (row) => openChannelTestDialog(row) },
      { key: "toggle", label: t("system.notification.channel.action.toggle"), onClick: (row) => toggleChannel(row) },
      { key: "delete", label: t("common.delete"), buttonType: "danger", visible: (row) => !row.is_system, onClick: (row) => handleDeleteChannel(row) },
    ],
  },
]);

const deliveryColumns = computed<SchemaTableColumn<NotificationDeliveryLog>[]>(() => [
  { key: "channel_type", label: t("system.notification.field.channel"), kind: "tag", value: (row) => row.channel_type, tone: () => "neutral", width: "120px" },
  { key: "recipient", label: t("system.notification.delivery.field.recipient"), kind: "text", value: (row) => row.recipient, width: "180px" },
  {
    key: "title",
    label: t("system.notification.field.title"),
    kind: "meta",
    value: (row) => row.title || "-",
    meta: (row) => row.content,
  },
  { key: "status", label: t("common.status"), kind: "status", value: (row) => deliveryStatusLabel(row.status), tone: (row) => row.status === "success" ? "success" : row.status === "failed" ? "danger" : "warning", width: "120px" },
  { key: "error_message", label: t("system.notification.delivery.field.error"), kind: "text", value: (row) => row.error_message || "-" },
  { key: "sent_at", label: t("system.notification.delivery.field.sentAt"), kind: "text", value: (row) => row.sent_at ? formatTime(row.sent_at) : "-", width: "180px" },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "140px",
    actions: [
      { key: "retry", label: t("system.notification.delivery.action.retry"), buttonType: "primary", visible: (row) => row.status === "failed", onClick: (row) => handleRetryDelivery(row.id) },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailNotification.value) return [];
  return [
    { key: "title", label: t("system.notification.field.title"), value: detailNotification.value.title || t("system.notification.noTitle") },
    { key: "priority", label: t("system.notification.field.priority"), value: detailNotification.value.priority },
    { key: "channel", label: t("system.notification.field.channel"), value: detailNotification.value.channel },
    { key: "status", label: t("system.notification.field.status"), value: detailNotification.value.is_read ? t("system.notification.status.read") : t("system.notification.status.unread") },
    { key: "created", label: t("system.notification.field.createdAt"), value: formatTime(detailNotification.value.created_at) },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailNotification.value) return [];
  return [
    {
      key: "content",
      title: t("system.notification.field.content"),
      fields: [
        { key: "content", label: t("system.notification.field.content"), value: detailNotification.value.content },
        { key: "targetRoute", label: t("system.notification.field.targetRoute"), value: detailNotification.value.target_route || detailNotification.value.action_url || "-" },
        { key: "targetLabel", label: t("system.notification.field.targetLabel"), value: detailNotification.value.target_label || detailNotification.value.target_id || "-" },
      ],
    },
  ];
});

const deliveryDetailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailDelivery.value) return [];
  return [
    { key: "channel", label: t("system.notification.field.channel"), value: detailDelivery.value.channel_type },
    { key: "recipient", label: t("system.notification.delivery.field.recipient"), value: detailDelivery.value.recipient },
    { key: "status", label: t("common.status"), value: deliveryStatusLabel(detailDelivery.value.status) },
    { key: "retry_count", label: t("system.notification.delivery.field.retryCount"), value: detailDelivery.value.retry_count },
    { key: "sent_at", label: t("system.notification.delivery.field.sentAt"), value: detailDelivery.value.sent_at ? formatTime(detailDelivery.value.sent_at) : "-" },
  ];
});

const deliveryDetailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailDelivery.value) return [];
  return [
    {
      key: "message",
      title: t("system.notification.delivery.section.message"),
      fields: [
        { key: "title", label: t("system.notification.field.title"), value: detailDelivery.value.title || "-" },
        { key: "content", label: t("system.notification.field.content"), value: detailDelivery.value.content, preformatted: true },
      ],
    },
    {
      key: "delivery",
      title: t("system.notification.delivery.section.delivery"),
      fields: [
        { key: "created_at", label: t("system.notification.field.createdAt"), value: formatTime(detailDelivery.value.created_at) },
        { key: "updated_at", label: t("system.notification.delivery.field.updatedAt"), value: formatTime(detailDelivery.value.updated_at) },
        { key: "error", label: t("system.notification.delivery.field.error"), value: detailDelivery.value.error_message || "-" },
        { key: "meta", label: t("system.notification.delivery.field.meta"), value: JSON.stringify(detailDelivery.value.meta ?? {}, null, 2), preformatted: true },
      ],
    },
  ];
});

const deliveryDetailTimelines = computed<SchemaDetailTimelineItem[]>(() => {
  if (!detailDelivery.value) return [];
  const timeline: SchemaDetailTimelineItem[] = [
    {
      key: "created",
      label: t("system.notification.delivery.timeline.created"),
      value: formatTime(detailDelivery.value.created_at),
      description: t("system.notification.delivery.timeline.createdDescription"),
      tone: "info",
    },
  ];
  if (detailDelivery.value.sent_at) {
    timeline.push({
      key: "sent",
      label: t("system.notification.delivery.timeline.sent"),
      value: formatTime(detailDelivery.value.sent_at),
      description: t("system.notification.delivery.timeline.sentDescription"),
      tone: detailDelivery.value.status === "success" ? "success" : "warning",
    });
  }
  if (detailDelivery.value.error_message) {
    timeline.push({
      key: "error",
      label: t("system.notification.delivery.timeline.failed"),
      value: deliveryStatusLabel(detailDelivery.value.status),
      description: detailDelivery.value.error_message,
      tone: "alarm",
    });
  }
  if (detailDelivery.value.retry_count > 0) {
    timeline.push({
      key: "retry",
      label: t("system.notification.delivery.timeline.retry"),
      value: detailDelivery.value.retry_count,
      description: t("system.notification.delivery.timeline.retryDescription"),
      tone: "warning",
    });
  }
  return timeline;
});

const channelDetailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailChannel.value) return [];
  return [
    { key: "type", label: t("system.notification.channel.field.type"), value: detailChannel.value.channel_type },
    { key: "status", label: t("system.notification.channel.field.health"), value: detailChannel.value.healthLabel },
    { key: "enabled", label: t("system.notification.channel.field.enabled"), value: detailChannel.value.enabled ? t("common.enabled") : t("common.disabled") },
    { key: "last_check", label: t("system.notification.channel.field.lastCheck"), value: detailChannel.value.latestDeliveryMeta },
  ];
});

const channelDetailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailChannel.value) return [];
  return [
    {
      key: "identity",
      title: t("system.notification.channel.section.identity"),
      fields: [
        { key: "name", label: t("system.notification.channel.field.name"), value: detailChannel.value.name },
        { key: "code", label: t("system.notification.channel.field.code"), value: detailChannel.value.code },
        { key: "description", label: t("system.notification.channel.field.description"), value: detailChannel.value.description || "-" },
      ],
    },
    {
      key: "config",
      title: t("system.notification.channel.section.config"),
      fields: [
        { key: "summary", label: t("system.notification.channel.field.configSummary"), value: summarizeChannelConfig(detailChannel.value) },
        { key: "raw_config", label: t("system.notification.channel.field.maskedConfig"), value: JSON.stringify(detailChannel.value.config_json ?? {}, null, 2), preformatted: true },
      ],
    },
  ];
});

const channelDetailTimelines = computed<SchemaDetailTimelineItem[]>(() => {
  if (!detailChannel.value) return [];
  const timelines: SchemaDetailTimelineItem[] = [
    {
      key: "created",
      label: t("system.notification.channel.timeline.created"),
      value: formatTime(detailChannel.value.created_at),
      description: t("system.notification.channel.timeline.createdDescription"),
      tone: "info",
    },
    {
      key: "updated",
      label: t("system.notification.channel.timeline.updated"),
      value: formatTime(detailChannel.value.updated_at),
      description: t("system.notification.channel.timeline.updatedDescription"),
      tone: "default",
    },
  ];

  const recentLogs = deliveryLogsByChannelId.value.get(detailChannel.value.id)?.slice(0, 3) ?? [];
  recentLogs.forEach((log, index) => {
    timelines.push({
      key: `recent-${log.id}`,
      label: t("system.notification.channel.timeline.recentCheck", { index: index + 1 }),
      value: deliveryStatusLabel(log.status),
      description: log.error_message || log.title || log.content,
      meta: formatTime(log.created_at),
      tone: log.status === "success" ? "success" : log.status === "failed" ? "alarm" : "warning",
    });
  });
  return timelines;
});

function switchTab(tab: WorkspaceTab) {
  activeTab.value = tab;
  void loadWorkspace();
}

function applyNotificationFilterState(values: Record<string, unknown>) {
  notificationFilters.unreadOnly = values.unreadOnly === "true";
  notificationFilters.handledState = String(values.handledState ?? "");
}

function applyChannelFilterState(values: Record<string, unknown>) {
  channelFilters.keyword = String(values.keyword ?? "");
}

function applyDeliveryFilterState(values: Record<string, unknown>) {
  deliveryFilters.keyword = String(values.keyword ?? "");
  deliveryFilters.channelType = String(values.channelType ?? "");
  deliveryFilters.status = String(values.status ?? "");
}

function resetNotificationFilters() {
  notificationFilters.unreadOnly = false;
  notificationFilters.handledState = "";
  page.value = 1;
  void loadWorkspace();
}

function resetChannelFilters() {
  channelFilters.keyword = "";
  void loadWorkspace();
}

function resetDeliveryFilters() {
  deliveryFilters.keyword = "";
  deliveryFilters.channelType = "";
  deliveryFilters.status = "";
  deliveryPage.value = 1;
  void loadWorkspace();
}

function handleNotificationPageSizeChange(newSize: number) {
  pageSize.value = newSize;
  page.value = 1;
  void loadWorkspace();
}

function handleDeliveryPageSizeChange(newSize: number) {
  deliveryPageSize.value = newSize;
  deliveryPage.value = 1;
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";
  submitError.value = "";
  submitSuccess.value = "";
  try {
    const summaryPromise = Promise.all([
      fetchUnreadCount().catch(() => ({ count: unreadCount.value })),
      fetchNotificationChannels().catch(() => channels.value),
      fetchNotificationDeliveryLogs({ limit: 100 }).catch(() => deliveryLogs.value),
    ]);

    if (activeTab.value === "notifications") {
      const offset = (page.value - 1) * pageSize.value;
      const [items, summary] = await Promise.all([
        fetchNotifications(
          notificationFilters.unreadOnly,
          notificationFilters.handledState || undefined,
          pageSize.value,
          offset,
        ),
        summaryPromise,
      ]);
      const [unread, allChannels, allDeliveries] = summary;
      notifications.value = items;
      unreadCount.value = unread.count;
      channels.value = allChannels;
      deliveryLogs.value = allDeliveries;
      totalCount.value = items.length;
      return;
    }

    if (activeTab.value === "channels") {
      const [filteredChannels, summary] = await Promise.all([
        fetchNotificationChannels(channelFilters.keyword || undefined),
        summaryPromise,
      ]);
      const [unread, allChannels, allDeliveries] = summary;
      unreadCount.value = unread.count;
      channels.value = filteredChannels;
      if (!channelFilters.keyword) {
        channels.value = allChannels;
      }
      deliveryLogs.value = allDeliveries;
      return;
    }

    const [filteredDeliveries, summary] = await Promise.all([
      fetchNotificationDeliveryLogs({
        keyword: deliveryFilters.keyword || undefined,
        channel_type: deliveryFilters.channelType || undefined,
        status: deliveryFilters.status || undefined,
        limit: 100,
      }),
      summaryPromise,
    ]);
    const [unread, allChannels] = summary;
    unreadCount.value = unread.count;
    channels.value = allChannels;
    deliveryLogs.value = filteredDeliveries;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.error.load");
  } finally {
    loading.value = false;
  }
}

function openDetail(item: NotificationItem) {
  detailNotification.value = item;
}

function closeDetail() {
  detailNotification.value = null;
}

function openDeliveryDetail(item: NotificationDeliveryLog) {
  detailDelivery.value = item;
}

function closeDeliveryDetail() {
  detailDelivery.value = null;
}

function closeChannelDetail() {
  detailChannel.value = null;
}

async function handleMarkRead(id: string) {
  try {
    await markNotificationRead(id);
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.error.markRead");
  }
}

async function handleMarkHandled(id: string) {
  try {
    await markNotificationHandled(id);
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.error.markHandled");
  }
}

async function handleDelete(id: string) {
  if (!window.confirm(t("system.notification.confirm.delete"))) return;
  try {
    await deleteNotification(id);
    if (detailNotification.value?.id === id) {
      closeDetail();
    }
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.error.delete");
  }
}

async function markCurrentRead() {
  if (!detailNotification.value) return;
  marking.value = true;
  try {
    await markNotificationRead(detailNotification.value.id);
    await loadWorkspace();
    closeDetail();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.error.markRead");
  } finally {
    marking.value = false;
  }
}

async function deleteCurrent() {
  if (!detailNotification.value) return;
  await handleDelete(detailNotification.value.id);
}

function openChannelCreateDialog() {
  editingChannel.value = null;
  channelForm.value = defaultChannelForm();
  submitError.value = "";
  submitSuccess.value = "";
  showChannelModal.value = true;
}

function openChannelEditDialog(channel: NotificationChannelConfig) {
  editingChannel.value = channel;
  channelForm.value = buildChannelForm(channel);
  submitError.value = "";
  submitSuccess.value = "";
  showChannelModal.value = true;
}

function closeChannelDialog() {
  showChannelModal.value = false;
  editingChannel.value = null;
}

function openChannelTestDialog(channel: NotificationChannelConfig) {
  testingChannel.value = channel;
  lastTestMessage.value = "";
  channelTestForm.value = {
    recipient: defaultTestRecipient(channel),
    title: `${channel.name} ${t("system.notification.channel.testTitleDefaultSuffix")}`,
    content: defaultTestContent(channel),
  };
  submitError.value = "";
  submitSuccess.value = "";
  showChannelTestModal.value = true;
}

function closeChannelTestDialog() {
  showChannelTestModal.value = false;
  testingChannel.value = null;
}

async function handleSaveChannel() {
  submitError.value = "";
  submitSuccess.value = "";
  try {
    const payload = buildChannelPayload(channelForm.value);
    if (editingChannel.value) {
      await updateNotificationChannel(editingChannel.value.id, payload);
      submitSuccess.value = t("system.notification.channel.feedback.updated");
    } else {
      await createNotificationChannel(payload);
      submitSuccess.value = t("system.notification.channel.feedback.created");
    }
    closeChannelDialog();
    activeTab.value = "channels";
    await loadWorkspace();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.notification.channel.feedback.failed");
  }
}

async function handleTestChannel() {
  if (!testingChannel.value) return;
  submitError.value = "";
  submitSuccess.value = "";
  try {
    const result = await testNotificationChannel(testingChannel.value.id, {
      recipient: String(channelTestForm.value.recipient || ""),
      title: String(channelTestForm.value.title || ""),
      content: String(channelTestForm.value.content || ""),
    });
    submitSuccess.value = result.message;
    lastTestMessage.value = result.message;
    activeTab.value = "deliveries";
    closeChannelTestDialog();
    await loadWorkspace();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : t("system.notification.channel.feedback.testFailed");
  }
}

async function toggleChannel(channel: NotificationChannelConfig) {
  try {
    await updateNotificationChannel(channel.id, {
      enabled: !channel.enabled,
    });
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.channel.feedback.failed");
  }
}

async function handleDeleteChannel(channel: NotificationChannelConfig) {
  if (!window.confirm(t("system.notification.channel.confirm.delete", { name: channel.name }))) return;
  try {
    await deleteNotificationChannel(channel.id);
    submitSuccess.value = t("system.notification.channel.feedback.deleted");
    await loadWorkspace();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.channel.feedback.deleteFailed");
  }
}

async function handleRetryDelivery(id: string) {
  try {
    await retryNotificationDelivery(id);
    await loadWorkspace();
    if (detailDelivery.value?.id === id) {
      detailDelivery.value = deliveryLogs.value.find((item) => item.id === id) ?? detailDelivery.value;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.notification.delivery.feedback.retryFailed");
  }
}

async function retryCurrentDelivery() {
  if (!detailDelivery.value) return;
  await handleRetryDelivery(detailDelivery.value.id);
}

function defaultChannelForm(): Record<string, unknown> {
  return {
    code: "",
    name: "",
    channel_type: "email",
    enabled: true,
    description: "",
    host: "",
    port: "587",
    username: "",
    password: "",
    from_email: "",
    use_tls: true,
    webhook_url: "",
  };
}

function buildChannelForm(channel: NotificationChannelConfig): Record<string, unknown> {
  const config = channel.config_json ?? {};
  return {
    code: channel.code,
    name: channel.name,
    channel_type: channel.channel_type,
    enabled: channel.enabled,
    description: channel.description || "",
    host: String(config.host ?? ""),
    port: String(config.port ?? "587"),
    username: String(config.username ?? ""),
    password: "",
    from_email: String(config.from_email ?? ""),
    use_tls: Boolean(config.use_tls ?? true),
    webhook_url: "",
  };
}

function buildChannelPayload(form: Record<string, unknown>) {
  const channelType = String(form.channel_type || "email");
  const base = {
    code: String(form.code || "").trim(),
    name: String(form.name || "").trim(),
    channel_type: channelType,
    enabled: Boolean(form.enabled),
    description: String(form.description || "").trim() || null,
  };

  if (channelType === "email") {
    return {
      ...base,
      config_json: {
        host: String(form.host || "").trim(),
        port: Number(form.port || 587),
        username: String(form.username || "").trim(),
        password: String(form.password || ""),
        from_email: String(form.from_email || "").trim(),
        use_tls: Boolean(form.use_tls),
      },
    };
  }

  return {
    ...base,
    config_json: {
      webhook_url: String(form.webhook_url || "").trim(),
      provider: channelType === "webhook" ? "generic" : channelType,
    },
  };
}

function formatTime(iso: string): string {
  return new Date(iso).toLocaleString();
}

function summarizeChannelConfig(channel: NotificationChannelConfig): string {
  const config = channel.config_json ?? {};
  if (channel.channel_type === "email") {
    const host = String(config.host ?? "-");
    const sender = String(config.from_email ?? "-");
    return `${host} / ${sender}`;
  }
  return String(config.webhook_url ?? t("system.notification.channel.maskedConfig"));
}

function buildChannelRow(channel: NotificationChannelConfig): ChannelWorkspaceRow {
  return channelRows.value.find((item) => item.id === channel.id) ?? {
    ...channel,
    healthStatus: "untested",
    healthLabel: t("system.notification.channel.health.untested"),
    healthTone: "warning",
    latestDelivery: null,
    latestDeliveryText: t("system.notification.channel.health.noCheck"),
    latestDeliveryMeta: t("system.notification.channel.health.noCheckMeta"),
  };
}

function openChannelSnapshot(channel: NotificationChannelConfig) {
  const enriched = buildChannelRow(channel);
  detailChannel.value = enriched;
}

function deliveryStatusLabel(status: string): string {
  if (status === "success") {
    return t("system.notification.delivery.status.success");
  }
  if (status === "failed") {
    return t("system.notification.delivery.status.failed");
  }
  return t("system.notification.delivery.status.pending");
}

function defaultTestRecipient(channel: NotificationChannelConfig): string {
  if (channel.channel_type === "email") {
    const fromEmail = String(channel.config_json?.from_email ?? "");
    return fromEmail && !fromEmail.includes("*") ? fromEmail : "";
  }
  return "";
}

function defaultTestContent(channel: NotificationChannelConfig): string {
  return t("system.notification.channel.testContentTemplate", {
    channel: channel.name,
    type: channel.channel_type,
  });
}

function testRecipientPlaceholder(): string {
  if (testingChannel.value?.channel_type === "email") {
    return t("system.notification.channel.placeholder.emailRecipient");
  }
  if (testingChannel.value?.channel_type === "dingtalk") {
    return t("system.notification.channel.placeholder.dingtalkRecipient");
  }
  if (testingChannel.value?.channel_type === "wecom") {
    return t("system.notification.channel.placeholder.wecomRecipient");
  }
  return t("system.notification.channel.placeholder.webhookRecipient");
}

async function copyText(label: string, value: string) {
  await navigator.clipboard.writeText(value);
  copySuccessMessage.value = t("system.notification.copied", { label, value });
  window.setTimeout(() => {
    if (copySuccessMessage.value === t("system.notification.copied", { label, value })) {
      copySuccessMessage.value = "";
    }
  }, 2000);
}

async function copyChannelSummary() {
  if (!detailChannel.value) return;
  await copyText(
    t("system.notification.channel.action.copySummary"),
    `${detailChannel.value.name} / ${detailChannel.value.code} / ${summarizeChannelConfig(detailChannel.value)}`,
  );
}

async function copyDeliverySummary() {
  if (!detailDelivery.value) return;
  await copyText(
    t("system.notification.delivery.action.copySummary"),
    `${detailDelivery.value.channel_type} / ${detailDelivery.value.recipient} / ${deliveryStatusLabel(detailDelivery.value.status)}`,
  );
}

onMounted(async () => {
  await loadWorkspace();
});
</script>

<style scoped>
.delivery-insight-grid,
.channel-insight-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

.notification-workspace-tabs {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.notification-tab-button {
  display: grid;
  gap: 6px;
  padding: 18px;
  border: 1px solid color-mix(in srgb, var(--color-border-default) 86%, white);
  border-radius: 18px;
  background: color-mix(in srgb, var(--color-bg-card) 92%, white);
  text-align: left;
  cursor: pointer;
  transition: border-color 120ms ease, box-shadow 120ms ease, transform 120ms ease;
}

.notification-tab-button[data-active="true"] {
  border-color: color-mix(in srgb, var(--color-action-primary) 48%, white);
  box-shadow: 0 10px 24px rgba(11, 33, 52, 0.08);
  transform: translateY(-1px);
}

.notification-tab-button strong {
  font-size: 15px;
}

.notification-tab-button span {
  color: var(--color-text-muted);
  font-size: 13px;
  line-height: 1.6;
}

@media (max-width: 960px) {
  .channel-insight-grid,
  .notification-workspace-tabs {
    grid-template-columns: 1fr;
  }
}
</style>
