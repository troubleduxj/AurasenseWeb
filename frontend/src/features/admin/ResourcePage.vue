<template>
  <section class="page-container page-stack">
    <MonitorPageHeader :title="title" :description="description">
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="void loadRows()">
            {{ loading ? "加载中..." : "刷新" }}
          </button>
          <button v-if="canExport" class="ghost-button" type="button" :disabled="loading" @click="void handleExport()">
            导出
          </button>
          <button v-if="canImport" class="ghost-button" type="button" :disabled="submitting" @click="openImportPicker">
            {{ submitting ? "导入处理中..." : "导入 JSON/CSV/XLSX" }}
          </button>
          <button
            v-if="canImport && importResult"
            class="ghost-button"
            type="button"
            @click="importResultModalOpen = true"
          >
            导入结果
          </button>
          <button
            v-if="canImport"
            class="ghost-button"
            type="button"
            :disabled="importHistoryLoading"
            @click="void openImportHistory()"
          >
            {{ importHistoryLoading ? "加载历史..." : "导入历史" }}
          </button>
          <input
            ref="importInputRef"
            class="sr-only"
            type="file"
            accept="application/json,.json,.csv,.xlsx,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            @change="handleImportFileChange"
          />
          <button v-if="canCreate" class="primary-button" type="button" @click="openCreateDialog">
            {{ createLabel }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <SchemaFilterBar
      v-if="filterFields.length > 0"
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="updateFilters"
      @submit="void loadRows()"
      @reset="resetFilters"
    />

    <div v-if="summaryItems.length > 0" class="summary-strip">
      <MonitorStatCard
        v-for="item in summaryItems"
        :key="item.key"
        :label="item.label"
        :value="item.value"
        :note="item.note"
        :tone="item.tone"
      />
    </div>

    <SchemaListSection
      :title="listTitle"
      :description="description"
      :meta="`${total} 条记录`"
      :columns="tableColumnsWithActions"
      :rows="rows"
      :total="total"
      :loading="loading"
      :error-message="errorMessage"
      :row-key="rowKey"
      :on-row-click="openDetailDialog"
      paginated
      :page="page"
      :page-size="pageSize"
      :page-size-options="resource.page_size_options"
      remote-pagination
      @update:page="page = $event"
      @update:page-size="handlePageSizeChange"
      :toolbar-title="canBulkDelete ? '资源批量操作' : ''"
      :toolbar-selection-count="canBulkDelete ? selectedIds.size : null"
      toolbar-selection-unit="项"
    >
      <template #toolbarActions>
        <button
          v-if="canBulkDelete"
          class="danger-button"
          type="button"
          :disabled="selectedIds.size === 0 || submitting"
          @click="void handleBulkDelete()"
        >
          批量删除
        </button>
      </template>

      <template #cell-select="{ row }">
        <input
          type="checkbox"
          :checked="isRowSelected(row)"
          @click.stop
          @change="toggleRowSelection(row)"
        />
      </template>
    </SchemaListSection>

    <SchemaCrudModal
      :open="modalOpen"
      :loading="submitting"
      :is-editing="isEditing"
      :model-value="formModel"
      :sections="resolvedFormSections"
      :errors="fieldErrors"
      :error-message="submitError"
      :eyebrow="resource.label"
      :create-title="`新增${resource.label}`"
      :edit-title="`编辑${resource.label}`"
      :create-description="resource.description ?? `新增${resource.label}`"
      :edit-description="resource.description ?? `维护${resource.label}`"
      :create-submit-label="createLabel"
      :edit-submit-label="updateLabel"
      :create-loading-label="`${createLabel}中...`"
      :edit-loading-label="`${updateLabel}中...`"
      @update:model-value="updateFormModel"
      @submit="void submitForm()"
      @reset="resetFormModel"
      @close="closeDialog"
    />

    <SchemaDetailModal
      :open="Boolean(detailRow)"
      :eyebrow="resource.label"
      :title="detailTitle"
      :description="detailDescription"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetailDialog"
    >
      <template v-if="detailRow && canUpdate" #toolbar>
        <div class="page-toolbar detail-toolbar">
          <button class="ghost-button" type="button" @click="editDetailRow">
            编辑
          </button>
        </div>
      </template>
    </SchemaDetailModal>

    <BaseModalShell
      v-if="importResult"
      :open="importResultModalOpen"
      eyebrow="Import"
      :title="importResult.title"
      :description="importResult.description"
      width="wide"
      @close="importResultModalOpen = false"
    >
      <div class="admin-import-result">
        <BaseBanner
          :tone="importResult.tone"
          :title="importResult.bannerTitle"
          :message="importResult.bannerMessage"
        />

        <div class="admin-import-result-stats">
          <div
            v-for="item in importResult.summaryItems"
            :key="item.key"
            class="admin-import-result-stat"
          >
            <span>{{ item.label }}</span>
            <strong>{{ item.value }}</strong>
          </div>
        </div>

        <section class="admin-import-result-section">
          <header class="admin-import-result-section-header">
            <h3>错误明细</h3>
            <p>
              {{
                importResult.errors.length > 0
                  ? `共 ${importResult.errors.length} 条错误，可按行号修正源文件后重新导入。`
                  : "没有错误明细。"
              }}
            </p>
          </header>

          <div v-if="importResult.errors.length > 0" class="base-table-shell">
            <div class="base-table-shell__inner">
              <table class="data-table admin-import-result-table">
                <thead>
                  <tr>
                      <th>行号</th>
                      <th>错误摘要</th>
                      <th>字段明细</th>
                      <th>原始记录</th>
                    </tr>
                  </thead>
                <tbody>
                  <tr v-for="error in importResult.errors" :key="`${error.index}-${error.message}`">
                    <td>
                      <strong>第 {{ error.row_number ?? error.index + 1 }} 行</strong>
                      <small v-if="error.sheet_name">Sheet: {{ error.sheet_name }}</small>
                    </td>
                    <td>{{ error.message }}</td>
                    <td>
                      <ul v-if="error.fields && error.fields.length > 0" class="admin-import-field-errors">
                        <li
                          v-for="(fieldError, index) in error.fields"
                          :key="`${fieldError.field ?? 'row'}-${fieldError.type ?? index}-${index}`"
                        >
                          <strong>{{ fieldError.field || "行级错误" }}</strong>
                          <span>{{ fieldError.message }}</span>
                          <small v-if="fieldError.type">{{ fieldError.type }}</small>
                        </li>
                      </ul>
                      <span v-else class="table-meta">无字段级明细</span>
                    </td>
                    <td>
                      <code class="admin-import-source-item">
                        {{ formatImportSourcePreview(importResult.sourceItems[error.index]) || "无原始记录" }}
                      </code>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>

        <div class="form-actions">
          <button
            v-if="importResult.errors.length > 0"
            class="ghost-button"
            type="button"
            @click="downloadImportErrorReport('json')"
          >
            下载 JSON 报告
          </button>
          <button
            v-if="importResult.errors.length > 0"
            class="ghost-button"
            type="button"
            @click="downloadImportErrorReport('csv')"
          >
            下载 CSV 报告
          </button>
          <button class="ghost-button" type="button" @click="importResultModalOpen = false">
            关闭
          </button>
        </div>
      </div>
    </BaseModalShell>

    <BaseModalShell
      :open="importHistoryModalOpen"
      eyebrow="Import History"
      :title="`${resource.label}导入历史`"
      :description="`最近 ${importBatches.length} 条导入批次记录`"
      width="wide"
      @close="importHistoryModalOpen = false"
    >
      <div class="admin-import-result">
        <BaseBanner
          tone="info"
          title="导入批次历史"
          :message="importHistoryError || `共查询到 ${importHistoryTotal} 条批次记录，默认展示最近 20 条。`"
        />

        <section class="admin-import-result-section">
          <header class="admin-import-result-section-header">
            <h3>批次记录</h3>
            <p>按当前资源过滤，支持 JSON / CSV / XLSX 异步导入；CSV/XLSX 首行需使用字段名作为表头。</p>
          </header>

          <div class="admin-import-history-toolbar">
            <label>
              <span>状态筛选</span>
              <BaseSelect
                :model-value="importHistoryStatus"
                :options="importHistoryStatusOptions"
                :disabled="importHistoryLoading"
                @update:model-value="handleImportHistoryStatusChange"
              />
            </label>
          </div>

          <div v-if="importBatches.length > 0" class="base-table-shell">
            <div class="base-table-shell__inner">
              <table class="data-table admin-import-result-table">
                <thead>
                  <tr>
                    <th>批次号</th>
                    <th>状态</th>
                    <th>模式</th>
                    <th>进度</th>
                    <th>统计</th>
                    <th>操作者</th>
                    <th>时间</th>
                    <th>错误摘要</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="batch in importBatches"
                    :key="batch.batch_id"
                    :class="{ 'admin-import-history-row-active': selectedImportBatch?.batch_id === batch.batch_id }"
                  >
                    <td>
                      <code class="admin-import-source-item">{{ batch.batch_id }}</code>
                      <span v-if="batch.task_id" class="table-meta">任务 {{ batch.task_id }}</span>
                    </td>
                    <td>{{ formatImportBatchStatusLabel(batch.status) }}</td>
                    <td>{{ batch.dry_run ? "Dry-run" : "Commit" }}</td>
                    <td>{{ formatImportBatchProgress(batch) }}</td>
                    <td>
                      <span class="table-meta">
                        总数 {{ batch.total }} / 已处理 {{ batch.processed }} / 通过 {{ batch.valid }} / 新增 {{ batch.created }} / 失败 {{ batch.failed }}
                      </span>
                    </td>
                    <td>{{ batch.actor_username || "系统" }}</td>
                    <td>{{ formatImportBatchTime(batch.created_at) }}</td>
                    <td>
                      <span class="table-meta">{{ formatImportBatchErrorSummary(batch) }}</span>
                    </td>
                    <td>
                      <button
                        class="ghost-button"
                        type="button"
                        :disabled="importBatchDetailLoading"
                        @click="void selectImportBatch(batch.batch_id)"
                      >
                        查看详情
                      </button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
          <BaseBanner
            v-else
            tone="info"
            title="暂无导入历史"
            message="当前资源还没有可展示的导入批次记录。"
          />

          <BasePagination
            v-if="importHistoryTotal > 0"
            :page="importHistoryPage"
            :page-size="importHistoryPageSize"
            :total="importHistoryTotal"
            :total-pages="importHistoryTotalPages"
            :start="importHistoryRangeStart"
            :end="importHistoryRangeEnd"
            :page-size-options="[10, 20, 50]"
            pagination-mode="simple"
            :disabled="importHistoryLoading"
            @update:page="handleImportHistoryPageChange"
            @update:page-size="handleImportHistoryPageSizeChange"
          />
        </section>

        <section v-if="selectedImportBatch" class="admin-import-result-section">
          <header class="admin-import-result-section-header">
            <h3>批次详情</h3>
            <p>
              批次 {{ selectedImportBatch.batch_id }}，{{ selectedImportBatch.message || "暂无备注" }}
            </p>
          </header>
          <div class="admin-import-result-stats">
            <div class="admin-import-result-stat">
              <span>状态</span>
              <strong>{{ formatImportBatchStatusLabel(selectedImportBatch.status) }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>进度</span>
              <strong>{{ selectedImportBatch.progress }}%</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>已处理</span>
              <strong>{{ selectedImportBatch.processed }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>总数</span>
              <strong>{{ selectedImportBatch.total }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>通过</span>
              <strong>{{ selectedImportBatch.valid }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>失败</span>
              <strong>{{ selectedImportBatch.failed }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>后续动作</span>
              <strong>{{ formatImportBatchActionHint(selectedImportBatch) }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>源文件</span>
              <strong>{{ selectedImportBatch.source_filename || "未保存" }}</strong>
            </div>
            <div class="admin-import-result-stat">
              <span>重试来源</span>
              <strong>{{ selectedImportBatch.retry_of_batch_id || "原始批次" }}</strong>
            </div>
          </div>

          <div class="admin-import-detail-grid">
            <div class="page-card">
              <h4>错误摘要</h4>
              <ul v-if="selectedImportBatch.error_summary.length > 0" class="admin-import-field-errors">
                <li
                  v-for="(error, index) in selectedImportBatch.error_summary"
                  :key="`${selectedImportBatch.batch_id}-${error.index ?? index}`"
                >
                  <strong>{{ formatImportBatchErrorRow(error) }}</strong>
                  <small v-if="error.sheet_name">Sheet: {{ error.sheet_name }}</small>
                  <span>{{ error.message || "导入错误" }}</span>
                  <small v-if="error.fields && error.fields.length > 0">
                    {{ formatImportBatchFieldErrors(error.fields) }}
                  </small>
                </li>
              </ul>
              <p v-else class="table-meta">该批次没有错误摘要。</p>
            </div>
            <div class="page-card">
              <h4>报告快照</h4>
              <pre class="detail-pre">{{ formatImportBatchSnapshot(selectedImportBatch.report_snapshot) }}</pre>
            </div>
            <div class="page-card">
              <h4>执行事件</h4>
              <ul v-if="selectedImportBatchEvents.length > 0" class="admin-import-field-errors">
                <li
                  v-for="event in selectedImportBatchEvents"
                  :key="event.id"
                >
                  <strong>{{ formatImportBatchEventType(event.event_type) }}</strong>
                  <span>{{ event.message || "状态已更新" }}</span>
                  <small>{{ formatImportBatchTime(event.created_at) }}</small>
                </li>
              </ul>
              <p v-else class="table-meta">该批次暂无执行事件。</p>
            </div>
          </div>
          <div class="form-actions">
            <button
              v-if="canCancelImportBatchAction && selectedImportBatch.can_cancel"
              class="danger-button"
              type="button"
              :disabled="importBatchActionLoading"
              @click="void cancelSelectedImportBatch()"
            >
              取消批次
            </button>
            <button
              v-if="canRetryImportBatchAction && selectedImportBatch.can_retry"
              class="ghost-button"
              type="button"
              :disabled="importBatchActionLoading"
              @click="void retrySelectedImportBatch()"
            >
              重试批次
            </button>
            <button
              v-if="canDownloadImportBatchSourceAction && selectedImportBatch.source_artifact_path"
              class="ghost-button"
              type="button"
              :disabled="importBatchReportDownloading"
              @click="void downloadSelectedImportBatchSource()"
            >
              下载源文件
            </button>
            <button
              v-if="canDownloadImportBatchReportAction"
              class="ghost-button"
              type="button"
              :disabled="importBatchReportDownloading"
              @click="void downloadSelectedImportBatchReport('json')"
            >
              下载批次 JSON 报告
            </button>
            <button
              v-if="canDownloadImportBatchReportAction"
              class="ghost-button"
              type="button"
              :disabled="importBatchReportDownloading"
              @click="void downloadSelectedImportBatchReport('csv')"
            >
              下载批次 CSV 报告
            </button>
            <span v-if="!hasSelectedImportBatchActions" class="table-meta">
              当前账号暂无该批次可执行操作权限。
            </span>
          </div>
        </section>

        <div class="form-actions">
          <button class="ghost-button" type="button" :disabled="importHistoryLoading" @click="void loadImportHistory()">
            刷新历史
          </button>
          <button class="ghost-button" type="button" @click="importHistoryModalOpen = false">
            关闭
          </button>
        </div>
      </div>
    </BaseModalShell>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, reactive, ref, watch } from "vue";

import {
  bulkDeleteAdminResource,
  cancelAdminImportBatch,
  createAdminResourceImportJob,
  createAdminResourceItem,
  deleteAdminResourceItem,
  downloadAdminImportBatchReport,
  downloadAdminImportBatchSource,
  exportAdminResource,
  fetchAdminImportBatch,
  fetchAdminImportBatchEvents,
  fetchAdminImportBatches,
  fetchAdminResourceList,
  importAdminResource,
  retryAdminImportBatch,
  updateAdminResourceItem,
} from "@/api/admin/resources";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import BasePagination from "@/components/common/BasePagination.vue";
import BaseSelect from "@/components/common/BaseSelect.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaAction, SchemaTableColumn } from "@/components/common/displaySchema";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import {
  buildEmptyFormModel,
  buildFormModelFromRow,
} from "@/features/admin/resourceAdapters";
import {
  buildImportErrorReportCsv,
  buildImportErrorReportJson,
  buildImportResultView,
  formatImportSourceItem,
  type AdminImportResultView,
} from "@/features/admin/importResult";
import {
  canCancelImportBatch,
  canDownloadImportBatchReport,
  canDownloadImportBatchSource,
  canRetryImportBatch,
} from "@/features/admin/importBatchPermissions";
import BaseBanner from "@/components/common/BaseBanner.vue";
import BaseModalShell from "@/components/common/BaseModalShell.vue";
import type {
  AdminResourceFieldMeta,
  AdminImportBatch,
  AdminImportBatchEvent,
  AdminResourceImportResponse,
  AdminResourceMeta,
  ResourceSummaryItem,
} from "@/features/admin/resourceTypes";
import { hasPermission } from "@/features/system/access";

const props = defineProps<{
  resource: AdminResourceMeta;
  title: string;
  description: string;
  listTitle?: string;
  filterFields: Array<{
    key: string;
    label: string;
    type?: "text" | "select";
    placeholder?: string;
    options?: Array<{ label: string; value: string }>;
    fullWidth?: boolean;
  }>;
  tableColumns: SchemaTableColumn<Record<string, unknown>>[];
  formSections: Array<{
    key: string;
    title?: string;
    description?: string;
    fields: Array<{
      key: string;
      label: string;
      type?: "custom" | "text" | "email" | "password" | "number" | "textarea" | "select" | "date" | "datetime-local" | "checkbox";
      placeholder?: string;
      options?: Array<{ label: string; value: string }>;
      multiple?: boolean;
      size?: number;
      fullWidth?: boolean;
      disabled?: boolean;
      required?: boolean;
      rows?: number;
      min?: string | number;
      step?: string | number;
      hint?: string;
      variant?: "default" | "code";
    }>;
  }>;
  buildCreatePayload?: (model: Record<string, unknown>) => Record<string, unknown>;
  buildUpdatePayload?: (model: Record<string, unknown>, row: Record<string, unknown>) => Record<string, unknown>;
  buildSummaryItems?: (rows: Record<string, unknown>[], total: number) => ResourceSummaryItem[];
  buildDetailSections?: (row: Record<string, unknown>) => SchemaDetailSection[];
  buildDetailSummaryItems?: (row: Record<string, unknown>) => SchemaDetailSummaryItem[];
  detailTitle?: (row: Record<string, unknown>) => string;
  detailDescription?: (row: Record<string, unknown>) => string;
  rowKey?: string;
}>();

const loading = ref(false);
const submitting = ref(false);
const errorMessage = ref("");
const submitError = ref("");
const rows = ref<Record<string, unknown>[]>([]);
const total = ref(0);
const page = ref(1);
const pageSize = ref(props.resource.page_size);
const modalOpen = ref(false);
const isEditing = ref(false);
const editingRow = ref<Record<string, unknown> | null>(null);
const detailRow = ref<Record<string, unknown> | null>(null);
const fieldErrors = ref<Record<string, string>>({});
const importInputRef = ref<HTMLInputElement | null>(null);
const selectedIds = ref(new Set<string>());
const importResult = ref<AdminImportResultView | null>(null);
const importResultModalOpen = ref(false);
const importBatches = ref<AdminImportBatch[]>([]);
const importHistoryTotal = ref(0);
const importHistoryPage = ref(1);
const importHistoryPageSize = ref(20);
const importHistoryStatus = ref("");
const importHistoryLoading = ref(false);
const importHistoryError = ref("");
const importHistoryModalOpen = ref(false);
const selectedImportBatch = ref<AdminImportBatch | null>(null);
const selectedImportBatchEvents = ref<AdminImportBatchEvent[]>([]);
const importBatchDetailLoading = ref(false);
const importBatchReportDownloading = ref(false);
const importBatchActionLoading = ref(false);
const relationOptions = ref<Record<string, Array<{ label: string; value: string }>>>({});
const relationOptionHints = ref<Record<string, string>>({});
const relationOptionLoading = ref<Record<string, boolean>>({});
const relationOptionKeywords = ref<Record<string, string>>({});
const relationOptionSearchTimers = new Map<string, ReturnType<typeof setTimeout>>();
const relationOptionRequestIds = new Map<string, number>();
let relationOptionRequestSeq = 0;

const RELATION_OPTIONS_PAGE_SIZE = 50;
const importHistoryStatusOptions = [
  { label: "全部状态", value: "" },
  { label: "排队中", value: "queued" },
  { label: "处理中", value: "processing" },
  { label: "已取消", value: "cancelled" },
  { label: "预检通过", value: "validated" },
  { label: "预检失败", value: "failed" },
  { label: "已完成", value: "completed" },
  { label: "部分完成", value: "completed_with_errors" },
];

const filters = reactive<Record<string, string>>({});
const formModel = reactive<Record<string, unknown>>(buildEmptyFormModel(props.resource));

const rowKey = computed(() => props.rowKey ?? "id");
const listTitle = computed(() => props.listTitle ?? `${props.resource.label}列表`);
const canCreate = computed(
  () =>
    props.resource.capabilities.create &&
    hasPermission(props.resource.permission_codes.create),
);
const canUpdate = computed(
  () =>
    props.resource.capabilities.update &&
    hasPermission(props.resource.permission_codes.update),
);
const canDelete = computed(
  () =>
    props.resource.capabilities.delete &&
    hasPermission(props.resource.permission_codes.delete),
);
const canImport = computed(
  () =>
    props.resource.capabilities.importable &&
    hasPermission(props.resource.permission_codes.create),
);
const canExport = computed(
  () =>
    props.resource.capabilities.exportable &&
    hasPermission(props.resource.permission_codes.view),
);
const canBulkDelete = computed(
  () =>
    props.resource.capabilities.bulk_actions &&
    canDelete.value,
);
const canCancelImportBatchAction = computed(() => canCancelImportBatch());
const canRetryImportBatchAction = computed(() => canRetryImportBatch());
const canDownloadImportBatchReportAction = computed(() => canDownloadImportBatchReport());
const canDownloadImportBatchSourceAction = computed(() => canDownloadImportBatchSource());
const hasSelectedImportBatchActions = computed(() => {
  const batch = selectedImportBatch.value;
  if (!batch) {
    return false;
  }
  return (
    (canCancelImportBatchAction.value && batch.can_cancel) ||
    (canRetryImportBatchAction.value && batch.can_retry) ||
    (canDownloadImportBatchSourceAction.value && Boolean(batch.source_artifact_path)) ||
    canDownloadImportBatchReportAction.value
  );
});
const createLabel = computed(() => `新增${props.resource.label}`);
const updateLabel = computed(() => "保存修改");
const summaryItems = computed(() => props.buildSummaryItems?.(rows.value, total.value) ?? []);
const detailTitle = computed(() => {
  if (!detailRow.value) {
    return `${props.resource.label}详情`;
  }
  return props.detailTitle?.(detailRow.value) ?? `${props.resource.label}详情`;
});
const detailDescription = computed(() => {
  if (!detailRow.value) {
    return "";
  }
  return props.detailDescription?.(detailRow.value) ?? props.resource.description ?? "";
});
const detailSummaryItems = computed(() =>
  detailRow.value ? props.buildDetailSummaryItems?.(detailRow.value) ?? [] : [],
);
const detailSections = computed(() =>
  detailRow.value ? props.buildDetailSections?.(detailRow.value) ?? buildDefaultDetailSections(detailRow.value) : [],
);
const resolvedFormSections = computed(() =>
  props.formSections.map((section) => ({
    ...section,
    fields: section.fields.map((field) => {
      const relationField = resolveRelationField(field.key);
      if (!relationField) {
        return {
          ...field,
          options: relationOptions.value[field.key] ?? field.options,
        };
      }

      const loadingHint = relationOptionLoading.value[field.key] ? "正在加载远程选项..." : "";
      const hint = loadingHint || relationOptionHints.value[field.key] || relationField.help_text || "";

      return {
        ...field,
        options: relationOptions.value[field.key] ?? field.options,
        remoteOptions: {
          enabled: true,
          searchValue: relationOptionKeywords.value[field.key] ?? "",
          searchPlaceholder: `搜索${field.label}`,
          loading: Boolean(relationOptionLoading.value[field.key]),
          hint,
          onSearch: (keyword: string) => handleRelationOptionSearch(field.key, keyword),
        },
      };
    }),
  })),
);

const actionColumn = computed<SchemaTableColumn<Record<string, unknown>>>(() => {
  const actions: SchemaAction<Record<string, unknown>>[] = [];
  if (canUpdate.value) {
    actions.push({
      key: "edit",
      label: "编辑",
      onClick: (row) => openEditDialog(row),
    });
  }
  if (canDelete.value) {
    actions.push({
      key: "delete",
      label: "删除",
      buttonType: "danger",
      onClick: async (row) => {
        await handleDelete(row);
      },
    });
  }
  return {
    key: "actions",
    label: "操作",
    kind: "actions",
    width: "140px",
    actions,
  };
});

const tableColumnsWithActions = computed(() =>
  [
    ...(canBulkDelete.value ? [selectionColumn.value] : []),
    ...props.tableColumns,
    ...(actionColumn.value.actions && actionColumn.value.actions.length > 0 ? [actionColumn.value] : []),
  ],
);

const selectionColumn = computed<SchemaTableColumn<Record<string, unknown>>>(() => ({
  key: "select",
  label: "",
  width: "48px",
  align: "center",
}));
const importHistoryTotalPages = computed(() =>
  Math.max(1, Math.ceil(importHistoryTotal.value / importHistoryPageSize.value)),
);
const importHistoryRangeStart = computed(() =>
  importHistoryTotal.value === 0 ? 0 : (importHistoryPage.value - 1) * importHistoryPageSize.value + 1,
);
const importHistoryRangeEnd = computed(() =>
  Math.min(importHistoryPage.value * importHistoryPageSize.value, importHistoryTotal.value),
);

function resetFormModel() {
  const next = buildEmptyFormModel(props.resource);
  Object.keys(formModel).forEach((key) => {
    delete formModel[key];
  });
  Object.assign(formModel, next);
}

function updateFormModel(next: Record<string, unknown>) {
  Object.assign(formModel, next);
}

function buildQuery(): Record<string, string | number> {
  const query: Record<string, string | number> = {
    page: page.value,
    page_size: pageSize.value,
  };
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== "") {
      query[key] = value;
    }
  });
  return query;
}

async function loadRows() {
  loading.value = true;
  errorMessage.value = "";
  try {
    const response = await fetchAdminResourceList<Record<string, unknown>>(
      props.resource.base_path,
      buildQuery(),
    );
    rows.value = response.items;
    total.value = response.total;
    reconcileSelection();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载资源数据失败。";
  } finally {
    loading.value = false;
  }
}

function openCreateDialog() {
  fieldErrors.value = {};
  submitError.value = "";
  isEditing.value = false;
  editingRow.value = null;
  resetFormModel();
  modalOpen.value = true;
}

function openEditDialog(row: Record<string, unknown>) {
  fieldErrors.value = {};
  submitError.value = "";
  isEditing.value = true;
  editingRow.value = row;
  const next = buildFormModelFromRow(props.resource, row);
  Object.keys(formModel).forEach((key) => {
    delete formModel[key];
  });
  Object.assign(formModel, next);
  modalOpen.value = true;
}

function openDetailDialog(row: Record<string, unknown>) {
  detailRow.value = row;
}

function closeDetailDialog() {
  detailRow.value = null;
}

function editDetailRow() {
  if (!detailRow.value) {
    return;
  }

  const row = detailRow.value;
  closeDetailDialog();
  openEditDialog(row);
}

function closeDialog() {
  modalOpen.value = false;
  submitError.value = "";
  fieldErrors.value = {};
}

function updateFilters(next: Record<string, string>) {
  Object.assign(filters, next);
  page.value = 1;
}

function resetFilters() {
  Object.keys(filters).forEach((key) => {
    filters[key] = "";
  });
  page.value = 1;
  void loadRows();
}

function handlePageSizeChange(next: number) {
  pageSize.value = next;
  page.value = 1;
}

async function submitForm() {
  submitting.value = true;
  submitError.value = "";
  try {
    if (isEditing.value && editingRow.value) {
      const payload = props.buildUpdatePayload
        ? props.buildUpdatePayload(formModel, editingRow.value)
        : { ...formModel };
      await updateAdminResourceItem(
        props.resource.base_path,
        String(editingRow.value[rowKey.value]),
        payload,
      );
    } else {
      const payload = props.buildCreatePayload
        ? props.buildCreatePayload(formModel)
        : { ...formModel };
      await createAdminResourceItem(props.resource.base_path, payload);
    }

    closeDialog();
    await loadRows();
  } catch (error) {
    submitError.value = error instanceof Error ? error.message : "保存失败。";
  } finally {
    submitting.value = false;
  }
}

async function handleDelete(row: Record<string, unknown>) {
  try {
    await deleteAdminResourceItem(props.resource.base_path, String(row[rowKey.value]));
    await loadRows();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "删除失败。";
  }
}

async function handleBulkDelete() {
  if (selectedIds.value.size === 0) {
    return;
  }

  submitting.value = true;
  errorMessage.value = "";
  try {
    const result = await bulkDeleteAdminResource(
      props.resource.base_path,
      Array.from(selectedIds.value),
    );
    selectedIds.value = new Set();
    await loadRows();
    if (result.failed > 0) {
      errorMessage.value = `批量删除完成，成功 ${result.succeeded} 项，失败 ${result.failed} 项。`;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "批量删除失败。";
  } finally {
    submitting.value = false;
  }
}

async function handleExport() {
  try {
    const blob = await exportAdminResource(props.resource.base_path, buildQuery(), "json");
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${props.resource.path}-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "")}.json`;
    link.click();
    URL.revokeObjectURL(url);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "导出失败。";
  }
}

function openImportPicker() {
  importInputRef.value?.click();
}

async function openImportHistory() {
  importHistoryModalOpen.value = true;
  importHistoryPage.value = 1;
  await loadImportHistory();
}

async function loadImportHistory() {
  importHistoryLoading.value = true;
  importHistoryError.value = "";
  try {
    const response = await fetchAdminImportBatches({
      resource: props.resource.path,
      status: importHistoryStatus.value,
      page: importHistoryPage.value,
      page_size: importHistoryPageSize.value,
    });
    importBatches.value = response.items;
    importHistoryTotal.value = response.total;
    if (
      selectedImportBatch.value &&
      !response.items.some((item) => item.batch_id === selectedImportBatch.value?.batch_id)
    ) {
      selectedImportBatch.value = null;
      selectedImportBatchEvents.value = [];
    }
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "加载导入历史失败。";
  } finally {
    importHistoryLoading.value = false;
  }
}

function handleImportHistoryStatusChange(value: string | string[]) {
  importHistoryStatus.value = Array.isArray(value) ? value[0] ?? "" : value;
  importHistoryPage.value = 1;
  selectedImportBatch.value = null;
  void loadImportHistory();
}

function handleImportHistoryPageChange(nextPage: number) {
  importHistoryPage.value = nextPage;
  void loadImportHistory();
}

function handleImportHistoryPageSizeChange(nextPageSize: number) {
  importHistoryPageSize.value = nextPageSize;
  importHistoryPage.value = 1;
  void loadImportHistory();
}

async function selectImportBatch(batchId: string) {
  importBatchDetailLoading.value = true;
  try {
    const [batch, events] = await Promise.all([
      fetchAdminImportBatch(batchId),
      fetchAdminImportBatchEvents(batchId),
    ]);
    selectedImportBatch.value = batch;
    selectedImportBatchEvents.value = events;
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "加载批次详情失败。";
  } finally {
    importBatchDetailLoading.value = false;
  }
}

async function cancelSelectedImportBatch() {
  if (!selectedImportBatch.value) {
    return;
  }
  importBatchActionLoading.value = true;
  importHistoryError.value = "";
  try {
    const batch = await cancelAdminImportBatch(selectedImportBatch.value.batch_id);
    await loadImportHistory();
    await selectImportBatch(batch.batch_id);
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "取消批次失败。";
  } finally {
    importBatchActionLoading.value = false;
  }
}

async function retrySelectedImportBatch() {
  if (!selectedImportBatch.value) {
    return;
  }
  importBatchActionLoading.value = true;
  importHistoryError.value = "";
  try {
    const batch = await retryAdminImportBatch(selectedImportBatch.value.batch_id);
    await loadImportHistory();
    await selectImportBatch(batch.batch_id);
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "重试批次失败。";
  } finally {
    importBatchActionLoading.value = false;
  }
}

async function downloadSelectedImportBatchReport(format: "json" | "csv") {
  if (!selectedImportBatch.value) {
    return;
  }

  importBatchReportDownloading.value = true;
  importHistoryError.value = "";
  try {
    const batchId = selectedImportBatch.value.batch_id;
    const blob = await downloadAdminImportBatchReport(batchId, format);
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${batchId}-import-report.${format}`;
    link.click();
    URL.revokeObjectURL(url);
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "下载批次报告失败。";
  } finally {
    importBatchReportDownloading.value = false;
  }
}

async function downloadSelectedImportBatchSource() {
  if (!selectedImportBatch.value) {
    return;
  }

  importBatchReportDownloading.value = true;
  importHistoryError.value = "";
  try {
    const batch = selectedImportBatch.value;
    const blob = await downloadAdminImportBatchSource(batch.batch_id);
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = batch.source_filename || `${batch.batch_id}-source.json`;
    link.click();
    URL.revokeObjectURL(url);
  } catch (error) {
    importHistoryError.value = error instanceof Error ? error.message : "下载源文件失败。";
  } finally {
    importBatchReportDownloading.value = false;
  }
}

function showImportResult(
  result: AdminResourceImportResponse,
  totalItems: number,
  stage: "dry-run" | "commit",
  sourceItems: Record<string, unknown>[] = [],
  open = result.failed > 0,
) {
  importResult.value = buildImportResultView(result, totalItems, stage, props.resource.label, sourceItems);
  importResultModalOpen.value = open;
}

function formatImportSourcePreview(sourceItem: Record<string, unknown> | undefined): string {
  const formatted = formatImportSourceItem(sourceItem);
  return formatted.length > 180 ? `${formatted.slice(0, 180)}...` : formatted;
}

function formatImportBatchStatusLabel(status: string): string {
  const labels: Record<string, string> = {
    validated: "预检通过",
    failed: "预检失败",
    completed: "已完成",
    completed_with_errors: "部分完成",
    queued: "排队中",
    processing: "处理中",
    cancelling: "取消中",
    cancelled: "已取消",
  };
  return labels[status] ?? status;
}

function formatImportBatchEventType(eventType: string): string {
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

function formatImportBatchProgress(batch: AdminImportBatch): string {
  return `${batch.progress}% (${batch.processed}/${batch.total})`;
}

function formatImportBatchActionHint(batch: AdminImportBatch): string {
  if (batch.can_cancel) {
    return "可取消";
  }
  if (batch.can_retry) {
    return "可重试";
  }
  return "无需处理";
}

function formatImportBatchTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}

function formatImportBatchErrorSummary(batch: AdminImportBatch): string {
  if (batch.failed === 0 || batch.error_summary.length === 0) {
    return "无错误";
  }
  const first = batch.error_summary[0];
  const rowNumber = formatImportBatchErrorRow(first);
  return `${rowNumber}：${first.message || "导入错误"}`;
}

function formatImportBatchErrorRow(error: AdminImportBatch["error_summary"][number]): string {
  if (typeof error.row_number === "number") {
    return `第 ${error.row_number} 行`;
  }
  if (typeof error.index === "number") {
    return `第 ${error.index + 1} 行`;
  }
  return "未知行";
}

function formatImportBatchFieldErrors(
  fields: NonNullable<AdminImportBatch["error_summary"][number]["fields"]>,
): string {
  return fields
    .map((field) => {
      const name = field.field || "行级错误";
      const type = field.type ? ` (${field.type})` : "";
      return `${name}: ${field.message || "导入错误"}${type}`;
    })
    .join("; ");
}

function formatImportBatchSnapshot(snapshot: Record<string, unknown>): string {
  return JSON.stringify(snapshot, null, 2);
}

function downloadTextFile(content: string, filename: string, mimeType: string) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function downloadImportErrorReport(format: "json" | "csv") {
  if (!importResult.value) {
    return;
  }

  const timestamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, "");
  const filename = `${props.resource.path}-import-errors-${timestamp}.${format}`;
  if (format === "json") {
    downloadTextFile(
      buildImportErrorReportJson(importResult.value, props.resource.path),
      filename,
      "application/json;charset=utf-8",
    );
    return;
  }

  downloadTextFile(
    buildImportErrorReportCsv(importResult.value),
    filename,
    "text/csv;charset=utf-8",
  );
}

