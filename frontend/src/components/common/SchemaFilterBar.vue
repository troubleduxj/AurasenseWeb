<template>
  <form class="schema-filter-shell" @submit.prevent="$emit('submit')">
    <div class="schema-filter-bar">
      <div class="schema-filter-fields">
        <label
          v-for="field in primaryFields"
          :key="field.key"
          class="schema-filter-field"
          :class="{ 'schema-filter-field-full': field.fullWidth }"
        >
          <span class="schema-filter-label">{{ field.label }}</span>

          <BaseSelect
            v-if="field.type === 'select'"
            :model-value="readValue(field.key)"
            :options="field.options ?? []"
            @update:model-value="updateField(field.key, String($event))"
          />

          <BaseInput
            v-else
            :placeholder="field.placeholder ?? ''"
            :model-value="readValue(field.key)"
            @update:model-value="updateField(field.key, $event)"
          />
        </label>
      </div>

      <div class="schema-filter-actions">
        <slot name="actionsBefore" />
        <BaseButton
          v-if="showAdvancedToggle"
          class="schema-filter-action-button"
          variant="secondary"
          size="sm"
          :disabled="loading"
          :title="advancedExpanded ? resolvedCollapseAdvancedLabel : resolvedExpandAdvancedLabel"
          :aria-label="advancedExpanded ? resolvedCollapseAdvancedLabel : resolvedExpandAdvancedLabel"
          @click="advancedExpanded = !advancedExpanded"
        >
          <span class="schema-filter-action-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M3 4.5H13" />
              <path d="M5.5 8H10.5" />
              <path d="M7 11.5H9" />
            </svg>
          </span>
          <span class="schema-filter-action-text">
            {{ advancedExpanded ? resolvedCollapseAdvancedLabel : resolvedExpandAdvancedLabel }}
          </span>
        </BaseButton>
        <BaseButton
          class="schema-filter-action-button"
          variant="primary"
          size="sm"
          native-type="submit"
          :disabled="loading"
          :loading="loading"
          :title="loading ? resolvedLoadingLabel : resolvedSubmitLabel"
          :aria-label="loading ? resolvedLoadingLabel : resolvedSubmitLabel"
        >
          <span class="schema-filter-action-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <circle cx="7" cy="7" r="3.75" />
              <path d="M9.75 9.75L13 13" />
            </svg>
          </span>
          <span class="schema-filter-action-text">
            {{ loading ? resolvedLoadingLabel : resolvedSubmitLabel }}
          </span>
        </BaseButton>
        <BaseButton
          class="schema-filter-action-button"
          variant="secondary"
          size="sm"
          :disabled="loading"
          :loading="loading"
          :title="resolvedResetLabel"
          :aria-label="resolvedResetLabel"
          @click="$emit('reset')"
        >
          <span class="schema-filter-action-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M12.5 5.25V2.75H10" />
              <path d="M12.15 7.25A4.75 4.75 0 1 1 9.1 3.05L12.5 5.25" />
            </svg>
          </span>
          <span class="schema-filter-action-text">{{ resolvedResetLabel }}</span>
        </BaseButton>
      </div>
    </div>

    <div v-if="advancedExpanded && advancedFields.length > 0" class="schema-filter-advanced">
      <label
        v-for="field in advancedFields"
        :key="field.key"
        class="schema-filter-field"
        :class="{ 'schema-filter-field-full': field.fullWidth }"
      >
        <span class="schema-filter-label">{{ field.label }}</span>

        <BaseSelect
          v-if="field.type === 'select'"
          :model-value="readValue(field.key)"
          :options="field.options ?? []"
          @update:model-value="updateField(field.key, String($event))"
        />

        <BaseInput
          v-else
          :placeholder="field.placeholder ?? ''"
          :model-value="readValue(field.key)"
          @update:model-value="updateField(field.key, $event)"
        />
      </label>
    </div>
  </form>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import BaseInput from "@/components/common/BaseInput.vue";
import BaseSelect from "@/components/common/BaseSelect.vue";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useFilterSettings } from "@/composables/useFilterSettings";

const props = withDefaults(
  defineProps<{
    fields: SchemaFilterField[];
    modelValue: Record<string, string>;
    loading?: boolean;
    submitLabel?: string;
    loadingLabel?: string;
    resetLabel?: string;
    initialVisibleCount?: number;
    collapsible?: boolean;
  }>(),
  {
    loading: false,
    submitLabel: "",
    loadingLabel: "",
    resetLabel: "",
  },
);

const { t } = useI18n();
const filterSettings = useFilterSettings();
const advancedExpanded = ref(false);

const emit = defineEmits<{
  (event: "update:modelValue", value: Record<string, string>): void;
  (event: "submit"): void;
  (event: "reset"): void;
}>();

const resolvedSubmitLabel = computed(() => props.submitLabel || t("common.applyFilter"));
const resolvedLoadingLabel = computed(() => props.loadingLabel || t("common.loading"));
const resolvedResetLabel = computed(() => props.resetLabel || t("common.reset"));
const resolvedExpandAdvancedLabel = computed(() => t("common.expandAdvancedFilters"));
const resolvedCollapseAdvancedLabel = computed(() => t("common.collapseAdvancedFilters"));
const resolvedInitialVisibleCount = computed(
  () => props.initialVisibleCount ?? filterSettings.value.initial_visible_count,
);
const resolvedCollapsible = computed(() => props.collapsible ?? filterSettings.value.collapsible);
const showAdvancedToggle = computed(
  () => resolvedCollapsible.value && props.fields.length > resolvedInitialVisibleCount.value,
);
const primaryFields = computed(() => {
  if (!showAdvancedToggle.value) {
    return props.fields;
  }

  return props.fields.slice(0, resolvedInitialVisibleCount.value);
});
const advancedFields = computed(() => {
  if (!showAdvancedToggle.value) {
    return [];
  }

  return props.fields.slice(resolvedInitialVisibleCount.value);
});

watch(
  [showAdvancedToggle, () => filterSettings.value.advanced_collapsed_default] as const,
  ([toggleVisible, collapsedByDefault]) => {
    advancedExpanded.value = toggleVisible ? !collapsedByDefault : false;
  },
  { immediate: true },
);

function readValue(key: string): string {
  return props.modelValue[key] ?? "";
}

function updateField(key: string, value: string) {
  emit("update:modelValue", {
    ...props.modelValue,
    [key]: value,
  });
}
</script>
