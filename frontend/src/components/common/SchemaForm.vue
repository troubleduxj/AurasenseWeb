<template>
  <form class="schema-form-shell" @submit.prevent="$emit('submit')">
    <section
      v-for="section in normalizedSections"
      :key="section.key"
      class="schema-form-section"
      :data-section="section.key"
    >
      <header v-if="section.title || section.description" class="schema-form-section-header">
        <div>
          <h3 v-if="section.title">{{ section.title }}</h3>
          <p v-if="section.description">{{ section.description }}</p>
        </div>
      </header>

      <div class="form-grid">
        <template v-for="field in section.fields" :key="field.key">
          <BaseFieldShell
            v-if="field.type === 'checkbox'"
            checkbox
            :error="resolveError(field.key)"
            :full-width="Boolean(field.fullWidth)"
            :invalid="Boolean(resolveError(field.key))"
          >
            <BaseCheckbox
              :description="field.hint"
              :disabled="isFieldDisabled(field)"
              :invalid="Boolean(resolveError(field.key))"
              :label="field.label"
              :model-value="readBoolean(field.key)"
              @update:model-value="updateCheckbox(field.key, $event)"
            />
          </BaseFieldShell>

          <BaseFieldShell
            v-else
            :error="resolveError(field.key)"
            :full-width="Boolean(field.fullWidth)"
            :hint="field.hint"
            :invalid="Boolean(resolveError(field.key))"
            :label="field.label"
          >
            <div
              v-if="field.type === 'select'"
              class="schema-form-select-control"
            >
              <BaseInput
                v-if="field.remoteOptions?.enabled"
                :disabled="isFieldDisabled(field)"
                :model-value="field.remoteOptions.searchValue ?? ''"
                :placeholder="field.remoteOptions.searchPlaceholder ?? '搜索选项...'"
                type="search"
                @update:model-value="field.remoteOptions.onSearch?.($event)"
              />
              <BaseSelect
                :disabled="isFieldDisabled(field)"
                :invalid="Boolean(resolveError(field.key))"
                :model-value="field.multiple ? readStringArray(field.key) : readString(field.key)"
                :multiple="Boolean(field.multiple)"
                :options="field.options ?? []"
                :required="isFieldRequired(field)"
                :size="field.multiple ? field.size ?? 4 : undefined"
                @update:model-value="updateSelectField(field, $event)"
              />
              <p v-if="field.remoteOptions?.hint" class="schema-form-select-hint">
                {{ field.remoteOptions.hint }}
              </p>
            </div>

            <slot
              v-else-if="field.type === 'custom'"
              :name="`field-${field.key}`"
              :field="field"
              :value="props.modelValue[field.key]"
              :model-value="props.modelValue"
              :set-value="(value: unknown) => updateAnyField(field.key, value)"
            >
              <div class="form-custom-empty">{{ customFieldEmptyText }}</div>
            </slot>

            <BaseInput
              v-else-if="field.type === 'textarea'"
              :code-style="field.variant === 'code'"
              :disabled="isFieldDisabled(field)"
              :invalid="Boolean(resolveError(field.key))"
              variant="textarea"
              :model-value="readString(field.key)"
              :placeholder="field.placeholder ?? ''"
              :required="isFieldRequired(field)"
              :rows="field.rows ?? 3"
              @update:model-value="updateField(field.key, $event)"
            />

            <BaseInput
              v-else
              :disabled="isFieldDisabled(field)"
              :invalid="Boolean(resolveError(field.key))"
              :min="field.min"
              :model-value="readString(field.key)"
              :placeholder="field.placeholder ?? ''"
              :required="isFieldRequired(field)"
              :step="field.step"
              :type="resolveInputType(field.type)"
              @update:model-value="updateField(field.key, $event)"
            />
          </BaseFieldShell>
        </template>
      </div>
    </section>

    <div class="form-actions">
      <slot name="actionsBefore" />
      <BaseButton variant="primary" native-type="submit" :disabled="loading" :loading="loading">
        {{ loading ? resolvedLoadingLabel : resolvedSubmitLabel }}
      </BaseButton>
      <BaseButton v-if="showReset" :disabled="loading" :loading="loading" @click="$emit('reset')">
        {{ resolvedResetLabel }}
      </BaseButton>
      <slot name="actionsAfter" />
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import BaseCheckbox from "@/components/common/BaseCheckbox.vue";
import BaseFieldShell from "@/components/common/BaseFieldShell.vue";
import BaseInput from "@/components/common/BaseInput.vue";
import BaseSelect from "@/components/common/BaseSelect.vue";
import type {
  SchemaFormCondition,
  SchemaFormConditionRule,
  SchemaFormField,
  SchemaFormSection,
} from "@/components/common/formSchema";

