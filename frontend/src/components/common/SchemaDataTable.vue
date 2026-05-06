<template>
  <BaseEmptyState v-if="errorMessage" tone="danger" :message="errorMessage" />
  <BaseEmptyState v-else-if="loading" tone="info" :message="resolvedLoadingText" />

  <BaseTableShell>
    <table :class="['data-table', tableClass]">
      <thead>
        <tr>
          <th
            v-for="column in columns"
            :key="column.key"
            :class="[column.headerClassName, resolveAlignClass(column.align)]"
            :style="resolveColumnStyle(column)"
          >
            {{ column.label }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="row in visibleRows"
          :key="resolveRowKey(row)"
          :class="resolveRowClass(row)"
          @click="props.onRowClick?.(row)"
        >
          <td
            v-for="column in columns"
            :key="column.key"
            :class="[column.cellClassName, resolveAlignClass(column.align)]"
            :style="resolveColumnStyle(column)"
          >
            <slot
              :name="`cell-${column.key}`"
              :column="column"
              :row="row"
              :value="resolveValue(row, column)"
            >
              <template v-if="column.kind === 'meta'">
                <strong>{{ formatValue(row, column) }}</strong>
                <div v-if="hasMeta(row, column)" class="table-meta">
                  {{ formatMeta(row, column) }}
                </div>
              </template>

              <template v-else-if="column.kind === 'status'">
                <BaseStatusPill :label="formatValue(row, column)" :tone="resolveTone(row, column)" />
              </template>

              <template v-else-if="column.kind === 'tag'">
                <BaseStatusPill kind="tag" :label="formatValue(row, column)" :show-dot="false" />
              </template>

              <template v-else-if="column.kind === 'actions'">
                <div v-if="resolveVisibleActions(row, column).length > 0" class="table-actions">
                  <BaseButton
                    v-for="action in resolveVisibleActions(row, column)"
                    :key="action.key"
                    :variant="action.buttonType ?? 'ghost'"
                    :disabled="isActionDisabled(action, row)"
                    :loading="isActionLoading(action, row)"
                    @click.stop="action.onClick(row)"
                  >
                    {{ isActionLoading(action, row) ? action.loadingLabel ?? action.label : action.label }}
                  </BaseButton>
                </div>
                <span v-else class="table-action-placeholder">-</span>
              </template>

              <template v-else-if="column.strong">
                <strong>{{ formatValue(row, column) }}</strong>
              </template>

              <template v-else>
                {{ formatValue(row, column) }}
              </template>
            </slot>
          </td>
        </tr>
        <tr v-if="!loading && rows.length === 0">
          <td :colspan="columns.length" class="empty-cell">
            <BaseEmptyState tone="muted" compact :message="resolvedEmptyText" />
          </td>
        </tr>
      </tbody>
    </table>
  </BaseTableShell>

  <BasePagination
    v-if="showPagination"
    :page="resolvedPage"
    :page-size="resolvedPageSize"
    :total="totalItems"
    :total-pages="totalPages"
    :start="visibleRangeStart"
    :end="visibleRangeEnd"
    :page-size-options="resolvedPageSizeOptions"
    :pagination-mode="resolvedTableSettings.pagination_mode"
    :show-total="resolvedTableSettings.show_total"
    :show-page-size-selector="resolvedTableSettings.show_page_size_selector"
    :show-quick-jumper="resolvedTableSettings.show_quick_jumper"
    :disabled="loading"
    @update:page="emit('update:page', $event)"
    @update:page-size="emit('update:pageSize', $event)"
  />
</template>

<script setup lang="ts" generic="Row extends Record<string, unknown>">
import { computed, type CSSProperties, watch } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BasePagination from "@/components/common/BasePagination.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import BaseTableShell from "@/components/common/BaseTableShell.vue";
import type { SchemaAction, SchemaColumnAlign, SchemaTableColumn } from "@/components/common/displaySchema";
import { useTableSettings } from "@/composables/useTableSettings";

const props = withDefaults(
  defineProps<{
    rows: Row[];
    columns: SchemaTableColumn<Row>[];
    rowKey: keyof Row | ((row: Row) => string);
    rowClassName?: (row: Row) => string | null | undefined;
    onRowClick?: (row: Row) => void;
    loading?: boolean;
    errorMessage?: string;
    loadingText?: string;
    emptyText?: string;
    paginated?: boolean;
    page?: number;
    pageSize?: number;
    pageSizeOptions?: number[];
    total?: number;
    remotePagination?: boolean;
    tableClass?: string;
  }>(),
  {
    loading: false,
    errorMessage: "",
    loadingText: "",
    emptyText: "",
    paginated: false,
    tableClass: "",
  },
);

const emit = defineEmits<{
  (event: "update:page", value: number): void;
  (event: "update:pageSize", value: number): void;
}>();

const { t } = useI18n();
const tableSettings = useTableSettings();

const resolvedLoadingText = computed(() => props.loadingText || t("common.loading"));
const resolvedEmptyText = computed(() => props.emptyText || t("common.noData"));
const resolvedTableSettings = computed(() => tableSettings.value);
const resolvedPageSize = computed(() =>
  Math.max(1, Math.floor(props.pageSize ?? resolvedTableSettings.value.page_size)),
);
const totalItems = computed(() => Math.max(0, Math.floor(props.total ?? props.rows.length)));
const totalPages = computed(() =>
  totalItems.value > 0 ? Math.max(1, Math.ceil(totalItems.value / resolvedPageSize.value)) : 1,
);
const resolvedPage = computed(() => Math.min(Math.max(1, Math.floor(props.page ?? 1)), totalPages.value));
const resolvedPageSizeOptions = computed(
  () => props.pageSizeOptions ?? resolvedTableSettings.value.page_size_options,
);
const visibleRows = computed(() => {
  if (!props.paginated) {
    return props.rows;
  }

  if (props.remotePagination) {
    return props.rows;
  }

  const start = (resolvedPage.value - 1) * resolvedPageSize.value;
  return props.rows.slice(start, start + resolvedPageSize.value);
});
const visibleRangeStart = computed(() =>
  totalItems.value === 0 ? 0 : (resolvedPage.value - 1) * resolvedPageSize.value + 1,
);
const visibleRangeEnd = computed(() => {
  if (totalItems.value === 0) {
    return 0;
  }

  if (props.remotePagination) {
    return Math.min(visibleRangeStart.value + props.rows.length - 1, totalItems.value);
  }

  return Math.min(resolvedPage.value * resolvedPageSize.value, totalItems.value);
});
const showPagination = computed(() => props.paginated && totalItems.value > 0);

watch(
  () => [props.paginated, resolvedPage.value, totalPages.value] as const,
  ([paginated, page, pages]) => {
    if (!paginated) {
      return;
    }

    if (props.page !== page) {
      emit("update:page", Math.min(page, pages));
    }
  },
  { immediate: true },
);

function resolveRowKey(row: Row): string {
  if (typeof props.rowKey === "function") {
    return props.rowKey(row);
  }

  return String(row[props.rowKey] ?? "");
}

function resolveRowClass(row: Row): string {
  return props.rowClassName?.(row) ?? "";
}

function resolveValue(row: Row, column: SchemaTableColumn<Row>): unknown {
  if (column.value) {
    return column.value(row);
  }

  return row[column.key];
}

function resolveMeta(row: Row, column: SchemaTableColumn<Row>): unknown {
  return column.meta?.(row);
}

function resolveTone(row: Row, column: SchemaTableColumn<Row>): string {
  return column.tone?.(row) ?? "offline";
}

function resolveVisibleActions(row: Row, column: SchemaTableColumn<Row>): SchemaAction<Row>[] {
  return (column.actions ?? []).filter((action) => action.visible?.(row) ?? true);
}

function isActionLoading(action: SchemaAction<Row>, row: Row): boolean {
  return action.loading?.(row) ?? false;
}

function isActionDisabled(action: SchemaAction<Row>, row: Row): boolean {
  return Boolean(action.disabled?.(row) || isActionLoading(action, row));
}

function resolveAlignClass(align: SchemaColumnAlign | undefined): string {
  if (align === "center") {
    return "schema-cell-center";
  }

  if (align === "right") {
    return "schema-cell-right";
  }

  return "";
}

function resolveColumnStyle(column: SchemaTableColumn<Row>): CSSProperties | undefined {
  if (!column.width) {
    return undefined;
  }

  return {
    width: column.width,
  };
}

function formatScalar(value: unknown, emptyText = "-"): string {
  if (value === null || value === undefined || value === "") {
    return emptyText;
  }

  return String(value);
}

function formatValue(row: Row, column: SchemaTableColumn<Row>): string {
  return formatScalar(resolveValue(row, column), column.emptyText ?? "-");
}

function formatMeta(row: Row, column: SchemaTableColumn<Row>): string {
  return formatScalar(resolveMeta(row, column), column.emptyText ?? "-");
}

function hasMeta(row: Row, column: SchemaTableColumn<Row>): boolean {
  const value = resolveMeta(row, column);
  return value !== null && value !== undefined && value !== "";
}
</script>
