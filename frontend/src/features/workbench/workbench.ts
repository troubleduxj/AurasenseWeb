import type { WorkbenchWidgetDefinition } from "./types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "workbench-recent-visits",
    plugin: "framework",
    title: "最近访问",
    surface: "home",
    area: "shortcuts",
    order: 10,
    width: "lg",
    priority: 15,
    loadStrategy: "eager",
    permissionCode: "home:dashboard:view",
    component: () => import("./widgets/WorkbenchRecentVisitsWidget.vue"),
  },
  {
    key: "workbench-favorites",
    plugin: "framework",
    title: "收藏入口",
    surface: "home",
    area: "shortcuts",
    order: 20,
    width: "md",
    priority: 18,
    loadStrategy: "eager",
    permissionCode: "home:dashboard:view",
    component: () => import("./widgets/WorkbenchFavoritesWidget.vue"),
  },
];
