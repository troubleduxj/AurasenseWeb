import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "system-notification-summary",
    plugin: "system",
    title: "通知摘要",
    surface: "home",
    area: "tasks",
    order: 210,
    width: "lg",
    priority: 40,
    loadStrategy: "eager",
    permissionCode: "system:notification:view",
    component: () => import("./widgets/SystemNotificationSummaryWidget.vue"),
  },
];
