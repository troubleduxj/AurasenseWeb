<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('platform.apiDocs.title')"
      :description="t('platform.apiDocs.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <a
            class="primary-button"
            :href="swaggerUrl"
            target="_blank"
            rel="noopener noreferrer"
          >
            {{ t("platform.apiDocs.openInNew") }}
          </a>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="api-docs-frame-wrapper page-card">
      <iframe
        :src="swaggerUrl"
        class="api-docs-frame"
        :title="t('platform.apiDocs.title')"
      />
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";

const { t } = useI18n();
const swaggerUrl = computed(() => `${window.location.origin}/docs`);
</script>

<style scoped>
.api-docs-frame-wrapper {
  flex: 1;
  border: 1px solid var(--border-default);
  border-radius: 8px;
  overflow: hidden;
  min-height: 0;
  height: calc(100vh - 200px);
}
.api-docs-frame {
  width: 100%;
  height: 100%;
  border: none;
}
</style>

