<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      title="导入批次运营中心"
      description="跨资源查看异步导入批次、执行进度、错误摘要和可恢复动作。"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading || metricsLoading" @click="void refreshAll()">
            {{ loading || metricsLoading ? "加载中..." : "刷新" }}
          </button>
          <button
            v-if="canCleanupAction"
            class="ghost-button"
            type="button"
            :disabled="cleanupLoading"
            @click="void cleanupExpiredFiles()"
          >
            {{ cleanupLoading ? "清理中..." : "清理过期文件" }}
          </button>
          <button
            v-if="canCleanupAction"
            class="ghost-button"
            type="button"
            :disabled="recoverLoading"
            @click="void recoverStaleBatches()"
          >
            {{ recoverLoading ? "恢复中..." : "恢复卡住批次" }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="summary-strip">
      <MonitorStatCard label="批次数" :value="metrics?.total ?? total" note="最近 1000 个批次" tone="accent" />
      <MonitorStatCard label="队列积压" :value="queueBacklog" note="queued / processing / cancelling" />
      <MonitorStatCard label="失败率" :value="failureRateLabel" note="失败、取消、部分完成" tone="warning" />
      <MonitorStatCard label="P95 耗时" :value="durationLabel(metrics?.p95_duration_seconds ?? 0)" note="完成批次处理耗时" tone="danger" />
    </div>

    <div class="summary-strip">
      <MonitorStatCard label="平均耗时" :value="durationLabel(metrics?.average_duration_seconds ?? 0)" note="started_at 至 finished_at" />
      <MonitorStatCard label="可重试" :value="metrics?.retryable ?? retryableCount" note="需要人工处理" tone="warning" />
      <MonitorStatCard label="心跳超时" :value="metrics?.stale_processing ?? 0" note="可通过恢复动作收口" tone="danger" />
      <MonitorStatCard label="最近清理" :value="lastCleanupLabel" note="过期源文件与报告" />
    </div>

    <section v-if="metrics?.recent_failures.length" class="page-card import-health-card">
      <header class="import-health-card__header">
        <h3>最近失败原因</h3>
        <p>优先展示失败、部分完成、已取消批次，便于快速定位导入质量问题。</p>
      </header>
      <div class="import-health-card__list">
        <button
          v-for="failure in metrics.recent_failures"
          :key="failure.batch_id"
          class="import-health-card__item"
          type="button"
          @click="void openDetail(failure.batch_id)"
        >
          <strong>{{ failure.resource }} · {{ statusLabel(failure.status) }}</strong>
          <span>{{ failure.message || "暂无失败摘要" }}</span>
          <small>{{ failure.batch_id }} · {{ formatTime(failure.created_at) }}</small>
        </button>
      </div>
    </section>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="void loadBatches()"
      @reset="resetFilters"
    />

    <SchemaListSection
      :columns="tableColumns"
      :rows="batches"
      :loading="loading"
      :error-message="errorMessage"
      empty-text="暂无导入批次"
      :row-key="(item) => item.batch_id"
      paginated
      remote-pagination
      :page="page"
      :page-size="pageSize"
      :page-size-options="[10, 20, 50]"
      :total="total"
      @update:page="handlePageChange"
      @update:page-size="handlePageSizeChange"
      headerless
    />

    <SchemaDetailModal
      :open="Boolean(detailBatch)"
      eyebrow="Import Batch"
      :title="detailBatch ? `批次 ${detailBatch.batch_id}` : '批次详情'"
      :description="detailBatch?.message || '查看导入执行链路、报告与恢复动作。'"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    >
      <template #toolbar>
        <div v-if="detailBatch" class="page-toolbar detail-toolbar">
          <button
            v-if="canCancelAction && detailBatch.can_cancel"
            class="danger-button"
            type="button"
            :disabled="actionLoading"
            @click="void cancelCurrentBatch()"
          >
            取消
          </button>
          <button
            v-if="canRetryAction && detailBatch.can_retry"
            class="ghost-button"
            type="button"
            :disabled="actionLoading"
            @click="void retryCurrentBatch()"
          >
            重试
          </button>
          <button
            v-if="canDownloadSourceAction && detailBatch.source_artifact_path"
            class="ghost-button"
            type="button"
            :disabled="downloadLoading"
            @click="void downloadSource()"
          >
            源文件
          </button>
          <button
            v-if="canDownloadReportAction"
            class="ghost-button"
            type="button"
            :disabled="downloadLoading"
            @click="void downloadReport('json')"
          >
            JSON 报告
          </button>
          <button
            v-if="canDownloadReportAction"
            class="ghost-button"
            type="button"
            :disabled="downloadLoading"
            @click="void downloadReport('csv')"
          >
            CSV 报告
          </button>
          <span v-if="!hasDetailActions" class="table-meta">当前账号暂无该批次可执行操作权限。</span>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";

import {
  cancelAdminImportBatch,
  cleanupAdminImportBatchFiles,
  downloadAdminImportBatchReport,
  downloadAdminImportBatchSource,
  fetchAdminImportBatch,
  fetchAdminImportBatchEvents,
  fetchAdminImportBatches,
  fetchAdminImportBatchMetrics,
  recoverStaleAdminImportBatches,
  retryAdminImportBatch,
} from "@/api/admin/resources";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import {
  canCancelImportBatch,
  canCleanupImportBatch,
  canDownloadImportBatchReport,
  canDownloadImportBatchSource,
  canRetryImportBatch,
} from "@/features/admin/importBatchPermissions";
import type { AdminImportBatch, AdminImportBatchEvent, AdminImportBatchMetrics } from "@/features/admin/resourceTypes";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";

type BatchRow = AdminImportBatch & Record<string, unknown>;

interface FilterState {
  resource: string;
  status: string;
  keyword: string;
}

const loading = ref(false);
const cleanupLoading = ref(false);
const recoverLoading = ref(false);
const metricsLoading = ref(false);
const actionLoading = ref(false);
const downloadLoading = ref(false);
const errorMessage = ref("");
const batches = ref<BatchRow[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = ref(20);
const detailBatch = ref<BatchRow | null>(null);
const detailEvents = ref<AdminImportBatchEvent[]>([]);
const metrics = ref<AdminImportBatchMetrics | null>(null);
const lastCleanupRemoved = ref<number | null>(null);
const lastRecoverMessage = ref("");

const filters = reactive<FilterState>({
  resource: "",
  status: "",
  keyword: "",
});

const statusOptions = [
  { label: "全部状态", value: "" },
  { label: "排队中", value: "queued" },
  { label: "处理中", value: "processing" },
  { label: "取消中", value: "cancelling" },
  { label: "已取消", value: "cancelled" },
  { label: "预检通过", value: "validated" },
  { label: "失败", value: "failed" },
  { label: "已完成", value: "completed" },
  { label: "部分完成", value: "completed_with_errors" },
];

const filterFields = computed<SchemaFilterField[]>(() => [
  { key: "resource", label: "资源", placeholder: "例如 device-type" },
  { key: "status", label: "状态", type: "select", options: statusOptions },
  { key: "keyword", label: "关键词", placeholder: "批次号 / 任务号 / 操作者" },
]);

const processingCount = computed(
  () => batches.value.filter((item) => ["queued", "processing", "cancelling"].includes(item.status)).length,
);
const retryableCount = computed(() => batches.value.filter((item) => item.can_retry).length);
const canCleanupAction = computed(() => canCleanupImportBatch());
const canCancelAction = computed(() => canCancelImportBatch());
const canRetryAction = computed(() => canRetryImportBatch());
const canDownloadReportAction = computed(() => canDownloadImportBatchReport());
const canDownloadSourceAction = computed(() => canDownloadImportBatchSource());
const queueBacklog = computed(() => {
  if (!metrics.value) {
    return processingCount.value;
  }
  return metrics.value.queued + metrics.value.processing + metrics.value.cancelling;
});
const failureRateLabel = computed(() => `${Math.round((metrics.value?.failure_rate ?? 0) * 100)}%`);
const lastCleanupLabel = computed(() => lastCleanupRemoved.value === null ? "未执行" : `${lastCleanupRemoved.value} 个文件`);
const hasDetailActions = computed(() => {
  const batch = detailBatch.value;
  if (!batch) return false;
  return (
    (canCancelAction.value && batch.can_cancel) ||
    (canRetryAction.value && batch.can_retry) ||
    (canDownloadSourceAction.value && Boolean(batch.source_artifact_path)) ||
    canDownloadReportAction.value
  );
});

const tableColumns = computed<SchemaTableColumn<BatchRow>[]>(() => [
  {
    key: "batch_id",
    label: "批次号",
    width: "180px",
    value: (row) => row.batch_id,
    meta: (row) => row.task_id ? `任务 ${row.task_id}` : "",
  },
  {
    key: "resource",
    label: "资源",
    width: "130px",
    value: (row) => row.resource,
    meta: (row) => row.path,
  },
  {
    key: "status",
    label: "状态",
    width: "110px",
    value: (row) => statusLabel(row.status),
    tone: (row) => statusTone(row.status),
  },
  {
    key: "mode",
    label: "模式",
    width: "90px",
    value: (row) => row.mode || (row.dry_run ? "dry_run" : "commit"),
  },
  {
    key: "progress",
    label: "进度",
    width: "130px",
    value: (row) => `${row.progress}%`,
    meta: (row) => `${row.processed}/${row.total}`,
  },
  {
    key: "summary",
    label: "统计",
    width: "190px",
    value: (row) => `通过 ${row.valid} / 新增 ${row.created} / 失败 ${row.failed}`,
    meta: (row) => firstError(row),
  },
  {
    key: "actor",
    label: "操作者",
    width: "120px",
    value: (row) => row.actor_username || "系统",
  },
  {
    key: "created_at",
    label: "时间",
    width: "170px",
    value: (row) => formatTime(row.created_at),
    meta: (row) => row.finished_at ? `完成 ${formatTime(row.finished_at)}` : "",
  },
  {
    key: "actions",
    label: "操作",
    width: "130px",
    kind: "actions",
    actions: [
      {
        key: "detail",
        label: "详情",
        onClick: (row) => openDetail(row.batch_id),
      },
      {
        key: "cancel",
        label: "取消",
        buttonType: "danger",
        visible: (row) => canCancelAction.value && row.can_cancel,
        onClick: (row) => cancelBatch(row.batch_id),
      },
      {
        key: "retry",
        label: "重试",
        visible: (row) => canRetryAction.value && row.can_retry,
        onClick: (row) => retryBatch(row.batch_id),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailBatch.value) return [];
  return [
    { key: "status", label: "状态", value: statusLabel(detailBatch.value.status) },
    { key: "progress", label: "进度", value: `${detailBatch.value.progress}%` },
    { key: "resource", label: "资源", value: detailBatch.value.resource },
    { key: "mode", label: "模式", value: detailBatch.value.mode },
    { key: "source", label: "源文件", value: detailBatch.value.source_filename || "未保存" },
    { key: "retry", label: "重试来源", value: detailBatch.value.retry_of_batch_id || "原始批次" },
    { key: "attempt", label: "执行次数", value: `${detailBatch.value.execution_attempt}/${detailBatch.value.max_attempts}` },
    { key: "heartbeat", label: "最近心跳", value: detailBatch.value.heartbeat_at ? formatTime(detailBatch.value.heartbeat_at) : "无" },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailBatch.value) return [];
  return [
    {
      key: "errors",
      title: "错误摘要",
      fields: [
        {
          key: "error_summary",
          label: "错误摘要",
          value: JSON.stringify(detailBatch.value.error_summary, null, 2),
          preformatted: true,
        },
      ],
    },
    {
      key: "events",
      title: "执行事件",
      fields: [
        {
          key: "events",
          label: "事件",
          value: detailEvents.value.map((event) => `${formatTime(event.created_at)} ${eventLabel(event.event_type)} ${event.message || ""}`).join("\n") || "暂无事件",
          preformatted: true,
        },
      ],
    },
    {
      key: "artifacts",
      title: "文件与报告",
      fields: [
        { key: "source_path", label: "源文件路径", value: detailBatch.value.source_artifact_path || "无" },
        { key: "report_path", label: "JSON 报告", value: detailBatch.value.report_artifact_path || "无" },
        { key: "csv_report_path", label: "CSV 报告", value: detailBatch.value.csv_report_artifact_path || "无" },
        { key: "expires_at", label: "过期时间", value: detailBatch.value.expires_at ? formatTime(detailBatch.value.expires_at) : "未设置" },
        { key: "locked_by", label: "Worker 锁", value: detailBatch.value.locked_by || "未锁定" },
        { key: "recovery_action", label: "恢复动作", value: detailBatch.value.recovery_action || "无" },
      ],
    },
  ];
});

async function refreshAll() {
  await Promise.all([loadBatches(), loadMetrics()]);
}

async function loadMetrics() {
  metricsLoading.value = true;
  try {
    metrics.value = await fetchAdminImportBatchMetrics();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载导入指标失败。";
  } finally {
    metricsLoading.value = false;
  }
}

async function loadBatches() {
  loading.value = true;
  errorMessage.value = "";
  try {
    const response = await fetchAdminImportBatches({
      resource: filters.resource,
      status: filters.status,
      keyword: filters.keyword,
      page: page.value,
      page_size: pageSize.value,
    });
    batches.value = response.items as BatchRow[];
    total.value = response.total;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载导入批次失败。";
  } finally {
    loading.value = false;
  }
}

function applyFilterState(value: Record<string, unknown>) {
  filters.resource = String(value.resource ?? "");
  filters.status = String(value.status ?? "");
  filters.keyword = String(value.keyword ?? "");
  page.value = 1;
}

function resetFilters() {
  filters.resource = "";
  filters.status = "";
  filters.keyword = "";
  page.value = 1;
  void loadBatches();
}

function handlePageChange(nextPage: number) {
  page.value = nextPage;
  void loadBatches();
}

function handlePageSizeChange(nextPageSize: number) {
  pageSize.value = nextPageSize;
  page.value = 1;
  void loadBatches();
}

async function openDetail(batchId: string) {
  errorMessage.value = "";
  try {
    const [batch, events] = await Promise.all([
      fetchAdminImportBatch(batchId),
      fetchAdminImportBatchEvents(batchId),
    ]);
    detailBatch.value = batch as BatchRow;
    detailEvents.value = events;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载批次详情失败。";
  }
}

function closeDetail() {
  detailBatch.value = null;
  detailEvents.value = [];
}

async function cancelBatch(batchId: string) {
  actionLoading.value = true;
  errorMessage.value = "";
  try {
    await cancelAdminImportBatch(batchId);
    await refreshAll();
    if (detailBatch.value?.batch_id === batchId) {
      await openDetail(batchId);
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "取消批次失败。";
  } finally {
    actionLoading.value = false;
  }
}

async function retryBatch(batchId: string) {
  actionLoading.value = true;
  errorMessage.value = "";
  try {
    const batch = await retryAdminImportBatch(batchId);
    await refreshAll();
    await openDetail(batch.batch_id);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "重试批次失败。";
  } finally {
    actionLoading.value = false;
  }
}

async function cancelCurrentBatch() {
  if (!detailBatch.value) return;
  await cancelBatch(detailBatch.value.batch_id);
}

async function retryCurrentBatch() {
  if (!detailBatch.value) return;
  await retryBatch(detailBatch.value.batch_id);
}

async function cleanupExpiredFiles() {
  cleanupLoading.value = true;
  errorMessage.value = "";
  try {
    const result = await cleanupAdminImportBatchFiles();
    lastCleanupRemoved.value = result.removed;
    errorMessage.value = `清理完成，删除 ${result.removed} 个过期文件。`;
    await refreshAll();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "清理过期文件失败。";
  } finally {
    cleanupLoading.value = false;
  }
}

async function recoverStaleBatches() {
  recoverLoading.value = true;
  errorMessage.value = "";
  try {
    const result = await recoverStaleAdminImportBatches();
    lastRecoverMessage.value = `扫描 ${result.scanned} 个，恢复 ${result.recovered} 个，失败收口 ${result.failed} 个，重排 ${result.requeued} 个，取消 ${result.cancelled} 个。`;
    errorMessage.value = lastRecoverMessage.value;
    await refreshAll();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "恢复卡住批次失败。";
  } finally {
    recoverLoading.value = false;
  }
}

async function downloadReport(format: "json" | "csv") {
  if (!detailBatch.value) return;
  await downloadBlob(
    () => downloadAdminImportBatchReport(detailBatch.value!.batch_id, format),
    `${detailBatch.value.batch_id}-import-report.${format}`,
  );
}

async function downloadSource() {
  if (!detailBatch.value) return;
  await downloadBlob(
    () => downloadAdminImportBatchSource(detailBatch.value!.batch_id),
    detailBatch.value.source_filename || `${detailBatch.value.batch_id}-source.json`,
  );
}

async function downloadBlob(loader: () => Promise<Blob>, filename: string) {
  downloadLoading.value = true;
  errorMessage.value = "";
  try {
    const blob = await loader();
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "下载失败。";
  } finally {
    downloadLoading.value = false;
  }
}

function statusLabel(status: string): string {
  const labels: Record<string, string> = {
    queued: "排队中",
    processing: "处理中",
    cancelling: "取消中",
    cancelled: "已取消",
    validated: "预检通过",
    failed: "失败",
    completed: "已完成",
    completed_with_errors: "部分完成",
  };
  return labels[status] ?? status;
}

function statusTone(status: string): string | null {
  const tones: Record<string, string> = {
    queued: "info",
    processing: "info",
    cancelling: "warning",
    cancelled: "warning",
    validated: "success",
    completed: "success",
    completed_with_errors: "warning",
    failed: "danger",
  };
  return tones[status] ?? null;
}

function eventLabel(eventType: string): string {
  const labels: Record<string, string> = {
    created: "已创建",
    queued: "已入队",
    started: "开始处理",
    progress: "进度更新",
    cancel_requested: "请求取消",
    cancelled: "已取消",
    completed: "已完成",
    failed: "失败",
  };
  return labels[eventType] ?? eventType;
}

function firstError(batch: AdminImportBatch): string {
  const first = batch.error_summary[0];
  if (!first) return "无错误";
  const row = typeof first.row_number === "number"
    ? `第 ${first.row_number} 行`
    : typeof first.index === "number"
      ? `第 ${first.index + 1} 行`
      : "未知行";
  return `${row}: ${first.message || "导入错误"}`;
}

function durationLabel(value: number): string {
  if (value <= 0) return "0s";
  if (value < 60) return `${value.toFixed(value >= 10 ? 0 : 1)}s`;
  return `${(value / 60).toFixed(1)}m`;
}

function formatTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

onMounted(() => {
  void refreshAll();
});
</script>

<style scoped>
.import-health-card {
  display: grid;
  gap: 16px;
}

.import-health-card__header h3 {
  margin: 0;
}

.import-health-card__header p {
  margin: 6px 0 0;
  color: var(--color-text-secondary);
}

.import-health-card__list {
  display: grid;
  gap: 10px;
}

.import-health-card__item {
  display: grid;
  gap: 4px;
  width: 100%;
  padding: 12px 14px;
  text-align: left;
  border: 1px solid var(--color-border-subtle);
  border-radius: 14px;
  background: var(--color-surface-muted);
  color: inherit;
  cursor: pointer;
}

.import-health-card__item span,
.import-health-card__item small {
  color: var(--color-text-secondary);
}
</style>
