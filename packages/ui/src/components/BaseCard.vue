<template>
  <component :is="as" class="base-card" :class="[`base-card-${variant}`, `base-card-${tone}`]">
    <slot />
  </component>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    as?: "article" | "section" | "div";
    variant?: "default" | "soft" | "metric";
    tone?: "default" | "accent" | "warning" | "danger" | "success";
  }>(),
  {
    as: "article",
    variant: "default",
    tone: "default",
  },
);
</script>
