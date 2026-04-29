<template>
  <select
    class="base-select"
    :class="{ 'base-select-invalid': invalid }"
    :disabled="disabled"
    :multiple="multiple"
    :required="required"
    :size="multiple ? size : undefined"
    v-bind="$attrs"
    @change="handleChange($event.target as HTMLSelectElement)"
  >
    <option
      v-for="option in options"
      :key="option.value"
      :value="option.value"
      :selected="isSelected(option.value)"
    >
      {{ option.label }}
    </option>
  </select>
</template>

<script setup lang="ts">
defineOptions({
  inheritAttrs: false,
});

interface BaseSelectOption {
  label: string;
  value: string;
}

const props = withDefaults(
  defineProps<{
    modelValue?: string | string[] | null;
    options?: BaseSelectOption[];
    disabled?: boolean;
    required?: boolean;
    multiple?: boolean;
    size?: number;
    invalid?: boolean;
  }>(),
  {
    modelValue: "",
    options: () => [],
    disabled: false,
    required: false,
    multiple: false,
    size: 4,
    invalid: false,
  },
);

const emit = defineEmits<{
  (event: "update:modelValue", value: string | string[]): void;
}>();

function isSelected(value: string): boolean {
  if (props.multiple) {
    return Array.isArray(props.modelValue) ? props.modelValue.includes(value) : false;
  }

  return String(props.modelValue ?? "") === value;
}

function handleChange(element: HTMLSelectElement) {
  if (props.multiple) {
    emit(
      "update:modelValue",
      Array.from(element.selectedOptions).map((option) => option.value),
    );
    return;
  }

  emit("update:modelValue", element.value);
}
</script>
