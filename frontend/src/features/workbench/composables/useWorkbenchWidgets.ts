import { computed } from "vue";

import { useAccessStore } from "@/store/access";
import { hasPermission } from "@/features/system/access";
import { useWorkbenchPreferences } from "./useWorkbenchPreferences";
import { getRegisteredWorkbenchWidgets } from "../registry";
import type {
  WorkbenchWidgetArea,
  WorkbenchWidgetDefinition,
  WorkbenchWidgetSurface,
} from "../types";

function sortWidgets(a: WorkbenchWidgetDefinition, b: WorkbenchWidgetDefinition): number {
  const orderA = a.order ?? 999;
  const orderB = b.order ?? 999;

  if (orderA !== orderB) {
    return orderA - orderB;
  }

  return a.title.localeCompare(b.title, "zh-CN");
}

export function useWorkbenchWidgets(surface: WorkbenchWidgetSurface = "home") {
  const accessStore = useAccessStore();
  const {
    preferences,
    hiddenWidgetKeySet,
    recommendedTemplate,
    setWidgetHidden,
    setWidgetOrder,
    applyTemplate,
    resetPreferences,
  } = useWorkbenchPreferences();

  const availableWidgets = computed(() => {
    const roleSet = new Set(
      accessStore.roles.flatMap(role => [role.code, role.name]).filter(Boolean),
    );

    return getRegisteredWorkbenchWidgets()
      .filter((widget) => {
        const widgetSurface = widget.surface ?? "home";
        if (widgetSurface !== surface) {
          return false;
        }

        if (widget.permissionCode && !hasPermission(widget.permissionCode)) {
          return false;
        }

        if (widget.roles?.length && !widget.roles.some(role => roleSet.has(role))) {
          return false;
        }

        if (widget.enabled && !widget.enabled()) {
          return false;
        }

        return true;
      })
      .sort(sortWidgets);
  });

  const availableWidgetsByArea = computed(() => {
    const grouped: Record<WorkbenchWidgetArea, WorkbenchWidgetDefinition[]> = {
      overview: [],
      business: [],
      shortcuts: [],
      tasks: [],
      insights: [],
    };

    for (const widget of availableWidgets.value) {
      grouped[widget.area].push(widget);
    }

    for (const area of Object.keys(grouped) as WorkbenchWidgetArea[]) {
      const preferredOrder = preferences.value.widgetOrder[area] ?? [];
      const preferredIndexMap = new Map(preferredOrder.map((key, index) => [key, index]));

      grouped[area].sort((a, b) => {
        const preferredIndexA = preferredIndexMap.get(a.key);
        const preferredIndexB = preferredIndexMap.get(b.key);

        if (preferredIndexA != null && preferredIndexB != null && preferredIndexA !== preferredIndexB) {
          return preferredIndexA - preferredIndexB;
        }

        if (preferredIndexA != null) {
          return -1;
        }

        if (preferredIndexB != null) {
          return 1;
        }

        return sortWidgets(a, b);
      });
    }

    return grouped;
  });

  const visibleWidgets = computed(() =>
    availableWidgets.value.filter(widget => !hiddenWidgetKeySet.value.has(widget.key)),
  );

  const widgetsByArea = computed(() => {
    const grouped: Record<WorkbenchWidgetArea, WorkbenchWidgetDefinition[]> = {
      overview: [],
      business: [],
      shortcuts: [],
      tasks: [],
      insights: [],
    };

    for (const area of Object.keys(grouped) as WorkbenchWidgetArea[]) {
      grouped[area] = availableWidgetsByArea.value[area].filter(
        widget => !hiddenWidgetKeySet.value.has(widget.key),
      );
    }

    return grouped;
  });

  return {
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
  };
}
