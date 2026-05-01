import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "platform-system-monitor",
    plugin: "platform",
    title: "系统监控摘要",
    area: "insights",
    order: 310,
    width: "lg",
    priority: 70,
    loadStrategy: "lazy",
    permissionCode: "system:view",
    component: () => import("./widgets/PlatformSystemMonitorWidget.vue"),
  },
  {
    key: "platform-plugin-status",
    plugin: "platform",
    title: "插件状态摘要",
    area: "insights",
    order: 320,
    width: "md",
    priority: 75,
    loadStrategy: "lazy",
    permissionCode: "system:plugin:view",
    component: () => import("./widgets/PlatformPluginStatusWidget.vue"),
  },
];
