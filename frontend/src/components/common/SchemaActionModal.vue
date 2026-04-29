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
    <div class="schema-action-modal">
      <BaseEmptyState v-if="errorMessage" tone="danger" :message="errorMessage" />

      <slot />
    </div>
  </MonitorModalShell>
</template>

<script setup lang="ts">
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import MonitorModalShell from "@/features/monitor/components/MonitorModalShell.vue";

withDefaults(
  defineProps<{
    open: boolean;
    eyebrow?: string;
    title: string;
    description?: string;
    errorMessage?: string;
    width?: "default" | "wide";
  }>(),
  {
    eyebrow: "",
    description: "",
    errorMessage: "",
    width: "default",
  },
);

defineEmits<{
  (event: "close"): void;
}>();
</script>
