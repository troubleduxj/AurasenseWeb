<template>
  <div class="base-pagination">
    <div v-if="showTotal" class="base-pagination-summary">
      {{ t("common.paginationSummary", { start: safeStart, end: safeEnd, total }) }}
    </div>

    <div class="base-pagination-controls">
      <label v-if="showPageSizeSelector" class="base-pagination-size">
        <span class="base-pagination-size-label">{{ pageSizeLabel }}</span>
        <BaseSelect
          class="base-pagination-size-select"
          :model-value="String(pageSize)"
          :options="resolvedPageSizeOptions"
          :disabled="disabled"
          @update:model-value="handlePageSizeChange"
        />
      </label>

      <div class="base-pagination-nav">
        <BaseButton
          class="base-pagination-nav-button"
          size="sm"
          variant="ghost"
          :title="firstPageLabel"
          :aria-label="firstPageLabel"
          :disabled="disabled || page <= 1"
          @click="$emit('update:page', 1)"
        >
          <span class="base-pagination-nav-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M5.5 3.5L1.5 8L5.5 12.5" />
              <path d="M10.5 3.5L6.5 8L10.5 12.5" />
            </svg>
          </span>
        </BaseButton>

        <BaseButton
          class="base-pagination-nav-button"
          size="sm"
          variant="ghost"
          :title="prevPageLabel"
          :aria-label="prevPageLabel"
          :disabled="disabled || page <= 1"
          @click="$emit('update:page', page - 1)"
        >
          <span class="base-pagination-nav-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M9.75 3.5L5.25 8L9.75 12.5" />
            </svg>
          </span>
        </BaseButton>

        <div v-if="paginationMode === 'full'" class="base-pagination-pages" :aria-label="pageIndicatorLabel">
          <template v-for="item in visiblePageItems" :key="`page-${item}`">
            <span v-if="item === 'ellipsis'" class="base-pagination-ellipsis">...</span>
            <button
              v-else
              type="button"
              class="base-pagination-page"
              :class="{ 'base-pagination-page-active': item === page }"
              :disabled="disabled || item === page"
              @click="$emit('update:page', item)"
            >
              {{ item }}
            </button>
          </template>
        </div>

        <form v-if="showQuickJumper" class="base-pagination-jump" @submit.prevent="submitJump">
          <span class="base-pagination-jump-label">{{ jumpToPageLabel }}</span>
          <input
            v-model="draftPage"
            class="base-pagination-jump-input"
            type="number"
            inputmode="numeric"
            min="1"
            :max="String(totalPages)"
            :disabled="disabled"
          />
          <button class="base-pagination-jump-button" type="submit" :disabled="disabled">
            {{ goPageLabel }}
          </button>
        </form>

        <BaseButton
          class="base-pagination-nav-button"
          size="sm"
          variant="ghost"
          :title="nextPageLabel"
          :aria-label="nextPageLabel"
          :disabled="disabled || page >= totalPages"
          @click="$emit('update:page', page + 1)"
        >
          <span class="base-pagination-nav-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M6.25 3.5L10.75 8L6.25 12.5" />
            </svg>
          </span>
        </BaseButton>

        <BaseButton
          class="base-pagination-nav-button"
          size="sm"
          variant="ghost"
          :title="lastPageLabel"
          :aria-label="lastPageLabel"
          :disabled="disabled || page >= totalPages"
          @click="$emit('update:page', totalPages)"
        >
          <span class="base-pagination-nav-icon" aria-hidden="true">
            <svg viewBox="0 0 16 16" fill="none">
              <path d="M5.5 3.5L9.5 8L5.5 12.5" />
              <path d="M10.5 3.5L14.5 8L10.5 12.5" />
            </svg>
          </span>
        </BaseButton>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useI18n } from "vue-i18n";

import BaseButton from "@/components/common/BaseButton.vue";
import BaseSelect from "@/components/common/BaseSelect.vue";

const props = withDefaults(
  defineProps<{
    page: number;
    pageSize: number;
    total: number;
    totalPages: number;
    start: number;
    end: number;
    pageSizeOptions?: number[];
    paginationMode?: "simple" | "full";
    showTotal?: boolean;
    showPageSizeSelector?: boolean;
    showQuickJumper?: boolean;
    disabled?: boolean;
  }>(),
  {
    pageSizeOptions: () => [10, 20, 50, 100],
    paginationMode: "full",
    showTotal: true,
    showPageSizeSelector: true,
    showQuickJumper: false,
    disabled: false,
  },
);

const emit = defineEmits<{
  (event: "update:page", value: number): void;
  (event: "update:pageSize", value: number): void;
}>();

const { t, te } = useI18n();

const resolvedPageSizeOptions = computed(() =>
  props.pageSizeOptions.map((value) => ({
    label: String(value),
    value: String(value),
  })),
);
const draftPage = ref(String(props.page));
const visiblePageItems = computed<Array<number | "ellipsis">>(() => {
  if (props.totalPages <= 5) {
    return Array.from({ length: props.totalPages }, (_, index) => index + 1);
  }

  if (props.page <= 3) {
    return [1, 2, 3, 4, "ellipsis", props.totalPages];
  }

  if (props.page >= props.totalPages - 2) {
    return [1, "ellipsis", props.totalPages - 3, props.totalPages - 2, props.totalPages - 1, props.totalPages];
  }

  return [1, "ellipsis", props.page - 1, props.page, props.page + 1, "ellipsis", props.totalPages];
});

const safeStart = computed(() => (props.total === 0 ? 0 : props.start));
const safeEnd = computed(() => (props.total === 0 ? 0 : props.end));
const pageSizeLabel = computed(() => (te("common.pageSize") ? t("common.pageSize") : "Page size"));
const firstPageLabel = computed(() => (te("common.firstPage") ? t("common.firstPage") : "First"));
const prevPageLabel = computed(() => (te("common.prevPage") ? t("common.prevPage") : "Previous"));
const nextPageLabel = computed(() => (te("common.nextPage") ? t("common.nextPage") : "Next"));
const lastPageLabel = computed(() => (te("common.lastPage") ? t("common.lastPage") : "Last"));
const jumpToPageLabel = computed(() => (te("common.jumpToPage") ? t("common.jumpToPage") : "Jump to"));
const goPageLabel = computed(() => (te("common.goPage") ? t("common.goPage") : "Go"));
const pageIndicatorLabel = computed(() =>
  te("common.pageIndicator") ? t("common.pageIndicator", { page: props.page, total: props.totalPages }) : `Page ${props.page} / ${props.totalPages}`,
);

watch(
  () => props.page,
  (value) => {
    draftPage.value = String(value);
  },
  { immediate: true },
);

function handlePageSizeChange(value: string | string[]) {
  const nextValue = Number(Array.isArray(value) ? value[0] : value);
  if (Number.isFinite(nextValue) && nextValue > 0) {
    emit("update:pageSize", nextValue);
  }
}

function submitJump() {
  const nextValue = Number(draftPage.value);
  if (!Number.isFinite(nextValue)) {
    draftPage.value = String(props.page);
    return;
  }

  const normalizedPage = Math.min(Math.max(1, Math.floor(nextValue)), props.totalPages);
  draftPage.value = String(normalizedPage);
  emit("update:page", normalizedPage);
}
</script>
