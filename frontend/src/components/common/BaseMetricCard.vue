<template>
  <BaseCard as="article" variant="metric" :tone="tone" class="base-metric-card">
    <span class="base-metric-card-label">{{ label }}</span>
    <strong class="base-metric-card-value">{{ value }}</strong>
    <p v-if="description" class="base-metric-card-description">{{ description }}</p>
    <slot />
  </BaseCard>
</template>

<script setup lang="ts">
import BaseCard from "@/components/common/BaseCard.vue";

withDefaults(
  defineProps<{
    label: string;
    value: string | number;
    description?: string;
    tone?: "default" | "accent" | "warning" | "danger" | "success";
  }>(),
  {
    description: "",
    tone: "default",
  },
);
</script>
