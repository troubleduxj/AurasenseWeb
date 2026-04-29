<template>
  <div class="base-empty-state" :class="[`base-empty-state-${tone}`, { 'base-empty-state-compact': compact }]">
    <div class="base-empty-state-body">
      <strong v-if="title">{{ title }}</strong>
      <span v-if="message"><slot>{{ message }}</slot></span>
      <p v-if="description">{{ description }}</p>
    </div>

    <div v-if="$slots.actions" class="base-empty-state-actions">
      <slot name="actions" />
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string;
    message?: string;
    description?: string;
    tone?: "info" | "success" | "warning" | "danger" | "muted";
    compact?: boolean;
  }>(),
  {
    title: "",
    message: "",
    description: "",
    tone: "info",
    compact: false,
  },
);
</script>
