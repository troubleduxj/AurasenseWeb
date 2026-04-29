<template>
  <label
    class="base-field-shell"
    :class="{
      'base-field-shell-full': fullWidth,
      'base-field-shell-invalid': invalid,
      'base-field-shell-checkbox': checkbox,
    }"
  >
    <span v-if="label" class="base-field-shell-label">{{ label }}</span>
    <div class="base-field-shell-control">
      <slot />
    </div>
    <span v-if="hint" class="base-field-shell-hint">{{ hint }}</span>
    <span v-if="error" class="base-field-shell-error">{{ error }}</span>
  </label>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    label?: string;
    hint?: string;
    error?: string;
    fullWidth?: boolean;
    invalid?: boolean;
    checkbox?: boolean;
  }>(),
  {
    label: "",
    hint: "",
    error: "",
    fullWidth: false,
    invalid: false,
    checkbox: false,
  },
);
</script>
