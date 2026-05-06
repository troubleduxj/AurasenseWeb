<template>
  <SchemaListSection
    :title="title"
    :description="description"
    :meta="meta"
    :columns="columnsWithTree"
    :rows="rows"
    :row-key="rowKey"
    :row-class-name="rowClassName"
    :on-row-click="onRowClick"
    :loading="loading"
    :error-message="errorMessage"
    :loading-text="loadingText"
    :empty-text="emptyText"
    :headerless="headerless"
    :paginated="paginated"
    :page="page"
    :page-size="pageSize"
    :page-size-options="pageSizeOptions"
    :total="total"
    :remote-pagination="remotePagination"
    :table-class="tableClass"
    @update:page="emit('update:page', $event)"
    @update:page-size="emit('update:pageSize', $event)"
  >
    <template #[treeCellSlotName]="slotProps">
      <div
        class="menu-tree-cell"
        :style="{ '--menu-tree-depth': String(slotProps.row.depth) }"
      >
        <button
          v-if="slotProps.row.children.length > 0"
          type="button"
          class="menu-tree-toggle"
          :aria-label="isExpanded(slotProps.row.id) ? collapseLabel : expandLabel"
          :title="isExpanded(slotProps.row.id) ? collapseLabel : expandLabel"
          @click.stop="emit('toggle-expanded', slotProps.row.id)"
        >
          <svg viewBox="0 0 16 16" fill="none" :class="{ 'menu-tree-toggle-icon-expanded': isExpanded(slotProps.row.id) }">
            <path d="M5.5 3.5L10.5 8L5.5 12.5" />
          </svg>
        </button>
        <span v-else class="menu-tree-toggle-placeholder" aria-hidden="true"></span>

        <slot name="treeCell" v-bind="slotProps">
          <div class="menu-tree-copy">
            <strong>{{ slotProps.value }}</strong>
          </div>
        </slot>
      </div>
    </template>

    <template v-for="slotName in forwardedCellSlotNames" :key="slotName" #[slotName]="slotProps">
      <slot :name="slotName" v-bind="slotProps" />
    </template>

    <template v-if="slots.toolbarLeading" #toolbarLeading>
      <slot name="toolbarLeading" />
    </template>

    <template v-if="slots.toolbarActions" #toolbarActions>
      <slot name="toolbarActions" />
    </template>
  </SchemaListSection>
</template>

<script setup lang="ts" generic="Row extends { id: string; depth: number; children: Row[] } & Record<string, unknown>">
import { computed, useSlots } from "vue";
import { useI18n } from "vue-i18n";

import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";

const props = withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    meta?: string | number;
    rows: Row[];
    columns: SchemaTableColumn<Row>[];
    treeColumnKey: string;
    rowKey: keyof Row | ((row: Row) => string);
    expandedIds: string[];
    rowClassName?: (row: Row) => string | null | undefined;
    onRowClick?: (row: Row) => void;
    loading?: boolean;
    errorMessage?: string;
    loadingText?: string;
    emptyText?: string;
    headerless?: boolean;
    paginated?: boolean;
    page?: number;
    pageSize?: number;
    pageSizeOptions?: number[];
    total?: number;
    remotePagination?: boolean;
    tableClass?: string;
    expandLabel?: string;
    collapseLabel?: string;
  }>(),
  {
    title: "",
    description: "",
    meta: "",
    rowClassName: undefined,
    onRowClick: undefined,
    loading: false,
    errorMessage: "",
    loadingText: "",
    emptyText: "",
    headerless: false,
    paginated: false,
    tableClass: "menu-tree-table",
    expandLabel: "",
    collapseLabel: "",
  },
);

const emit = defineEmits<{
  (event: "toggle-expanded", value: string): void;
  (event: "update:page", value: number): void;
  (event: "update:pageSize", value: number): void;
}>();

const slots = useSlots();
const { t } = useI18n();

const treeCellSlotName = computed(() => `cell-${props.treeColumnKey}`);
const forwardedCellSlotNames = computed(() =>
  Object.keys(slots).filter((name) => name.startsWith("cell-") && name !== treeCellSlotName.value),
);
const columnsWithTree = computed<SchemaTableColumn<Row>[]>(() =>
  props.columns.map((column) =>
    column.key === props.treeColumnKey
      ? {
          ...column,
          kind: column.kind ?? "text",
        }
      : column,
  ),
);
const expandLabel = computed(() => props.expandLabel || t("layout.expandSidebar"));
const collapseLabel = computed(() => props.collapseLabel || t("layout.collapseSidebar"));

function isExpanded(rowId: string): boolean {
  return props.expandedIds.includes(rowId);
}
</script>
