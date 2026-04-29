<template>
  <div class="base-section-header">
    <div class="base-section-header-copy">
      <h2 v-if="level === 2">{{ title }}</h2>
      <h3 v-else>{{ title }}</h3>
      <p v-if="description">{{ description }}</p>
    </div>
    <span v-if="meta !== undefined && meta !== null && meta !== ''" class="base-section-header-meta">{{ meta }}</span>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string;
    description?: string;
    meta?: string | number;
    level?: 2 | 3;
  }>(),
  {
    description: "",
    meta: "",
    level: 2,
  },
);
</script>
