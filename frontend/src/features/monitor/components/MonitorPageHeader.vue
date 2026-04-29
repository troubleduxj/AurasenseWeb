<template>
  <header
    v-if="pageSettings.header_mode !== 'hidden'"
    class="page-header-simple"
    :class="{ 'page-header-simple-compact': pageSettings.header_mode === 'compact' }"
  >
    <div class="page-header-simple-copy">
      <h1 class="page-title">{{ title }}</h1>
      <p v-if="pageSettings.show_page_description" class="page-description">{{ description }}</p>
    </div>

    <div class="module-actions">
      <slot name="actions" />
    </div>
  </header>
</template>

<script setup lang="ts">
import { usePageSettings } from "@/composables/usePageSettings";

withDefaults(
  defineProps<{
    title: string;
    description: string;
    chipLabel?: string;
    chipTitle?: string;
    chipNote?: string;
    chipTone?: "info" | "hero";
  }>(),
  {
    chipLabel: "",
    chipTitle: "",
    chipNote: "",
    chipTone: "info",
  },
);

const pageSettings = usePageSettings();
</script>
