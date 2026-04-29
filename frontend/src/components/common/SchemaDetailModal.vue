<template>
  <MonitorModalShell
    v-if="open"
    :open="open"
    :eyebrow="eyebrow"
    :title="title"
    :description="description"
    :width="width"
    @close="$emit('close')"
  >
    <slot v-if="$slots.default" />

    <template v-else>
      <SchemaDetailPanel
        :summary-items="summaryItems"
        :sections="sections"
        :timelines="timelines"
        :timeline-title="timelineTitle"
      >
        <template v-if="$slots.toolbar" #toolbar>
          <slot name="toolbar" />
        </template>
      </SchemaDetailPanel>

      <BaseEmptyState v-if="errorMessage" class="detail-state-banner" tone="danger" :message="errorMessage" />
      <BaseEmptyState v-else-if="loadingMessage" class="detail-state-banner" tone="info" :message="loadingMessage" />
      <BaseEmptyState v-else-if="emptyMessage" class="detail-state-banner" tone="muted" :message="emptyMessage" />

      <slot name="after" />
    </template>
  </MonitorModalShell>
</template>

<script setup lang="ts">
import type {
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineItem,
} from "@/components/common/detailSchema";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import MonitorModalShell from "@/features/monitor/components/MonitorModalShell.vue";
import SchemaDetailPanel from "./SchemaDetailPanel.vue";

withDefaults(
  defineProps<{
    open: boolean;
    eyebrow?: string;
    title: string;
    description?: string;
    width?: "default" | "wide";
    summaryItems?: SchemaDetailSummaryItem[];
    sections?: SchemaDetailSection[];
    timelines?: SchemaDetailTimelineItem[];
    timelineTitle?: string;
    errorMessage?: string;
    loadingMessage?: string;
    emptyMessage?: string;
  }>(),
  {
    eyebrow: "",
    description: "",
    width: "wide",
    timelines: () => [],
    timelineTitle: "Timeline",
    summaryItems: () => [],
    sections: () => [],
    errorMessage: "",
    loadingMessage: "",
    emptyMessage: "",
  },
);

defineEmits<{
  (event: "close"): void;
}>();
</script>
