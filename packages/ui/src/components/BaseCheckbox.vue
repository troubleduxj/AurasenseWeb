<template>
  <label class="base-checkbox" :class="{ 'base-checkbox-disabled': disabled, 'base-checkbox-invalid': invalid }">
    <input
      :checked="modelValue"
      :disabled="disabled"
      type="checkbox"
      v-bind="$attrs"
      @change="emit('update:modelValue', ($event.target as HTMLInputElement).checked)"
    />
    <span class="base-checkbox-copy">
      <strong v-if="label">{{ label }}</strong>
      <span v-if="description" class="base-checkbox-description">{{ description }}</span>
    </span>
  </label>
</template>

<script setup lang="ts">
defineOptions({
  inheritAttrs: false,
});

withDefaults(
  defineProps<{
    modelValue?: boolean;
    label?: string;
    description?: string;
    disabled?: boolean;
    invalid?: boolean;
  }>(),
  {
    modelValue: false,
    label: "",
    description: "",
    disabled: false,
    invalid: false,
  },
);

const emit = defineEmits<{
  (event: "update:modelValue", value: boolean): void;
}>();
</script>
