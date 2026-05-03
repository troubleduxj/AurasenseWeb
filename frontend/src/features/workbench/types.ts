export type WorkbenchWidgetArea =
  | "overview"
  | "business"
  | "shortcuts"
  | "tasks"
  | "insights";

export type WorkbenchWidgetWidth = "sm" | "md" | "lg" | "half" | "full";
export type WorkbenchWidgetLoadStrategy = "eager" | "lazy";

/**
 * Surface defines which framework-level workbench container may render a widget.
 *
 * Rules:
 * - "home": personal workspace only. Keep widgets lightweight and user-centric:
 *   notifications, favorites, recent visits, quick entry, personal todos.
 *   Do not place heavy monitoring charts or business dashboards here.
 * - "dashboard-system": platform/system-level dashboards owned by the framework.
 * - "dashboard-device": domain/device dashboard area. Business dashboard widgets
 *   should prefer a dedicated dashboard surface instead of re-entering "home".
 */
export type WorkbenchWidgetSurface = "home" | "dashboard-system" | "dashboard-device";

export interface WorkbenchWidgetDefinition {
  key: string;
  plugin: string;
  title: string;
  surface?: WorkbenchWidgetSurface;
  area: WorkbenchWidgetArea;
  order?: number;
  width?: WorkbenchWidgetWidth;
  priority?: number;
  loadStrategy?: WorkbenchWidgetLoadStrategy;
  permissionCode?: string;
  roles?: string[];
  enabled?: () => boolean;
  component: () => Promise<unknown>;
}