async function handleImportFileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  input.value = "";
  if (!file) {
    return;
  }

  submitting.value = true;
  errorMessage.value = "";
  try {
    try {
      const idempotencyKey = `${props.resource.path}:${file.name}:${file.size}:${file.lastModified}`;
      const job = await createAdminResourceImportJob(props.resource.base_path, file, false, idempotencyKey);
      errorMessage.value = `异步导入任务已创建：${job.batch_id}，当前状态 ${formatImportBatchStatusLabel(job.status)}。`;
      importHistoryModalOpen.value = true;
      importHistoryPage.value = 1;
      await loadImportHistory();
      await selectImportBatch(job.batch_id);
      return;
    } catch (jobError) {
      const message = jobError instanceof Error ? jobError.message : "";
      if (!message.includes("Async import is disabled")) {
        throw jobError;
      }
    }

    const content = await file.text();
    const parsed = JSON.parse(content) as unknown;
    const items = Array.isArray(parsed)
      ? parsed
      : parsed && typeof parsed === "object" && Array.isArray((parsed as { items?: unknown }).items)
        ? (parsed as { items: unknown[] }).items
        : null;
    if (!items || !items.every((item) => item && typeof item === "object" && !Array.isArray(item))) {
      throw new Error("导入文件必须是 JSON 数组，或包含 items 数组的对象。");
    }
    const result = await importAdminResource(
      props.resource.base_path,
      items as Record<string, unknown>[],
      true,
    );
    showImportResult(result, items.length, "dry-run", items as Record<string, unknown>[]);
    if (result.failed > 0) {
      errorMessage.value = `导入预检失败，${result.failed} 项需要修正。已打开详情面板。`;
      return;
    }
    const commitResult = await importAdminResource(
      props.resource.base_path,
      items as Record<string, unknown>[],
      false,
    );
    showImportResult(
      commitResult,
      items.length,
      "commit",
      items as Record<string, unknown>[],
      commitResult.failed > 0,
    );
    await loadRows();
    if (commitResult.failed > 0) {
      errorMessage.value = `导入完成，新增 ${commitResult.created} 项，失败 ${commitResult.failed} 项。已打开详情面板。`;
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "导入失败。";
  } finally {
    submitting.value = false;
  }
}

