import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "system-notification-summary",
    plugin: "system",
    title: "通知摘要",
    area: "tasks",
    order: 210,
    width: "lg",
    priority: 40,
    loadStrategy: "eager",
    permissionCode: "system:notification:view",
    component: () => import("./widgets/SystemNotificationSummaryWidget.vue"),
  },
  {
    key: "system-governance-summary",
    plugin: "system",
    title: "治理摘要",
    area: "tasks",
    order: 220,
    width: "md",
    priority: 45,
    loadStrategy: "lazy",
    component: () => import("./widgets/SystemGovernanceWidget.vue"),
  },
];
