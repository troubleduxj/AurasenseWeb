import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "home-welcome",
    plugin: "home",
    title: "欢迎卡片",
    surface: "home",
    area: "overview",
    order: 10,
    width: "full",
    priority: 10,
    loadStrategy: "eager",
    permissionCode: "home:dashboard:view",
    component: () => import("./widgets/HomeWelcomeWidget.vue"),
  },
];