function resolveRowId(row: Record<string, unknown>): string {
  return String(row[rowKey.value] ?? "");
}

function isRowSelected(row: Record<string, unknown>): boolean {
  return selectedIds.value.has(resolveRowId(row));
}

function toggleRowSelection(row: Record<string, unknown>) {
  const id = resolveRowId(row);
  if (!id) {
    return;
  }
  const next = new Set(selectedIds.value);
  if (next.has(id)) {
    next.delete(id);
  } else {
    next.add(id);
  }
  selectedIds.value = next;
}

function reconcileSelection() {
  const visibleIds = new Set(rows.value.map((row) => resolveRowId(row)).filter(Boolean));
  selectedIds.value = new Set(Array.from(selectedIds.value).filter((id) => visibleIds.has(id)));
}

function formatDetailValue(value: unknown): string | number | boolean | null | undefined {
  if (value === null || value === undefined || typeof value !== "object") {
    return value as string | number | boolean | null | undefined;
  }

  return JSON.stringify(value, null, 2);
}

function buildDefaultDetailSections(row: Record<string, unknown>): SchemaDetailSection[] {
  return [
    {
      key: "resource",
      title: "资源详情",
      fields: props.resource.detail_fields.map((fieldName) => {
        const field = props.resource.fields.find((item) => item.name === fieldName);
        const value = row[fieldName];
        return {
          key: fieldName,
          label: field?.label ?? fieldName,
          value: formatDetailValue(value),
          preformatted: Boolean(value && typeof value === "object"),
        };
      }),
    },
  ];
}

