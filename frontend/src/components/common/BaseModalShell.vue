<template>
  <Teleport to="body">
    <div v-if="open" class="modal-backdrop" @click.self="$emit('close')">
      <section :class="panelClass">
        <div class="modal-header">
          <BaseModalHeader
            :eyebrow="eyebrow"
            :title="title"
            :description="description"
            :close-label="t('common.close')"
            @close="$emit('close')"
          >
            <template v-if="$slots['header-actions']">
              <slot name="header-actions" />
            </template>
          </BaseModalHeader>
        </div>

        <div class="modal-body">
          <slot />
        </div>
      </section>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, watch } from "vue";
import { useI18n } from "vue-i18n";

import BaseModalHeader from "@/components/common/BaseModalHeader.vue";

let activeModalCount = 0;

const props = withDefaults(
  defineProps<{
    open: boolean;
    eyebrow?: string;
    title: string;
    description: string;
    width?: "default" | "wide";
  }>(),
  {
    open: false,
    eyebrow: "",
    width: "wide",
  },
);

defineEmits<{
  (event: "close"): void;
}>();

const { t } = useI18n();

const panelClass = computed(() =>
  props.width === "wide" ? "modal-panel modal-panel-wide" : "modal-panel",
);

let countedOpen = false;

function syncBodyScrollLock(nextOpen: boolean) {
  if (typeof document === "undefined") {
    return;
  }

  if (nextOpen && !countedOpen) {
    activeModalCount += 1;
    countedOpen = true;
  } else if (!nextOpen && countedOpen) {
    activeModalCount = Math.max(0, activeModalCount - 1);
    countedOpen = false;
  }

  document.body.style.overflow = activeModalCount > 0 ? "hidden" : "";
}

watch(
  () => props.open,
  (value) => {
    syncBodyScrollLock(value);
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  syncBodyScrollLock(false);
});
</script>
