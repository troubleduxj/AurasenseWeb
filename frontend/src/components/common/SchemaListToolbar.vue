<template>
  <BaseToolbar :title="title" :description="description">
    <template #leading>
      <slot name="leading" />
    </template>

    <template #meta>
      <span v-if="selectionCount !== null" class="schema-list-toolbar-selection" :data-active="selectionCount > 0">
        {{ resolvedSelectionLabel }} {{ selectionCount }} {{ resolvedSelectionUnit }}
      </span>
    </template>

    <template #actions>
      <slot name="actions" />
    </template>
  </BaseToolbar>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import BaseToolbar from "@/components/common/BaseToolbar.vue";

const props = withDefaults(
  defineProps<{
    title?: string;
    description?: string;
    selectionCount?: number | null;
    selectionLabel?: string;
    selectionUnit?: string;
  }>(),
  {
    title: "",
    description: "",
    selectionCount: null,
    selectionLabel: "",
    selectionUnit: "",
  },
);

const { t } = useI18n();

const resolvedSelectionLabel = computed(() => props.selectionLabel || t("common.selected"));
const resolvedSelectionUnit = computed(() => props.selectionUnit || t("common.itemsUnit"));
</script>
