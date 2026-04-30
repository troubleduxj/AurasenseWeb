<template>
  <div class="placeholder-page">
    <h1>{{ t('common.placeholderTitle') }}</h1>
    <p>{{ t('common.placeholderDescription') }}</p>
  </div>
</template>

<script setup lang="ts">
import { useI18n } from 'vue-i18n';

const { t } = useI18n();
</script>

<style scoped>
.placeholder-page {
  padding: 2rem;
  text-align: center;
  color: var(--text-secondary);
}
</style>

