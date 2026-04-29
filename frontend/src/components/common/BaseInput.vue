<template>
  <textarea
    v-if="resolvedMultiline"
    class="base-input base-input-textarea"
    :class="{ 'base-input-invalid': invalid, 'form-textarea-code': codeStyle }"
    :disabled="disabled"
    :placeholder="placeholder"
    :required="required"
    :rows="rows"
    :value="resolvedValue"
    v-bind="$attrs"
    @input="emitValue(($event.target as HTMLTextAreaElement).value)"
  />

  <input
    v-else
    class="base-input"
    :class="{ 'base-input-invalid': invalid }"
    :disabled="disabled"
    :min="min"
    :placeholder="placeholder"
    :required="required"
    :step="step"
    :type="type"
    :value="resolvedValue"
    v-bind="$attrs"
    @input="emitValue(($event.target as HTMLInputElement).value)"
  />
</template>

<script setup lang="ts">
import { computed } from "vue";

defineOptions({
  inheritAttrs: false,
});

const props = withDefaults(
  defineProps<{
    modelValue?: string | number | null;
    type?: string;
    placeholder?: string;
    disabled?: boolean;
    required?: boolean;
    min?: string | number;
    step?: string | number;
    invalid?: boolean;
    multiline?: boolean;
    variant?: "input" | "textarea";
    rows?: number;
    codeStyle?: boolean;
  }>(),
  {
    modelValue: "",
    type: "text",
    placeholder: "",
    disabled: false,
    required: false,
    min: undefined,
    step: undefined,
    invalid: false,
    multiline: false,
    variant: "input",
    rows: 3,
    codeStyle: false,
  },
);

const emit = defineEmits<{
  (event: "update:modelValue", value: string): void;
}>();

const resolvedValue = computed(() =>
  props.modelValue === null || props.modelValue === undefined ? "" : String(props.modelValue),
);
const resolvedMultiline = computed(() => props.multiline || props.variant === "textarea");

function emitValue(value: string) {
  emit("update:modelValue", value);
}
</script>
