<template>
  <section class="page-card widget-shell">
    <header class="widget-shell__header">
      <div class="widget-shell__copy">
        <p v-if="eyebrow" class="widget-shell__eyebrow">{{ eyebrow }}</p>
        <h3 class="widget-shell__title">{{ title }}</h3>
        <p v-if="description" class="widget-shell__description">{{ description }}</p>
      </div>

      <div v-if="hasActions" class="widget-shell__actions">
        <slot name="actions">
          <RouterLink v-if="linkTo && linkLabel" class="widget-shell__link" :to="linkTo">
            {{ linkLabel }}
          </RouterLink>
          <span v-else-if="note" class="widget-shell__note">{{ note }}</span>
        </slot>
      </div>
    </header>

    <div v-if="statusMessage" class="widget-shell__banner" :class="statusToneClass">
      {{ statusMessage }}
    </div>
    <div v-else class="widget-shell__body">
      <slot />
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, useSlots } from "vue";
import { RouterLink, type RouteLocationRaw } from "vue-router";

const props = withDefaults(defineProps<{
  eyebrow?: string;
  title: string;
  description?: string;
  linkTo?: RouteLocationRaw;
  linkLabel?: string;
  note?: string;
  statusMessage?: string;
  statusTone?: "info" | "error";
}>(), {
  eyebrow: "",
  description: "",
  linkTo: undefined,
  linkLabel: "",
  note: "",
  statusMessage: "",
  statusTone: "info",
});

const slots = useSlots();

const hasActions = computed(() =>
  Boolean(slots.actions || (props.linkTo && props.linkLabel) || props.note),
);

const statusToneClass = computed(() =>
  props.statusTone === "error" ? "widget-shell__banner-error" : "widget-shell__banner-info",
);
</script>

<style scoped>
.widget-shell {
  display: grid;
  gap: 16px;
}

.widget-shell__header {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  align-items: flex-start;
  flex-wrap: wrap;
}

.widget-shell__copy {
  display: grid;
  gap: 4px;
  flex: 1;
  min-width: 0;
}

.widget-shell__eyebrow {
  margin: 0;
  color: var(--color-action-primary);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.widget-shell__title {
  margin: 0;
  color: var(--color-text-primary);
  font-size: 18px;
  line-height: 1.2;
}

.widget-shell__description {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.widget-shell__actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  flex-wrap: wrap;
  flex-shrink: 0;
  margin-left: auto;
}

.widget-shell__link {
  display: inline-flex;
  align-items: center;
  color: var(--color-action-primary);
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
}

.widget-shell__note {
  color: var(--color-text-muted);
  font-size: 12px;
}

.widget-shell__banner {
  padding: 12px 14px;
  border-radius: 12px;
  font-size: 13px;
}

.widget-shell__banner-info {
  background: color-mix(in srgb, var(--color-status-info-soft) 72%, transparent);
  color: var(--color-text-secondary);
}

.widget-shell__banner-error {
  background: color-mix(in srgb, var(--color-status-danger-soft) 76%, transparent);
  color: var(--color-status-danger);
}

.widget-shell__body {
  display: grid;
  gap: 16px;
}

:global(:root[data-theme="enterprise-pro"] .widget-shell) {
  gap: 14px;
}

:global(:root[data-theme="enterprise-pro"] .widget-shell__eyebrow) {
  display: inline-flex;
  align-items: center;
  min-height: 22px;
  padding: 0 10px;
  border: 1px solid rgba(198, 214, 241, 0.9);
  border-radius: 999px;
  background: rgba(244, 248, 255, 0.98);
  color: var(--color-action-primary);
  letter-spacing: 0.12em;
}

:global(:root[data-theme="enterprise-pro"] .widget-shell__title) {
  font-size: 18px;
  font-weight: 800;
}

:global(:root[data-theme="enterprise-pro"] .widget-shell__description) {
  font-size: 13px;
}

:global(:root[data-theme="enterprise-pro"] .widget-shell__link) {
  min-height: 30px;
  padding: 0 10px;
  border: 1px solid rgba(198, 214, 241, 0.9);
  border-radius: 999px;
  background: rgba(244, 248, 255, 0.98);
}

@media (max-width: 768px) {
  .widget-shell__header {
    flex-direction: column;
  }

  .widget-shell__actions {
    width: 100%;
    justify-content: flex-start;
    margin-left: 0;
  }
}
</style>
