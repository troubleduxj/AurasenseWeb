<template>
  <BaseCard as="article" :tone="tone" class="base-timeline-card">
    <div class="base-timeline-card-head">
      <div class="base-timeline-card-copy">
        <span class="base-timeline-card-label">{{ label }}</span>
        <strong class="base-timeline-card-value">{{ value }}</strong>
      </div>
      <BaseStatusPill v-if="meta" kind="tag" :label="meta" :show-dot="false" />
    </div>

    <p v-if="description" class="base-timeline-card-description">{{ description }}</p>

    <div v-if="$slots.actions" class="base-timeline-card-actions">
      <slot name="actions" />
    </div>
  </BaseCard>
</template>

<script setup lang="ts">
import BaseCard from "@/components/common/BaseCard.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";

withDefaults(
  defineProps<{
    label: string;
    value: string;
    description?: string;
    meta?: string;
    tone?: "default" | "accent" | "warning" | "danger" | "success";
  }>(),
  {
    description: "",
    meta: "",
    tone: "default",
  },
);
</script>
