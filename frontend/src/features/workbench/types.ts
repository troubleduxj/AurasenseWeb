export type WorkbenchWidgetArea =
  | "overview"
  | "business"
  | "shortcuts"
  | "tasks"
  | "insights";

export type WorkbenchWidgetWidth = "sm" | "md" | "lg" | "half" | "full";
export type WorkbenchWidgetLoadStrategy = "eager" | "lazy";

export interface WorkbenchWidgetDefinition {
  key: string;
  plugin: string;
  title: string;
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
