<template>
  <article :class="cardClass">
    <component :is="labelTag" :class="labelClass">{{ label }}</component>
    <strong :class="valueClass">{{ value }}</strong>
    <p v-if="note" :class="noteClass">{{ note }}</p>
  </article>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = withDefaults(
  defineProps<{
    label: string;
    value: string | number;
    note: string;
    tone?: "default" | "accent" | "warning" | "alert";
    mode?: "summary" | "metric";
  }>(),
  {
    tone: "default",
    mode: "summary",
  },
);

const cardClass = computed(() => {
  const classes = [props.mode === "metric" ? "metric-card" : "summary-card"];

  if (props.tone === "accent") {
    classes.push("summary-card-accent");
  } else if (props.tone === "warning") {
    classes.push("summary-card-warning");
  } else if (props.tone === "alert") {
    classes.push("metric-card-alert");
  }

  return classes;
});

const labelTag = computed(() => (props.mode === "metric" ? "span" : "label"));
const labelClass = computed(() => (props.mode === "metric" ? "metric-label" : ""));
const valueClass = computed(() => (props.mode === "metric" ? "metric-value" : ""));
const noteClass = computed(() => (props.mode === "metric" ? "metric-note" : ""));
</script>
