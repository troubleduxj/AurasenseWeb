import type { WorkbenchWidgetDefinition } from "./types";

interface WorkbenchModule {
  workbenchWidgets?: WorkbenchWidgetDefinition[];
}

const registry = new Map<string, WorkbenchWidgetDefinition>();

const discoveredWorkbenchModules = import.meta.glob<WorkbenchModule>("../**/workbench.ts", {
  eager: true,
});

function ensureDiscoveredWidgetsLoaded() {
  if (registry.size > 0) {
    return;
  }

  for (const module of Object.values(discoveredWorkbenchModules)) {
    if (!module.workbenchWidgets?.length) {
      continue;
    }

    for (const widget of module.workbenchWidgets) {
      registry.set(widget.key, { ...widget });
    }
  }
}

export function registerWorkbenchWidgets(widgets: WorkbenchWidgetDefinition[]): void {
  ensureDiscoveredWidgetsLoaded();

  for (const widget of widgets) {
    registry.set(widget.key, { ...widget });
  }
}

export function getRegisteredWorkbenchWidgets(): WorkbenchWidgetDefinition[] {
  ensureDiscoveredWidgetsLoaded();
  return Array.from(registry.values()).map(widget => ({ ...widget }));
}

export function clearWorkbenchWidgets(): void {
  registry.clear();
}
