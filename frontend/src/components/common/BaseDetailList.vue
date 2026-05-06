<template>
  <dl class="base-detail-list">
    <div v-for="item in items" :key="item.key" class="base-detail-list-item">
      <dt>{{ item.label }}</dt>
      <dd v-if="item.preformatted">
        <pre class="detail-pre">{{ formatValue(item.value) }}</pre>
      </dd>
      <dd v-else class="base-detail-list-item__value">{{ formatValue(item.value) }}</dd>
    </div>
  </dl>
</template>

<script setup lang="ts">
interface BaseDetailListItem {
  key: string;
  label: string;
  value: unknown;
  preformatted?: boolean;
}

defineProps<{
  items: BaseDetailListItem[];
}>();

function formatValue(value: unknown): string {
  if (value === null || value === undefined || value === "") {
    return "-";
  }

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  return String(value);
}
</script>
