<template>
  <div class="order-management-page">
    <h1 class="page-title">{{ t("order_management.pages.list.title") }}</h1>
    <p class="page-desc">{{ t("order_management.pages.list.description") }}</p>
    <div class="content-card">
      <p>{{ t("common.noData") }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useI18n } from "vue-i18n";
const { t } = useI18n();
</script>

<style scoped>
.order-management-page {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
}
.page-title {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 8px;
}
.page-desc {
  color: var(--text-secondary);
  margin-bottom: 24px;
}
.content-card {
  background: var(--surface-card);
  border: 1px solid var(--border-default);
  border-radius: 8px;
  padding: 40px;
  text-align: center;
}
</style>
