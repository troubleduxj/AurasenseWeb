<template>
  <BaseEmptyState v-if="errorMessage" tone="danger" :message="errorMessage" />
  <BaseEmptyState v-else-if="loading" tone="info" :message="resolvedLoadingText" />

  <BaseEmptyState
    v-if="!loading && items.length === 0"
    tone="muted"
    :message="resolvedEmptyText"
    :description="resolvedEmptyDescription"
  />

  <div class="catalog-grid">
    <BaseCard v-for="item in items" :key="resolveItemKey(item)">
      <div class="catalog-topline">
        <div class="catalog-topline-main">
          <strong>{{ schema.title(item) }}</strong>
          <p>{{ formatDescription(item) }}</p>
        </div>

        <div class="catalog-topline-side">
          <BaseStatusPill
            v-if="schema.tag && hasScalar(schema.tag(item))"
            kind="tag"
            :label="formatScalar(schema.tag(item))"
            :show-dot="false"
          />
          <BaseStatusPill
            v-if="schema.badge && hasScalar(schema.badge.label(item))"
            :kind="schema.badge.mode === 'tag' ? 'tag' : 'status'"
            :tone="schema.badge.tone?.(item) ?? 'offline'"
            :label="formatScalar(schema.badge.label(item))"
            :show-dot="schema.badge.mode !== 'tag'"
          />
        </div>
      </div>

      <dl class="catalog-meta">
        <div v-for="field in schema.metaFields" :key="field.key">
          <dt>{{ field.label }}</dt>
          <dd>{{ formatScalar(field.value(item)) }}</dd>
        </div>
      </dl>

      <dl v-if="schema.secondaryMetaFields?.length" class="catalog-meta catalog-meta-secondary">
        <div v-for="field in schema.secondaryMetaFields" :key="field.key">
          <dt>{{ field.label }}</dt>
          <dd>{{ formatScalar(field.value(item)) }}</dd>
        </div>
      </dl>

      <div v-if="resolveVisibleActions(item).length > 0" class="card-actions">
        <BaseButton
          v-for="action in resolveVisibleActions(item)"
          :key="action.key"
          :variant="action.buttonType ?? 'ghost'"
          :disabled="isActionDisabled(action, item)"
          :loading="isActionLoading(action, item)"
          @click.stop="action.onClick(item)"
        >
          {{ isActionLoading(action, item) ? action.loadingLabel ?? action.label : action.label }}
        </BaseButton>
      </div>

      <slot name="actions" :item="item" />
    </BaseCard>
  </div>
</template>

<script setup lang="ts" generic="Item extends Record<string, unknown>">
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import BaseCard from "@/components/common/BaseCard.vue";
import BaseEmptyState from "@/components/common/BaseEmptyState.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import type { SchemaAction, SchemaCatalogCardSchema } from "@/components/common/displaySchema";

const props = withDefaults(
  defineProps<{
    items: Item[];
    itemKey: keyof Item | ((item: Item) => string);
    schema: SchemaCatalogCardSchema<Item>;
    loading?: boolean;
    errorMessage?: string;
    loadingText?: string;
    emptyText?: string;
    emptyDescription?: string;
  }>(),
  {
    loading: false,
    errorMessage: "",
    loadingText: "",
    emptyText: "",
    emptyDescription: "",
  },
);

const { t } = useI18n();

const resolvedLoadingText = computed(() => props.loadingText || t("common.loading"));
const resolvedEmptyText = computed(() => props.emptyText || t("common.noData"));
const resolvedEmptyDescription = computed(() => props.emptyDescription || t("common.noDescription"));

function resolveItemKey(item: Item): string {
  if (typeof props.itemKey === "function") {
    return props.itemKey(item);
  }

  return String(item[props.itemKey] ?? "");
}

function formatScalar(value: unknown): string {
  if (value === null || value === undefined || value === "") {
    return "-";
  }

  return String(value);
}

function hasScalar(value: unknown): boolean {
  return value !== null && value !== undefined && value !== "";
}

function formatDescription(item: Item): string {
  if (!props.schema.description) {
    return resolvedEmptyDescription.value;
  }

  const value = props.schema.description(item);
  return hasScalar(value) ? String(value) : resolvedEmptyDescription.value;
}

function resolveVisibleActions(item: Item): SchemaAction<Item>[] {
  return (props.schema.actions ?? []).filter((action) => action.visible?.(item) ?? true);
}

function isActionLoading(action: SchemaAction<Item>, item: Item): boolean {
  return action.loading?.(item) ?? false;
}

function isActionDisabled(action: SchemaAction<Item>, item: Item): boolean {
  return Boolean(action.disabled?.(item) || isActionLoading(action, item));
}
</script>