function patchRelationOptionsRecord(
  target: typeof relationOptions,
  key: string,
  value: Array<{ label: string; value: string }>,
) {
  target.value = {
    ...target.value,
    [key]: value,
  };
}

function patchRelationStringRecord(target: typeof relationOptionHints, key: string, value: string) {
  target.value = {
    ...target.value,
    [key]: value,
  };
}

function patchRelationBooleanRecord(target: typeof relationOptionLoading, key: string, value: boolean) {
  target.value = {
    ...target.value,
    [key]: value,
  };
}

function resolveRelationField(key: string): AdminResourceFieldMeta | undefined {
  return props.resource.fields.find(
    (field) => field.name === key && field.visible_in_form && Boolean(field.relation?.remote_options_path),
  );
}

function getRelationFields(): AdminResourceFieldMeta[] {
  return props.resource.fields.filter(
    (field) => field.visible_in_form && Boolean(field.relation?.remote_options_path),
  );
}

function buildRelationOptionHint(total: number, keyword: string): string {
  if (total > RELATION_OPTIONS_PAGE_SIZE) {
    return keyword
      ? `找到 ${total} 个匹配项，当前显示前 ${RELATION_OPTIONS_PAGE_SIZE} 个，请继续输入关键词缩小范围。`
      : `共有 ${total} 个选项，当前显示前 ${RELATION_OPTIONS_PAGE_SIZE} 个，可输入关键词搜索。`;
  }

  if (keyword) {
    return total > 0 ? `找到 ${total} 个匹配项。` : "未找到匹配选项。";
  }

  return "";
}