const props = withDefaults(
  defineProps<{
    fields?: SchemaFormField[];
    sections?: SchemaFormSection[];
    modelValue: Record<string, unknown>;
    errors?: Record<string, string>;
    loading?: boolean;
    submitLabel?: string;
    loadingLabel?: string;
    resetLabel?: string;
    showReset?: boolean;
  }>(),
  {
    fields: undefined,
    sections: undefined,
    errors: undefined,
    loading: false,
    submitLabel: "",
    loadingLabel: "",
    resetLabel: "",
    showReset: true,
  },
);

const { t } = useI18n();

const emit = defineEmits<{
  (event: "update:modelValue", value: Record<string, unknown>): void;
  (event: "submit"): void;
  (event: "reset"): void;
}>();

const resolvedSubmitLabel = computed(() => props.submitLabel || t("common.save"));
const resolvedLoadingLabel = computed(() => props.loadingLabel || t("common.saving"));
const resolvedResetLabel = computed(() => props.resetLabel || t("common.reset"));
const customFieldEmptyText = computed(() => t("common.customFieldEmpty"));

const normalizedSections = computed<SchemaFormSection[]>(() => {
  const sections =
    props.sections && props.sections.length > 0
      ? props.sections
      : [
          {
            key: "default",
            fields: props.fields ?? [],
          },
        ];

  return sections
    .filter((section) => evaluateCondition(section.visibleWhen, true))
    .map((section) => ({
      ...section,
      fields: section.fields.filter((field) => evaluateCondition(field.visibleWhen, true)),
    }))
    .filter((section) => section.fields.length > 0);
});

function readString(key: string): string {
  const value = props.modelValue[key];
  if (value === null || value === undefined) {
    return "";
  }

  return String(value);
}

function readBoolean(key: string): boolean {
  return Boolean(props.modelValue[key]);
}

function readStringArray(key: string): string[] {
  const value = props.modelValue[key];
  if (!Array.isArray(value)) {
    return [];
  }

  return value.map((item) => String(item));
}

function resolveError(key: string): string {
  return props.errors?.[key] ?? "";
}

function isFieldDisabled(field: SchemaFormField): boolean {
  return props.loading || Boolean(field.disabled) || evaluateCondition(field.disabledWhen, false);
}

function isFieldRequired(field: SchemaFormField): boolean {
  return Boolean(field.required) || evaluateCondition(field.requiredWhen, false);
}

function updateField(key: string, value: string) {
  updateAnyField(key, value);
}

function updateAnyField(key: string, value: unknown) {
  emit("update:modelValue", {
    ...props.modelValue,
    [key]: value,
  });
}

function updateSelectField(field: SchemaFormField, value: string | string[]) {
  if (field.multiple) {
    updateAnyField(field.key, Array.isArray(value) ? value : [value]);
    return;
  }

  updateField(field.key, String(value));
}

function updateCheckbox(key: string, checked: boolean) {
  updateAnyField(key, checked);
}

function resolveInputType(type: SchemaFormField["type"] | undefined): string {
  if (
    type === "email" ||
    type === "password" ||
    type === "number" ||
    type === "date" ||
    type === "datetime-local"
  ) {
    return type;
  }

  return "text";
}

function evaluateCondition(condition: SchemaFormCondition | undefined, defaultValue: boolean): boolean {
  if (!condition) {
    return defaultValue;
  }

  if (typeof condition === "function") {
    return Boolean(condition(props.modelValue));
  }

  const rules = Array.isArray(condition) ? condition : [condition];
  return rules.every((rule) => matchesRule(rule));
}

function matchesRule(rule: SchemaFormConditionRule): boolean {
  const value = props.modelValue[rule.key];

  if (rule.equals !== undefined && value !== rule.equals) {
    return false;
  }

  if (rule.notEquals !== undefined && value === rule.notEquals) {
    return false;
  }

  if (rule.in && !rule.in.includes(value as never)) {
    return false;
  }

  if (rule.notIn && rule.notIn.includes(value as never)) {
    return false;
  }

  if (rule.truthy !== undefined && Boolean(value) !== rule.truthy) {
    return false;
  }

  if (rule.falsy !== undefined && (Boolean(value) === false) !== rule.falsy) {
    return false;
  }

  return true;
}
</script>
