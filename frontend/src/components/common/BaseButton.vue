<template>
  <button
    class="base-button"
    :class="[`base-button-${variant}`, `base-button-${size}`, { 'base-button-block': block }]"
    :type="nativeType"
    :disabled="disabled || loading"
    @click="$emit('click', $event)"
  >
    <slot>{{ label }}</slot>
  </button>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string;
    variant?: "primary" | "secondary" | "ghost" | "danger";
    size?: "sm" | "md";
    nativeType?: "button" | "submit" | "reset";
    disabled?: boolean;
    loading?: boolean;
    block?: boolean;
  }>(),
  {
    label: "",
    variant: "ghost",
    size: "md",
    nativeType: "button",
    disabled: false,
    loading: false,
    block: false,
  },
);

defineEmits<{
  (event: "click", e: MouseEvent): void;
}>();
</script>
