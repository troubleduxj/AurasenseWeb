<template>
  <span
    class="base-status-pill"
    :class="[`base-status-pill-${kind}`, { 'base-status-pill-dotless': !showDot }]"
    :data-status="kind === 'status' ? tone : undefined"
  >
    <slot>{{ label }}</slot>
  </span>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string;
    tone?: string;
    kind?: "status" | "tag";
    showDot?: boolean;
  }>(),
  {
    label: "",
    tone: "offline",
    kind: "status",
    showDot: true,
  },
);
</script>
