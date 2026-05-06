<template>
  <div class="schema-detail-panel">
    <slot name="toolbar" />

    <div v-if="summaryItems.length > 0" class="detail-grid schema-detail-summary">
      <BaseMetricCard
        v-for="item in summaryItems"
        :key="item.key"
        :label="item.label"
        :value="formatValue(item.value)"
      />
    </div>

    <BaseCard v-if="timelines.length > 0" as="section" class="detail-section-embedded schema-detail-section">
      <BaseSectionHeader :title="timelineTitle" level="3" />
      <div class="timeline-list">
        <BaseTimelineCard
          v-for="item in timelines"
          :key="item.key"
          :description="item.description ? formatValue(item.description) : ''"
          :label="item.label"
          :meta="item.meta ? formatValue(item.meta) : ''"
          :tone="resolveTimelineTone(item.tone)"
          :value="formatValue(item.value)"
        >
          <template v-if="item.actions?.length" #actions>
            <BaseButton
              v-for="action in item.actions"
              :key="action.key"
              :variant="action.buttonType ?? 'ghost'"
              :disabled="action.disabled || action.loading"
              :loading="action.loading"
              @click="action.onClick()"
            >
              {{ action.loading ? action.loadingLabel ?? action.label : action.label }}
            </BaseButton>
          </template>
        </BaseTimelineCard>
      </div>
    </BaseCard>

    <div class="detail-stack">
      <BaseCard v-for="section in sections" :key="section.key" as="section" class="schema-detail-section">
        <BaseSectionHeader :title="section.title" level="3" />
        <BaseDetailList :items="section.fields" />
      </BaseCard>
    </div>
  </div>
</template>

<script setup lang="ts">
import BaseButton from "@/components/common/BaseButton.vue";
import BaseCard from "@/components/common/BaseCard.vue";
import BaseDetailList from "@/components/common/BaseDetailList.vue";
import BaseMetricCard from "@/components/common/BaseMetricCard.vue";
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";
import BaseTimelineCard from "@/components/common/BaseTimelineCard.vue";
import type {
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineItem,
} from "@/components/common/detailSchema";

withDefaults(
  defineProps<{
    summaryItems: SchemaDetailSummaryItem[];
    sections: SchemaDetailSection[];
    timelines?: SchemaDetailTimelineItem[];
    timelineTitle?: string;
  }>(),
  {
    timelines: () => [],
    timelineTitle: "Timeline",
  },
);

function formatValue(value: unknown): string {
  if (value === null || value === undefined || value === "") {
    return "-";
  }

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  return String(value);
}

function resolveTimelineTone(tone: string | null | undefined): "default" | "accent" | "warning" | "danger" | "success" {
  if (tone === "alarm") {
    return "danger";
  }

  if (tone === "warning") {
    return "warning";
  }

  if (tone === "success") {
    return "success";
  }

  if (tone === "info") {
    return "accent";
  }

  return "default";
}
</script>
