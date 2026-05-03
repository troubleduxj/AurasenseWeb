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

function validateWidgetSurface(widget: WorkbenchWidgetDefinition) {
  const surface = widget.surface ?? "home";

  if (surface === "home" && widget.area === "business") {
    console.warn(
      `[workbench] Widget "${widget.key}" is registered on "home" with area "business". ` +
      "Home surface should remain user-centric; consider moving this widget to a dashboard surface.",
    );
  }
}

export function registerWorkbenchWidgets(widgets: WorkbenchWidgetDefinition[]): void {
  ensureDiscoveredWidgetsLoaded();

  for (const widget of widgets) {
    validateWidgetSurface(widget);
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
