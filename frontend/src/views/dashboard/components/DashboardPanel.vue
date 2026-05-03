<template>
  <section class="page-card dashboard-panel">
    <header class="dashboard-panel__header">
      <div class="dashboard-panel__copy">
        <p v-if="eyebrow" class="dashboard-panel__eyebrow">{{ eyebrow }}</p>
        <h3 class="dashboard-panel__title">{{ title }}</h3>
        <p v-if="description" class="dashboard-panel__description">{{ description }}</p>
      </div>
      <div v-if="$slots.actions" class="dashboard-panel__actions">
        <slot name="actions" />
      </div>
    </header>
    <div class="dashboard-panel__body">
      <slot />
    </div>
  </section>
</template>

<script setup lang="ts">
defineProps<{
  title: string;
  description?: string;
  eyebrow?: string;
}>();
</script>

<style scoped>
.dashboard-panel {
  display: grid;
  gap: 16px;
}

.dashboard-panel__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.dashboard-panel__copy {
  display: grid;
  gap: 4px;
}

.dashboard-panel__eyebrow {
  margin: 0;
  color: var(--color-action-primary);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.dashboard-panel__title {
  margin: 0;
  color: var(--color-text-primary);
  font-size: 18px;
  line-height: 1.2;
}

.dashboard-panel__description {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.dashboard-panel__actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.dashboard-panel__body {
  display: grid;
  gap: 16px;
}
</style>
