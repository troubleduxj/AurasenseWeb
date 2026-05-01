<template>
  <section
    ref="hostRef"
    class="workbench-widget"
    :class="[widthClass, stateClass]"
  >
    <component v-if="shouldRender" :is="component" />
    <div v-else class="workbench-widget__placeholder">
      <div class="workbench-widget__placeholder-bar workbench-widget__placeholder-bar--title" />
      <div class="workbench-widget__placeholder-bar" />
      <div class="workbench-widget__placeholder-bar workbench-widget__placeholder-bar--short" />
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, defineAsyncComponent, onBeforeUnmount, onMounted, ref } from "vue";

import type { WorkbenchWidgetDefinition } from "../types";

const props = defineProps<{
  widget: WorkbenchWidgetDefinition;
  displayWidth?: WorkbenchWidgetDefinition["width"] | "half";
}>();

const hostRef = ref<HTMLElement | null>(null);
const hasEnteredViewport = ref(props.widget.loadStrategy !== "lazy");

const component = computed(() => defineAsyncComponent(props.widget.component));

const widthClass = computed(() => `workbench-widget--${props.displayWidth ?? props.widget.width ?? "md"}`);
const stateClass = computed(() =>
  hasEnteredViewport.value ? "workbench-widget--ready" : "workbench-widget--placeholder",
);
const shouldRender = computed(() =>
  props.widget.loadStrategy === "lazy" ? hasEnteredViewport.value : true,
);

let observer: IntersectionObserver | null = null;

onMounted(() => {
  if (props.widget.loadStrategy !== "lazy" || hasEnteredViewport.value || !hostRef.value) {
    return;
  }

  observer = new IntersectionObserver(
    (entries) => {
      if (entries.some(entry => entry.isIntersecting)) {
        hasEnteredViewport.value = true;
        observer?.disconnect();
        observer = null;
      }
    },
    {
      rootMargin: "220px 0px",
      threshold: 0.05,
    },
  );

  observer.observe(hostRef.value);
});

onBeforeUnmount(() => {
  observer?.disconnect();
});
</script>

<style scoped>
.workbench-widget {
  min-width: 0;
}

.workbench-widget--placeholder {
  min-height: 220px;
}

.workbench-widget__placeholder {
  display: grid;
  gap: 12px;
  min-height: 220px;
  padding: 24px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: var(--workbench-widget-radius, 20px);
  background:
    radial-gradient(circle at top right, var(--workbench-highlight-bg, rgba(61, 122, 190, 0.08)), transparent 32%),
    var(--workbench-widget-bg, var(--color-bg-surface));
  box-shadow: var(--workbench-widget-shadow, var(--card-shadow));
  align-content: start;
}

.workbench-widget__placeholder-bar {
  height: 12px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-border-default) 72%, transparent);
}

.workbench-widget__placeholder-bar--title {
  width: 42%;
  height: 18px;
}

.workbench-widget__placeholder-bar--short {
  width: 68%;
}

.workbench-widget--sm,
.workbench-widget--md {
  grid-column: span 2;
}

.workbench-widget--half {
  grid-column: span 3;
}

.workbench-widget--lg {
  grid-column: span 4;
}

.workbench-widget--full {
  grid-column: 1 / -1;
}

@media (max-width: 1280px) {
  .workbench-widget--sm,
  .workbench-widget--md {
    grid-column: span 1;
  }

  .workbench-widget--half,
  .workbench-widget--lg,
  .workbench-widget--full {
    grid-column: span 2;
  }
}

@media (max-width: 768px) {
  .workbench-widget--sm,
  .workbench-widget--md,
  .workbench-widget--half,
  .workbench-widget--lg,
  .workbench-widget--full {
    grid-column: 1 / -1;
  }
}
</style>