function withCurrentRelationOption(
  field: AdminResourceFieldMeta,
  options: Array<{ label: string; value: string }>,
): Array<{ label: string; value: string }> {
  const value = formModel[field.name];
  if (value === null || value === undefined || value === "" || Array.isArray(value)) {
    return options;
  }

  const optionValue = String(value);
  if (options.some((option) => option.value === optionValue)) {
    return options;
  }

  return [
    ...options,
    {
      label: `当前值：${optionValue}`,
      value: optionValue,
    },
  ];
}

async function loadRelationOptionsForField(field: AdminResourceFieldMeta, keyword = "") {
  const relation = field.relation;
  if (!relation?.remote_options_path) {
    return;
  }

  const requestId = relationOptionRequestSeq + 1;
  relationOptionRequestSeq = requestId;
  relationOptionRequestIds.set(field.name, requestId);
  relationOptionKeywords.value = {
    ...relationOptionKeywords.value,
    [field.name]: keyword,
  };
  patchRelationBooleanRecord(relationOptionLoading, field.name, true);
  patchRelationStringRecord(relationOptionHints, field.name, "");

  try {
    const response = await fetchAdminResourceList<Record<string, unknown>>(
      relation.remote_options_path,
      {
        page: 1,
        page_size: RELATION_OPTIONS_PAGE_SIZE,
        q: keyword,
      },
    );
    if (relationOptionRequestIds.get(field.name) !== requestId) {
      return;
    }

    const labelField = relation.label_field ?? "name";
    const valueField = relation.value_field ?? "id";
    const options = [
      ...(field.required ? [] : [{ label: "不选择", value: "" }]),
      ...response.items.map((item) => ({
        label: String(item[labelField] ?? item[valueField] ?? ""),
        value: String(item[valueField] ?? ""),
      })),
    ];

    patchRelationOptionsRecord(
      relationOptions,
      field.name,
      withCurrentRelationOption(field, options),
    );
    patchRelationStringRecord(
      relationOptionHints,
      field.name,
      buildRelationOptionHint(response.total, keyword),
    );
  } catch {
    if (relationOptionRequestIds.get(field.name) !== requestId) {
      return;
    }
    patchRelationOptionsRecord(
      relationOptions,
      field.name,
      field.required ? [] : [{ label: "选项加载失败", value: "" }],
    );
    patchRelationStringRecord(relationOptionHints, field.name, "选项加载失败，可输入关键词重试。");
  } finally {
    if (relationOptionRequestIds.get(field.name) === requestId) {
      patchRelationBooleanRecord(relationOptionLoading, field.name, false);
    }
  }
}

function handleRelationOptionSearch(fieldKey: string, keyword: string) {
  const field = resolveRelationField(fieldKey);
  if (!field) {
    return;
  }

  const normalizedKeyword = keyword.trim();
  relationOptionKeywords.value = {
    ...relationOptionKeywords.value,
    [field.name]: normalizedKeyword,
  };

  const existingTimer = relationOptionSearchTimers.get(field.name);
  if (existingTimer) {
    clearTimeout(existingTimer);
  }

  relationOptionSearchTimers.set(
    field.name,
    setTimeout(() => {
      void loadRelationOptionsForField(field, normalizedKeyword);
      relationOptionSearchTimers.delete(field.name);
    }, 250),
  );
}

async function loadRelationOptions() {
  await Promise.all(getRelationFields().map((field) => loadRelationOptionsForField(field)));
}

watch([page, pageSize], () => {
  void loadRows();
});

onMounted(() => {
  void loadRows();
  void loadRelationOptions();
});

onUnmounted(() => {
  relationOptionSearchTimers.forEach((timer) => clearTimeout(timer));
  relationOptionSearchTimers.clear();
});
</script>
