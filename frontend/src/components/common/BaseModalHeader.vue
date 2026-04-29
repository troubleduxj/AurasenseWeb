<template>
  <div class="base-modal-header">
    <div class="base-modal-header-copy">
      <div v-if="eyebrow" class="page-eyebrow">{{ eyebrow }}</div>
      <h2>{{ title }}</h2>
      <p v-if="description" class="editor-note">{{ description }}</p>
    </div>

    <div class="base-modal-header-actions">
      <slot>
        <BaseButton @click="$emit('close')">{{ closeLabel }}</BaseButton>
      </slot>
    </div>
  </div>
</template>

<script setup lang="ts">
import BaseButton from "@/components/common/BaseButton.vue";

withDefaults(
  defineProps<{
    eyebrow?: string;
    title: string;
    description?: string;
    closeLabel?: string;
  }>(),
  {
    eyebrow: "",
    description: "",
    closeLabel: "",
  },
);

defineEmits<{
  (event: "close"): void;
}>();
</script>
