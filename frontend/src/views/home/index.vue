<template>
  <section class="page-container page-stack workbench-page">
    <div
      v-for="section in workbenchSections"
      :key="section.key"
      class="workbench-section"
      :class="`workbench-section-${section.key}`"
    >
      <header class="base-section-header workbench-section__header">
        <div class="base-section-header-copy">
          <h2>
            <Icon :icon="section.icon" width="16" height="16" />
            <span>{{ section.title }}</span>
          </h2>
          <p>{{ section.description }}</p>
        </div>
        <div class="base-section-header-meta">
          {{ section.widgets.length }}/{{ section.availableWidgets.length }}
        </div>
      </header>

      <div v-if="section.widgets.length > 0" class="workbench-grid">
        <WorkbenchWidgetHost
          v-for="widget in section.widgets"
          :key="widget.key"
          :widget="widget"
          :display-width="widget.displayWidth"
        />
      </div>

      <div v-else class="base-panel base-panel-soft workbench-empty">
        <div class="workbench-empty__copy">
          <strong>{{ section.emptyTitle }}</strong>
          <p>{{ section.emptyDescription }}</p>
        </div>
        <button type="button" class="base-button base-button-ghost" @click="toggleManagePanel">
          管理当前分区
        </button>
      </div>
    </div>

    <div
      v-if="managePanelVisible"
      class="workbench-manage-overlay"
      role="presentation"
      @click.self="managePanelVisible = false"
    >
      <section class="base-panel workbench-manage-panel" role="dialog" aria-modal="true" aria-labelledby="workbench-manage-title">
        <header class="base-modal-header workbench-manage-panel__header">
          <div class="base-modal-header-copy">
            <h2 id="workbench-manage-title">工作台布局管理</h2>
            <p>支持按当前用户隐藏卡片，并对同分区卡片进行基础排序，结果会保存在本地。</p>
            <p>
              当前推荐模板：{{ recommendedTemplate.label }}。
              {{ recommendedTemplate.description }}
            </p>
          </div>
          <div class="base-modal-header-actions">
            <button type="button" class="base-button base-button-ghost" @click="applyRecommendedLayout">
              套用推荐布局
            </button>
            <button type="button" class="base-button base-button-ghost" @click="resetLayout">
              恢复默认
            </button>
            <button type="button" class="base-button base-button-primary" @click="managePanelVisible = false">
              完成
            </button>
          </div>
        </header>

        <div class="workbench-manage-sections">
          <section
            v-for="section in workbenchSections"
            :key="`${section.key}-manage`"
            class="workbench-manage-section"
          >
            <header class="workbench-manage-section__header">
              <div>
                <strong>{{ section.title }}</strong>
                <p>{{ section.description }}</p>
              </div>
              <span>{{ section.availableWidgets.length }} 个卡片</span>
            </header>

            <div v-if="section.availableWidgets.length > 0" class="workbench-manage-list">
              <article
                v-for="(widget, widgetIndex) in section.availableWidgets"
                :key="widget.key"
                class="workbench-manage-item"
              >
                <label class="base-checkbox workbench-manage-item__checkbox">
                  <input
                    :checked="!hiddenWidgetKeySet.has(widget.key)"
                    type="checkbox"
                    @change="handleWidgetVisibilityChange(widget.key, $event)"
                  />
                  <span class="base-checkbox-copy">
                    <strong>{{ widget.title }}</strong>
                    <span class="workbench-manage-item__meta">
                      {{ resolvePluginName(widget.plugin) }} · {{ resolveWidthLabel(widget.width) }}
                    </span>
                    <span
                      v-if="preferences.templateKey === recommendedTemplate.key && !hiddenWidgetKeySet.has(widget.key)"
                      class="workbench-manage-item__hint"
                    >
                      已纳入当前推荐布局
                    </span>
                  </span>
                </label>

                <div class="workbench-manage-item__actions">
                  <button
                    type="button"
                    class="base-button base-button-ghost workbench-manage-item__button"
                    :disabled="widgetIndex === 0"
                    @click="moveWidget(section.key, widget.key, -1)"
                  >
                    上移
                  </button>
                  <button
                    type="button"
                    class="base-button base-button-ghost workbench-manage-item__button"
                    :disabled="widgetIndex === section.availableWidgets.length - 1"
                    @click="moveWidget(section.key, widget.key, 1)"
                  >
                    下移
                  </button>
                </div>
              </article>
            </div>

            <div v-else class="workbench-manage-section__empty">
              当前角色下暂无可配置卡片。
            </div>
          </section>
        </div>
      </section>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from "vue";
