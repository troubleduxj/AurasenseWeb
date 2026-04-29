<template>
  <component :is="as" class="base-panel" :class="[`base-panel-${variant}`]">
    <slot />
  </component>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    as?: "div" | "section" | "article";
    variant?: "page" | "panel" | "subtle";
  }>(),
  {
    as: "section",
    variant: "page",
  },
);
</script>
