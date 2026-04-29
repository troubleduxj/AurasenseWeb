<template>
  <div class="base-toolbar">
    <div class="base-toolbar-main">
      <div v-if="title || description" class="base-toolbar-copy">
        <strong v-if="title">{{ title }}</strong>
        <p v-if="description">{{ description }}</p>
      </div>

      <div v-if="$slots.leading" class="base-toolbar-leading">
        <slot name="leading" />
      </div>
    </div>

    <div v-if="$slots.meta || $slots.actions" class="base-toolbar-actions">
      <slot name="meta" />
      <slot name="actions" />
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    title?: string;
    description?: string;
  }>(),
  {
    title: "",
    description: "",
  },
);
</script>
