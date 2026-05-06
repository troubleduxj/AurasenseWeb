<template>
  <section class="page-card">
    <MonitorSectionHeader
      :title="masterTitle"
      :description="masterDescription"
      :meta="masterMeta"
    />

    <SchemaDataTable
      :columns="masterColumns"
      :error-message="masterErrorMessage"
      :loading="masterLoading"
      :loading-text="masterLoadingText"
      :empty-text="masterEmptyText"
      :row-key="masterRowKey"
      :row-class-name="masterRowClassName"
      :rows="masterRows"
      :on-row-click="onMasterRowClick"
      :paginated="masterPaginated"
      :page="masterPage"
      :page-size="masterPageSize"
      :page-size-options="masterPageSizeOptions"
      :total="masterTotal"
      :remote-pagination="masterRemotePagination"
      @update:page="emit('update:masterPage', $event)"
      @update:page-size="emit('update:masterPageSize', $event)"
    >
      <template v-for="slotName in masterCellSlotNames" :key="slotName" #[resolveMasterCellSlotName(slotName)]="slotProps">
        <slot :name="slotName" v-bind="slotProps" />
      </template>
    </SchemaDataTable>
  </section>

  <BaseModalShell
    :open="detailOpen"
    :eyebrow="detailEyebrow"
    :title="detailTitle"
    :description="detailDescription"
    :width="detailWidth"
    @close="emit('close-detail')"
  >
    <slot name="detail" />

    <SchemaDataTable
      v-if="showDetailTable"
      :columns="detailColumns"
      :error-message="detailErrorMessage"
      :loading="detailLoading"
      :loading-text="detailLoadingText"
      :empty-text="detailEmptyText"
      :row-key="detailRowKey"
      :row-class-name="detailRowClassName"
      :rows="detailRows"
      :on-row-click="onDetailRowClick"
      :paginated="detailPaginated"
      :page="detailPage"
      :page-size="detailPageSize"
      :page-size-options="detailPageSizeOptions"
      :total="detailTotal"
      :remote-pagination="detailRemotePagination"
      @update:page="emit('update:detailPage', $event)"
      @update:page-size="emit('update:detailPageSize', $event)"
    >
      <template v-for="slotName in detailCellSlotNames" :key="slotName" #[resolveDetailCellSlotName(slotName)]="slotProps">
        <slot :name="slotName" v-bind="slotProps" />
      </template>
    </SchemaDataTable>

    <slot name="detailFooter" />
  </BaseModalShell>
</template>

<script setup lang="ts" generic="MasterRow extends Record<string, unknown>, DetailRow extends Record<string, unknown> = Record<string, unknown>">
import { computed, useSlots } from "vue";

import BaseModalShell from "@/components/common/BaseModalShell.vue";
import SchemaDataTable from "@/components/common/SchemaDataTable.vue";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";

const props = withDefaults(
  defineProps<{
    masterTitle: string;
    masterDescription?: string;
    masterMeta?: string | number;
    masterRows: MasterRow[];
    masterColumns: SchemaTableColumn<MasterRow>[];
    masterRowKey: keyof MasterRow | ((row: MasterRow) => string);
    masterRowClassName?: (row: MasterRow) => string | null | undefined;
    onMasterRowClick?: (row: MasterRow) => void;
    masterLoading?: boolean;
    masterErrorMessage?: string;
    masterLoadingText?: string;
    masterEmptyText?: string;
    masterPaginated?: boolean;
    masterPage?: number;
    masterPageSize?: number;
    masterPageSizeOptions?: number[];
    masterTotal?: number;
    masterRemotePagination?: boolean;
    detailOpen: boolean;
    detailEyebrow?: string;
    detailTitle: string;
    detailDescription?: string;
    detailWidth?: "default" | "wide";
    detailRows?: DetailRow[];
    detailColumns?: SchemaTableColumn<DetailRow>[];
    detailRowKey?: keyof DetailRow | ((row: DetailRow) => string);
    detailRowClassName?: (row: DetailRow) => string | null | undefined;
    onDetailRowClick?: (row: DetailRow) => void;
    detailLoading?: boolean;
    detailErrorMessage?: string;
    detailLoadingText?: string;
    detailEmptyText?: string;
    detailPaginated?: boolean;
    detailPage?: number;
    detailPageSize?: number;
    detailPageSizeOptions?: number[];
    detailTotal?: number;
    detailRemotePagination?: boolean;
  }>(),
  {
    masterDescription: "",
    masterMeta: "",
    masterRowClassName: undefined,
    onMasterRowClick: undefined,
    masterLoading: false,
    masterErrorMessage: "",
    masterLoadingText: "",
    masterEmptyText: "",
    masterPaginated: false,
    detailEyebrow: "",
    detailDescription: "",
    detailWidth: "wide",
    detailRows: undefined,
    detailColumns: undefined,
    detailRowKey: undefined,
    detailRowClassName: undefined,
    onDetailRowClick: undefined,
    detailLoading: false,
    detailErrorMessage: "",
    detailLoadingText: "",
    detailEmptyText: "",
    detailPaginated: false,
  },
);

const emit = defineEmits<{
  (event: "update:masterPage", value: number): void;
  (event: "update:masterPageSize", value: number): void;
  (event: "update:detailPage", value: number): void;
  (event: "update:detailPageSize", value: number): void;
  (event: "close-detail"): void;
}>();

const slots = useSlots();

const masterCellSlotNames = computed(() => Object.keys(slots).filter((name) => name.startsWith("master-cell-")));
const detailCellSlotNames = computed(() => Object.keys(slots).filter((name) => name.startsWith("detail-cell-")));
const showDetailTable = computed(
  () => Boolean(props.detailRows && props.detailColumns && props.detailRowKey),
);

function resolveMasterCellSlotName(slotName: string): string {
  return `cell-${slotName.slice("master-cell-".length)}`;
}

function resolveDetailCellSlotName(slotName: string): string {
  return `cell-${slotName.slice("detail-cell-".length)}`;
}
</script>