import { Icon } from "@iconify/vue";

import WorkbenchWidgetHost from "@/features/workbench/components/WorkbenchWidgetHost.vue";
import {
  onApplyWorkbenchTemplate,
  onToggleWorkbenchManage,
} from "@/features/workbench/actions";
import {
  workbenchSectionMeta,
  workbenchSectionOrder,
} from "@/features/workbench/sections";
import { useWorkbenchWidgets } from "@/features/workbench/composables/useWorkbenchWidgets";
import type {
  WorkbenchWidgetArea,
  WorkbenchWidgetDefinition,
  WorkbenchWidgetWidth,
} from "@/features/workbench/types";

type DisplayWidth = WorkbenchWidgetWidth | "half";
type DisplayWidget = WorkbenchWidgetDefinition & { displayWidth: DisplayWidth };

const {
  preferences,
  recommendedTemplate,
  availableWidgets,
  availableWidgetsByArea,
  visibleWidgets,
  widgetsByArea,
  hiddenWidgetKeySet,
  setWidgetHidden,
  setWidgetOrder,
  applyTemplate,
  resetPreferences,
} = useWorkbenchWidgets();

const managePanelVisible = ref(false);

const pluginNameMap: Record<string, string> = {
  framework: "框架内置",
  home: "平台内置",
  monitor: "监测插件",
  system: "系统插件",
  platform: "平台插件",
};

const widthLabelMap = {
  sm: "窄卡片",
  md: "标准卡片",
  lg: "宽卡片",
  half: "半宽卡片",
  full: "全宽卡片",
} as const;

function normalizeSectionWidgetLayout(widgets: WorkbenchWidgetDefinition[]): DisplayWidget[] {
  const fullWidgets = widgets.filter(widget => widget.width === "full");
  const regularWidgets = widgets.filter(widget => widget.width !== "full");

  const normalizedRegularWidgets = (() => {
    if (regularWidgets.length === 0) {
      return [] as DisplayWidget[];
    }

    if (regularWidgets.length === 1) {
      return regularWidgets.map(widget => ({ ...widget, displayWidth: "full" as const }));
    }

    if (regularWidgets.length === 2) {
      return regularWidgets.map(widget => ({ ...widget, displayWidth: "half" as const }));
    }

    return regularWidgets.map(widget => ({
      ...widget,
      displayWidth: widget.width ?? "md",
    }));
  })();

  const normalizedFullWidgets = fullWidgets.map(widget => ({
    ...widget,
    displayWidth: "full" as const,
  }));

  return widgets.map((widget) => {
    const fromFull = normalizedFullWidgets.find(item => item.key === widget.key);
    if (fromFull) {
      return fromFull;
    }

    const fromRegular = normalizedRegularWidgets.find(item => item.key === widget.key);
    if (fromRegular) {
      return fromRegular;
    }

    return {
      ...widget,
      displayWidth: widget.width ?? "md",
    };
  });
}

const workbenchSections = computed(() =>
  workbenchSectionOrder
    .map((key) => ({
      ...workbenchSectionMeta[key],
      widgets: normalizeSectionWidgetLayout(widgetsByArea.value[key]),
      availableWidgets: availableWidgetsByArea.value[key],
    }))
    .filter(section => section.availableWidgets.length > 0),
);

function toggleManagePanel() {
  managePanelVisible.value = !managePanelVisible.value;
}

function resolvePluginName(plugin: string) {
  return pluginNameMap[plugin] ?? plugin;
}

function resolveWidthLabel(width: WorkbenchWidgetWidth | undefined) {
  return widthLabelMap[width ?? "md"];
}

function handleWidgetVisibilityChange(widgetKey: string, event: Event) {
  const target = event.target;
  if (!(target instanceof HTMLInputElement)) {
    return;
  }

  setWidgetHidden(widgetKey, !target.checked);
}

