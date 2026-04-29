<template>
  <MonitorModalShell
    v-if="open"
    :open="open"
    :eyebrow="eyebrow"
    :title="resolvedTitle"
    :description="resolvedDescription"
    :width="width"
    @close="$emit('close')"
  >
    <template v-if="$slots.headerActions" #header-actions>
      <slot name="headerActions" />
    </template>

    <div class="schema-crud-modal">
      <BaseBanner v-if="errorMessage" tone="danger" :message="errorMessage" />
      <BaseBanner v-else-if="successMessage" tone="success" :message="successMessage" />

      <SchemaForm
        :fields="fields"
        :sections="sections"
        :model-value="modelValue"
        :errors="errors"
        :loading="loading"
        :submit-label="resolvedSubmitLabel"
        :loading-label="resolvedLoadingLabel"
        :reset-label="resolvedResetLabel"
        :show-reset="showReset"
        @update:model-value="$emit('update:modelValue', $event)"
        @submit="$emit('submit')"
        @reset="$emit('reset')"
      >
        <template v-for="slotName in fieldSlotNames" :key="slotName" #[slotName]="slotProps">
          <slot :name="slotName" v-bind="slotProps" />
        </template>

        <template v-if="$slots.actionsBefore" #actionsBefore>
          <slot name="actionsBefore" />
        </template>

        <template v-if="$slots.actionsAfter" #actionsAfter>
          <slot name="actionsAfter" />
        </template>
      </SchemaForm>
    </div>
  </MonitorModalShell>
</template>

<script setup lang="ts">
import { computed, useSlots } from "vue";
import { useI18n } from "vue-i18n";

import BaseBanner from "@/components/common/BaseBanner.vue";
import type { SchemaFormField, SchemaFormSection } from "@/components/common/formSchema";
import MonitorModalShell from "@/features/monitor/components/MonitorModalShell.vue";
import SchemaForm from "./SchemaForm.vue";

const slots = useSlots();

const props = withDefaults(
  defineProps<{
    open: boolean;
    loading?: boolean;
    isEditing?: boolean;
    eyebrow?: string;
    createTitle: string;
    editTitle: string;
    createDescription?: string;
    editDescription?: string;
    createSubmitLabel?: string;
    editSubmitLabel?: string;
    createLoadingLabel?: string;
    editLoadingLabel?: string;
    modelValue: Record<string, unknown>;
    fields?: SchemaFormField[];
    sections?: SchemaFormSection[];
    errors?: Record<string, string>;
    showReset?: boolean;
    resetLabel?: string;
    width?: "default" | "wide";
    errorMessage?: string;
    successMessage?: string;
  }>(),
  {
    loading: false,
    isEditing: false,
    eyebrow: "",
    createDescription: "",
    editDescription: "",
    createSubmitLabel: "",
    editSubmitLabel: "",
    createLoadingLabel: "",
    editLoadingLabel: "",
    fields: undefined,
    sections: undefined,
    errors: undefined,
    showReset: true,
    resetLabel: "",
    width: "wide",
    errorMessage: "",
    successMessage: "",
  },
);

const { t } = useI18n();

defineEmits<{
  (event: "close"): void;
  (event: "submit"): void;
  (event: "reset"): void;
  (event: "update:modelValue", value: Record<string, unknown>): void;
}>();

const resolvedTitle = computed(() => (props.isEditing ? props.editTitle : props.createTitle));
const resolvedDescription = computed(() =>
  props.isEditing ? props.editDescription : props.createDescription,
);
const resolvedSubmitLabel = computed(() => {
  if (props.isEditing) {
    return props.editSubmitLabel || t("common.saveChanges");
  }

  return props.createSubmitLabel || t("common.create");
});
const resolvedLoadingLabel = computed(() => {
  if (props.isEditing) {
    return props.editLoadingLabel || t("common.savingChanges");
  }

  return props.createLoadingLabel || t("common.creating");
});
const resolvedResetLabel = computed(() => props.resetLabel || t("common.reset"));
const fieldSlotNames = computed(() => Object.keys(slots).filter((name) => name.startsWith("field-")));
</script>
