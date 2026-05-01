<template>
  <WorkbenchWidgetShell
    eyebrow="Platform"
    title="插件状态摘要"
    description="面向平台管理员的插件启用、迁移和基础依赖概览。"
    link-label="进入插件管理"
    link-to="/platform/plugin"
    :status-message="loading ? '正在加载插件状态...' : errorMessage"
    :status-tone="errorMessage ? 'error' : 'info'"
  >
      <div class="summary-strip plugin-summary-strip">
        <article class="summary-card summary-card-accent">
          <label>启用插件</label>
          <strong>{{ enabledCount }}</strong>
          <p>当前处于启用状态的插件数量。</p>
        </article>
        <article class="summary-card">
          <label>迁移分支</label>
          <strong>{{ migratedCount }}</strong>
          <p>已声明迁移分支的插件数量。</p>
        </article>
      </div>

      <div class="plugin-layout">
        <div class="widget-list">
          <article v-for="plugin in topPlugins" :key="plugin.name" class="widget-list-item">
            <div class="widget-list-topline">
              <strong>{{ plugin.name }}</strong>
              <span class="status-pill" :class="plugin.enabled ? 'status-pill-online' : 'status-pill-offline'">
                {{ plugin.enabled ? "Active" : "Inactive" }}
              </span>
            </div>
            <p>{{ plugin.description || "暂无插件说明" }}</p>
            <span class="widget-meta">v{{ plugin.version }} · {{ plugin.dependency_count }} 项依赖</span>
          </article>
        </div>

        <div class="plugin-highlight">
          <strong>插件治理提示</strong>
          <p>建议后续接入插件依赖关系、禁用原因和迁移状态详情，避免这里只剩静态数字。</p>
        </div>
      </div>
  </WorkbenchWidgetShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { fetchWorkbenchOverview, type WorkbenchPluginDigestItem } from "@/api/system/workbench";
import { getWorkbenchCachedData } from "@/features/workbench/cache";
import WorkbenchWidgetShell from "@/features/workbench/components/WorkbenchWidgetShell.vue";

const loading = ref(true);
const errorMessage = ref("");
const plugins = ref<WorkbenchPluginDigestItem[]>([]);
const enabledCount = ref(0);
const migratedCount = ref(0);

const topPlugins = computed(() => plugins.value.slice(0, 4));

async function loadWidget() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const overview = await getWorkbenchCachedData(
      "system:workbench:overview",
      30_000,
      fetchWorkbenchOverview,
    );
    plugins.value = overview.plugins?.top_items ?? [];
    enabledCount.value = overview.plugins?.enabled_count ?? 0;
    migratedCount.value = overview.plugins?.migrated_count ?? 0;
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载插件状态失败。";
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWidget();
});
</script>

<style scoped>
.plugin-summary-strip {
  grid-template-columns: repeat(2, minmax(0, 1fr));
}

.plugin-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(240px, 0.9fr);
  gap: 14px;
  align-items: stretch;
}

.widget-list {
  display: grid;
  gap: 12px;
}

.plugin-highlight {
  display: grid;
  align-content: start;
  gap: 10px;
  padding: 16px 18px;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  background:
    linear-gradient(135deg, color-mix(in srgb, var(--color-action-primary-soft) 68%, white), transparent),
    color-mix(in srgb, var(--panel-soft-bg) 80%, transparent);
}

.plugin-highlight strong {
  color: var(--color-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.plugin-highlight p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.6;
}

.widget-list-item {
  display: grid;
  gap: 6px;
  padding: 14px 16px;
  border: 1px solid var(--color-border-default);
  border-radius: 14px;
  background: color-mix(in srgb, var(--panel-soft-bg) 82%, transparent);
}

.widget-list-item p,
.widget-meta {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.widget-list-topline {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  align-items: center;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 68px;
  padding: 4px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 700;
}

.status-pill-online {
  background: color-mix(in srgb, var(--color-status-success) 16%, transparent);
  color: var(--color-status-success);
}

.status-pill-offline {
  background: color-mix(in srgb, var(--color-border-default) 68%, transparent);
  color: var(--color-text-secondary);
}

@media (max-width: 1024px) {
  .plugin-summary-strip,
  .plugin-layout {
    grid-template-columns: 1fr;
  }
}
</style>
