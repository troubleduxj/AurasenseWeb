<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="告警记录"
      description="告警记录完整承载现场事件从触发、确认到恢复的生命周期，是运维闭环处理的基础台账。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadRecordWorkspace" :disabled="loading">刷新</button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard label="记录总数" :value="records.length" note="当前台账中的告警事件总数。" tone="accent" />
      <MonitorStatCard label="活动中" :value="activeCount" note="当前仍处于活动状态的告警记录数量。" />
      <MonitorStatCard label="严重告警" :value="criticalCount" note="当前标记为严重级别的事件数量。" tone="warning" />
    </div>

    <div v-if="submitError" class="state-banner state-banner-error">{{ submitError }}</div>
    <div v-else-if="submitSuccess" class="state-banner state-banner-success">{{ submitSuccess }}</div>

    <section class="page-card">
      <SchemaDataTable
        :columns="tableColumns"
        :error-message="errorMessage"
        :loading="loading"
        loading-text="正在加载告警记录..."
        empty-text="暂无告警记录。"
        :row-key="(record) => record.id"
        :rows="records"
        paginated
        :page="page"
        :page-size="pageSize"
        :page-size-options="[10, 20, 50]"
        @update:page="page = $event"
        @update:page-size="handlePageSizeChange"
      >
        <template #cell-level="{ row }">
          <span class="alarm-level" :data-level="row.level">{{ alarmLevelLabelMap[row.level] ?? row.level }}</span>
        </template>
      </SchemaDataTable>
    </section>

    <div v-if="detailRecord" class="modal-backdrop" @click.self="closeDetail">
      <section class="modal-panel modal-panel-wide">
        <div class="modal-header">
          <div>
            <div class="page-eyebrow">告警记录</div>
            <h2>{{ detailRecord.message }}</h2>
            <p class="editor-note">统一查看事件时间线、上下文载荷与处理状态。</p>
          </div>
          <button class="ghost-button" type="button" @click="closeDetail">关闭</button>
        </div>

        <div class="modal-body">
          <SchemaDetailPanel
            :sections="detailSections"
            :summary-items="detailSummaryItems"
            :timelines="detailTimelines"
            timeline-title="告警时间线"
          />

          <div class="form-actions detail-actions">
            <button
              v-if="canUpdateAlarmRecord && detailRecord.status === 'active'"
              class="secondary-button"
              type="button"
              :disabled="isUpdating(detailRecord.id)"
              @click="applyStatus(detailRecord, 'acknowledged')"
            >
              {{ isUpdating(detailRecord.id) ? "处理中..." : "确认" }}
            </button>
            <button
              v-if="canUpdateAlarmRecord && detailRecord.status !== 'resolved'"
              class="primary-button"
              type="button"
              :disabled="isUpdating(detailRecord.id)"
              @click="applyStatus(detailRecord, 'resolved')"
            >
              {{ isUpdating(detailRecord.id) ? "处理中..." : "恢复" }}
            </button>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { updateAlarmRecord } from "@/api/monitor/catalog";
