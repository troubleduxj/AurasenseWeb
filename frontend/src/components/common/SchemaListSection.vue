<template>
  <BasePanel class="schema-list-section">
    <MonitorSectionHeader
      v-if="!headerless && title"
      class="schema-list-section__header"
      :title="title || ''"
      :description="description || ''"
      :meta="meta ?? ''"
    />

    <SchemaListToolbar
      v-if="showToolbar"
      class="schema-list-section__toolbar"
      :title="toolbarTitle"
      :description="toolbarDescription"
      :selection-count="toolbarSelectionCount"
      :selection-label="resolvedToolbarSelectionLabel"
      :selection-unit="resolvedToolbarSelectionUnit"
    >
      <template #leading>
        <slot name="toolbarLeading" />
      </template>

      <template #actions>
        <slot name="toolbarActions" />
      </template>
    </SchemaListToolbar>

    <div class="schema-list-section__table">
      <SchemaDataTable
        :columns="columns"
        :rows="rows"
        :row-key="rowKey"
        :row-class-name="rowClassName"
        :on-row-click="onRowClick"
        :loading="loading"
        :error-message="errorMessage"
        :loading-text="resolvedLoadingText"
        :empty-text="resolvedEmptyText"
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
        <template v-for="slotName in tableSlotNames" :key="slotName" #[slotName]="slotProps">
          <slot :name="slotName" v-bind="slotProps" />
        </template>
      </SchemaDataTable>
    </div>
  </BasePanel>
</template>

<script setup lang="ts" generic="Row extends Record<string, unknown>">
import { computed, useSlots } from "vue";
import { useI18n } from "vue-i18n";

import BasePanel from "@/components/common/BasePanel.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import SchemaDataTable from "./SchemaDataTable.vue";
import SchemaListToolbar from "./SchemaListToolbar.vue";

const slots = useSlots();

const props = withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    meta?: string | number;
    rows: Row[];
    columns: SchemaTableColumn<Row>[];
    rowKey: keyof Row | ((row: Row) => string);
    rowClassName?: (row: Row) => string | null | undefined;
    onRowClick?: (row: Row) => void;
    loading?: boolean;
    errorMessage?: string;
    loadingText?: string;
    emptyText?: string;
    toolbarTitle?: string;
    toolbarDescription?: string;
    toolbarSelectionCount?: number | null;
    toolbarSelectionLabel?: string;
    toolbarSelectionUnit?: string;
    headerless?: boolean;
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
    toolbarTitle: "",
    toolbarDescription: "",
    toolbarSelectionCount: null,
    toolbarSelectionLabel: "",
    toolbarSelectionUnit: "",
    headerless: false,
    rowClassName: undefined,
    onRowClick: undefined,
    paginated: false,
    tableClass: "",
  },
);

const emit = defineEmits<{
  (event: "update:page", value: number): void;
  (event: "update:pageSize", value: number): void;
}>();

const { t } = useI18n();

const showToolbar = computed(
  () =>
    Boolean(
      props.toolbarTitle ||
        props.toolbarDescription ||
        props.toolbarSelectionCount !== null ||
        slots.toolbarLeading ||
        slots.toolbarActions,
    ),
);

const tableSlotNames = computed(() => Object.keys(slots).filter((name) => name.startsWith("cell-")));
const resolvedLoadingText = computed(() => props.loadingText || t("common.loading"));
const resolvedEmptyText = computed(() => props.emptyText || t("common.noData"));
const resolvedToolbarSelectionLabel = computed(
  () => props.toolbarSelectionLabel || t("common.selected"),
);
const resolvedToolbarSelectionUnit = computed(
  () => props.toolbarSelectionUnit || t("common.itemsUnit"),
);
</script>