function moveWidget(area: WorkbenchWidgetArea, widgetKey: string, direction: -1 | 1) {
  const keys = availableWidgetsByArea.value[area].map(widget => widget.key);
  const currentIndex = keys.indexOf(widgetKey);
  const targetIndex = currentIndex + direction;

  if (currentIndex < 0 || targetIndex < 0 || targetIndex >= keys.length) {
    return;
  }

  const nextKeys = [...keys];
  const [movedKey] = nextKeys.splice(currentIndex, 1);
  nextKeys.splice(targetIndex, 0, movedKey);
  setWidgetOrder(area, nextKeys);
}

function resetLayout() {
  resetPreferences();
}

function applyRecommendedLayout() {
  applyTemplate(recommendedTemplate.value);
}

const offApplyTemplate = onApplyWorkbenchTemplate(() => {
  applyRecommendedLayout();
});

const offToggleManage = onToggleWorkbenchManage(() => {
  toggleManagePanel();
});

onBeforeUnmount(() => {
  offApplyTemplate();
  offToggleManage();
});
</script>

<style scoped>
.workbench-page {
  --page-max-width: 100%;
}

.workbench-section {
  display: grid;
  gap: 16px;
}

.workbench-section__header :deep(h2) {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.workbench-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 18px;
  align-items: start;
  grid-auto-flow: row dense;
}

.workbench-section-overview .workbench-grid,
.workbench-section-business .workbench-grid {
  grid-template-columns: repeat(6, minmax(0, 1fr));
}

.workbench-section-overview .workbench-grid {
  grid-template-columns: 1fr;
}

.workbench-empty {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  background:
    radial-gradient(circle at top right, var(--workbench-highlight-bg, rgba(61, 122, 190, 0.08)), transparent 34%),
    var(--workbench-panel-bg, var(--color-bg-surface));
}

.workbench-empty__copy {
  display: grid;
  gap: 4px;
}

.workbench-empty__copy strong {
  color: var(--color-text-primary);
  font-size: 14px;
}

.workbench-empty__copy p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.workbench-manage-overlay {
  position: fixed;
  inset: 0;
  z-index: 80;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  padding: 40px 24px;
  background: color-mix(in srgb, var(--color-text-primary) 18%, transparent);
  -webkit-backdrop-filter: blur(8px);
  backdrop-filter: blur(8px);
}

.workbench-manage-panel {
  width: min(1080px, 100%);
  max-height: calc(100vh - 80px);
  overflow: auto;
}

.workbench-manage-panel__header :deep(p) {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.workbench-manage-sections {
  display: grid;
  gap: 18px;
}

.workbench-manage-section {
  display: grid;
  gap: 12px;
  padding: 18px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: 16px;
  background: var(--workbench-panel-bg, color-mix(in srgb, var(--color-bg-surface-alt) 72%, var(--color-bg-surface)));
}

.workbench-manage-section__header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.workbench-manage-section__header strong {
  display: block;
  color: var(--color-text-primary);
  font-size: 14px;
  font-weight: 700;
}

.workbench-manage-section__header p {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
}

.workbench-manage-section__header span,
.workbench-manage-section__empty {
  color: var(--color-text-muted);
  font-size: 12px;
}

.workbench-manage-list {
  display: grid;
  gap: 10px;
}

.workbench-manage-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 16px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: 14px;
  background: var(--workbench-widget-bg, var(--color-bg-surface));
}

.workbench-manage-item__checkbox {
  flex: 1;
  min-width: 0;
}

.workbench-manage-item__checkbox input {
  margin-top: 2px;
}

.workbench-manage-item__meta {
  color: var(--color-text-secondary);
  font-size: 12px;
}

.workbench-manage-item__hint {
  color: var(--workbench-accent-color, var(--color-action-primary));
  font-size: 12px;
  font-weight: 600;
}

.workbench-manage-item__actions {
  display: flex;
  gap: 8px;
  flex-shrink: 0;
}

.workbench-manage-item__button {
  min-height: 32px;
  padding-inline: 12px;
}

.workbench-manage-item__button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

@media (max-width: 1280px) {
  .workbench-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 1024px) {
  .workbench-empty,
  .workbench-manage-item,
  .workbench-manage-section__header {
    flex-direction: column;
    align-items: stretch;
  }

  .workbench-manage-item__actions {
    justify-content: flex-end;
  }
}

@media (max-width: 768px) {
  .workbench-grid {
    grid-template-columns: 1fr;
  }

  .workbench-manage-overlay {
    padding: 20px 12px;
  }
}
</style>