import SchemaDataTable from "@/components/common/SchemaDataTable.vue";
import SchemaDetailPanel from "@/components/common/SchemaDetailPanel.vue";
import type {
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineItem,
} from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import { alarmStatusToTone, formatDateTime } from "@/features/monitor/formatters";
import { fetchMonitorCatalogWorkspace } from "@/features/monitor/workspace";
import { hasPermission } from "@/features/system/access";
import {
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type { AlarmLevel, AlarmRecord, AlarmStatus, Device, DeviceField } from "@/types/monitor";

const fallbackAlarmLevelOptions: Array<DictionaryOption<AlarmLevel>> = [
  { label: "提示", value: "info" },
  { label: "预警", value: "warning" },
  { label: "严重", value: "critical" },
];

const fallbackAlarmStatusOptions: Array<DictionaryOption<AlarmStatus>> = [
  { label: "活动中", value: "active" },
  { label: "已确认", value: "acknowledged" },
  { label: "已恢复", value: "resolved" },
  { label: "已抑制", value: "suppressed" },
];

const loading = ref(true);
const updatingRecordId = ref<string | null>(null);
const errorMessage = ref("");
const submitError = ref("");
const submitSuccess = ref("");
const records = ref<AlarmRecord[]>([]);
const devices = ref<Device[]>([]);
const fields = ref<DeviceField[]>([]);
const detailRecord = ref<AlarmRecord | null>(null);
const alarmLevelOptions = ref<Array<DictionaryOption<AlarmLevel>>>(fallbackAlarmLevelOptions);
const alarmStatusOptions = ref<Array<DictionaryOption<AlarmStatus>>>(fallbackAlarmStatusOptions);
const page = ref(1);
const pageSize = ref(10);
const showSummaryCards = useSummaryCardVisibility("monitor.alarm.records");

const activeCount = computed(() => records.value.filter((item) => item.status === "active").length);
const criticalCount = computed(() => records.value.filter((item) => item.level === "critical").length);
const deviceNameMap = computed(() => Object.fromEntries(devices.value.map((item) => [item.id, item.name])));
const fieldNameMap = computed(() => Object.fromEntries(fields.value.map((item) => [item.id, item.name])));
const alarmLevelLabelMap = computed(() => createDictionaryLabelMap(alarmLevelOptions.value));
const alarmStatusLabelMap = computed(() => createDictionaryLabelMap(alarmStatusOptions.value));
const canUpdateAlarmRecord = computed(() => hasPermission("monitor:alarm:records:update"));

const tableColumns = computed<SchemaTableColumn<AlarmRecord>[]>(() => [
  {
    key: "message",
    label: "告警内容",
    kind: "meta",
    value: (record) => record.message,
    meta: (record) => fieldNameMap.value[record.field_id ?? ""] || "无字段",
    width: "24%",
  },
  {
    key: "device",
    label: "设备",
    value: (record) => deviceNameMap.value[record.device_id] || record.device_id,
  },
  {
    key: "level",
    label: "级别",
    align: "center",
  },
  {
    key: "status",
    label: "状态",
    kind: "status",
    value: (record) => alarmStatusLabelMap.value[record.status] ?? record.status,
    tone: (record) => alarmStatusToTone(record.status),
    align: "center",
    width: "110px",
  },
  {
    key: "currentValue",
    label: "当前值",
    value: (record) => record.current_value || "-",
  },
  {
    key: "firstTriggeredAt",
    label: "触发时间",
    value: (record) => formatDateTime(record.first_triggered_at),
  },
  {
    key: "resolvedAt",
    label: "恢复时间",
    value: (record) => (record.resolved_at ? formatDateTime(record.resolved_at) : "-"),
  },
  {
    key: "actions",
    label: "操作",
    kind: "actions",
    width: "220px",
    actions: [
      {
        key: "detail",
        label: "详情",
        onClick: (record) => openDetail(record),
      },
      {
        key: "acknowledge",
        label: "确认",
        loadingLabel: "处理中...",
        buttonType: "secondary",
        visible: (record) => canUpdateAlarmRecord.value && record.status === "active",
        loading: (record) => isUpdating(record.id),
        onClick: (record) => void applyStatus(record, "acknowledged"),
      },
      {
        key: "resolve",
        label: "恢复",
        loadingLabel: "处理中...",
        buttonType: "primary",
        visible: (record) => canUpdateAlarmRecord.value && record.status !== "resolved",
        loading: (record) => isUpdating(record.id),
        onClick: (record) => void applyStatus(record, "resolved"),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailRecord.value) {
    return [];
  }

  return [
    {
      key: "device",
      label: "设备",
      value: deviceNameMap.value[detailRecord.value.device_id] || detailRecord.value.device_id,
    },
    {
      key: "field",
      label: "字段",
      value: fieldNameMap.value[detailRecord.value.field_id ?? ""] || "-",
    },
    {
      key: "level",
      label: "级别",
      value: alarmLevelLabelMap.value[detailRecord.value.level] ?? detailRecord.value.level,
    },
    {
      key: "status",
      label: "状态",
      value: alarmStatusLabelMap.value[detailRecord.value.status] ?? detailRecord.value.status,
    },
  ];
});

const detailTimelines = computed<SchemaDetailTimelineItem[]>(() => {
  if (!detailRecord.value) {
    return [];
  }

  return [
    {
      key: "firstTriggeredAt",
      label: "首次触发",
      value: formatDateTime(detailRecord.value.first_triggered_at),
      description: "告警事件首次进入活动状态的时间。",
      tone: "alarm",
    },
    {
      key: "lastTriggeredAt",
      label: "最近触发",
      value: detailRecord.value.last_triggered_at ? formatDateTime(detailRecord.value.last_triggered_at) : "-",
      description: "最近一次再次触发或刷新阈值的时间。",
      tone: "warning",
    },
    {
      key: "acknowledgedAt",
      label: "确认时间",
      value: detailRecord.value.acknowledged_at ? formatDateTime(detailRecord.value.acknowledged_at) : "-",
      description: "值班人员已确认该告警的时间。",
      tone: "info",
    },
    {
      key: "resolvedAt",
      label: "恢复时间",
      value: detailRecord.value.resolved_at ? formatDateTime(detailRecord.value.resolved_at) : "-",
      description: "告警条件恢复后的闭环时间。",
      tone: "success",
    },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailRecord.value) {
    return [];
  }

  return [
    {
      key: "payload",
      title: "事件载荷",
      fields: [
        { key: "currentValue", label: "当前值", value: detailRecord.value.current_value || "-" },
        {
          key: "thresholdSnapshot",
          label: "阈值快照",
          value: formatJson(detailRecord.value.threshold_snapshot),
          preformatted: true,
        },
        {
          key: "detail",
          label: "详情",
          value: formatJson(detailRecord.value.detail),
          preformatted: true,
        },
      ],
    },
  ];
});

function formatJson(value: Record<string, unknown>): string {
  return JSON.stringify(value ?? {}, null, 2);
}

function isUpdating(recordId: string): boolean {
  return updatingRecordId.value === recordId;
}

function openDetail(record: AlarmRecord) {
  detailRecord.value = record;
}

function closeDetail() {
  detailRecord.value = null;
}

function handlePageSizeChange(value: number) {
  pageSize.value = value;
  page.value = 1;
}

async function loadRecordWorkspace() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [workspace, dictionaryAlarmLevelOptions, dictionaryAlarmStatusOptions] = await Promise.all([
      fetchMonitorCatalogWorkspace(),
      loadDictionaryOptions<AlarmLevel>("alarm_level", fallbackAlarmLevelOptions),
      loadDictionaryOptions<AlarmStatus>("alarm_status", fallbackAlarmStatusOptions),
    ]);

    records.value = workspace.alarmRecords;
    devices.value = workspace.devices;
    fields.value = workspace.deviceFields;
    alarmLevelOptions.value = dictionaryAlarmLevelOptions;
    alarmStatusOptions.value = dictionaryAlarmStatusOptions;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载告警记录失败。";
  } finally {
    loading.value = false;
  }
}

async function applyStatus(record: AlarmRecord, status: AlarmStatus) {
  if (updatingRecordId.value) {
    return;
  }

  updatingRecordId.value = record.id;
  submitError.value = "";
  submitSuccess.value = "";

  try {
    const updated = await updateAlarmRecord(record.id, { status });
    await loadRecordWorkspace();
    detailRecord.value = updated;
    submitSuccess.value = `告警记录已更新为${alarmStatusLabelMap.value[updated.status] ?? updated.status}。`;
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : "更新告警记录失败。";
  } finally {
    updatingRecordId.value = null;
  }
}

onMounted(() => {
  void loadRecordWorkspace();
});
</script>

<style scoped>
.detail-actions {
  margin-top: 20px;
  justify-content: flex-end;
}
</style>

