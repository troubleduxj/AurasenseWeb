<template>
  <section class="page-container page-stack">
    <div class="page-card">
      <p class="page-description">
        {{ pageDescription }}
      </p>
    </div>

    <div v-if="showSummaryCards" class="summary-strip">
      <article class="summary-card summary-card-accent">
        <label>{{ t("system.placeholder.currentRole") }}</label>
        <strong>{{ accessStore.roles.length }}</strong>
        <p>{{ t("system.placeholder.rolesLoaded") }}</p>
      </article>
      <article class="summary-card">
        <label>{{ t("system.placeholder.permissionCount") }}</label>
        <strong>{{ accessStore.permissions.length }}</strong>
        <p>{{ t("system.placeholder.permissionsLoaded") }}</p>
      </article>
      <article class="summary-card summary-card-warning">
        <label>{{ t("system.placeholder.accessibleMenus") }}</label>
        <strong>{{ flattenedMenuCount }}</strong>
        <p>{{ t("system.placeholder.menusLoaded") }}</p>
      </article>
    </div>

    <div class="page-card">
      <div class="section-heading">
        <div>
          <h2>{{ t("system.placeholder.implementationStatus") }}</h2>
          <p>{{ t("system.placeholder.implementationDescription") }}</p>
        </div>
      </div>

      <div class="context-grid">
        <article class="context-card">
          <span class="context-card-label">{{ t("system.placeholder.completed") }}</span>
          <strong>{{ t("system.placeholder.completedTitle") }}</strong>
          <p>{{ t("system.placeholder.completedDescription") }}</p>
        </article>
        <article class="context-card">
          <span class="context-card-label">{{ t("system.placeholder.nextStep") }}</span>
          <strong>{{ t("system.placeholder.nextStepTitle") }}</strong>
          <p>{{ t("system.placeholder.nextStepDescription") }}</p>
        </article>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute } from "vue-router";

import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import { useAccessStore } from "@/store/access";

const route = useRoute();
const accessStore = useAccessStore();
const { t } = useI18n();
const showSummaryCards = useSummaryCardVisibility("system.placeholder");

const pageDescription = computed(() =>
  typeof route.meta.pageDescriptionKey === "string"
    ? t(route.meta.pageDescriptionKey)
    : t("system.placeholder.fallbackDescription"),
);

const flattenedMenuCount = computed(() => {
  const walk = (nodes: typeof accessStore.menus): number =>
    nodes.reduce((total, node) => total + 1 + walk(node.children), 0);
  return walk(accessStore.menus);
});
</script>

