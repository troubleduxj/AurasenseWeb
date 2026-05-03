<template>
  <section class="workbench-page">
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
          {{ section.widgets.length }} 个卡片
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
        <span class="workbench-empty__hint">当前分区暂无可展示卡片。</span>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { Icon } from "@iconify/vue";

import WorkbenchWidgetHost from "@/features/workbench/components/WorkbenchWidgetHost.vue";
import {
  workbenchSectionMeta,
  workbenchSectionOrder,
} from "@/features/workbench/sections";
import { useWorkbenchWidgets } from "@/features/workbench/composables/useWorkbenchWidgets";
import type {
  WorkbenchWidgetDefinition,
  WorkbenchWidgetSurface,
  WorkbenchWidgetWidth
} from "@/features/workbench/types";

const props = withDefaults(
  defineProps<{
    surface?: WorkbenchWidgetSurface;
  }>(),
  {
    surface: "home",
  },
);

type DisplayWidth = WorkbenchWidgetWidth | "half";
type DisplayWidget = WorkbenchWidgetDefinition & { displayWidth: DisplayWidth };

const {
  widgetsByArea,
} = useWorkbenchWidgets(props.surface);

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
    }))
    .filter(section => section.widgets.length > 0),
);
</script>

<style scoped>
.workbench-page {
  --page-max-width: 100%;
  --page-padding-x: 18px;
  --page-padding-y: 12px;
  --page-gap: 14px;
  display: flex;
  flex-direction: column;
  width: 100%;
  max-width: var(--page-max-width);
  margin: 0;
  padding: var(--page-padding-y) var(--page-padding-x);
  gap: var(--page-gap);
}

.workbench-section {
  display: grid;
  gap: 10px;
}

.workbench-section__header :deep(h2) {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

.workbench-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 16px;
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
.workbench-empty__hint {
  color: var(--color-text-muted);
  font-size: 12px;
}

@media (max-width: 1280px) {
  .workbench-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 1024px) {
  .workbench-empty {
    flex-direction: column;
    align-items: stretch;
  }
}

@media (max-width: 768px) {
  .workbench-grid {
    grid-template-columns: 1fr;
  }
}
</style>
