import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export type MonitorPageGroupKey = "dashboard" | "monitoring" | "assets" | "statistics";

export interface MonitorPageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  groupKey: MonitorPageGroupKey;
  sectionTitleKey: string;
  sectionDescriptionKey: string;
  navIcon: string;
  component: NonNullable<RouteRecordRaw["component"]>;
}

export interface MonitorNavSection {
  key: MonitorPageGroupKey;
  titleKey: string;
  descriptionKey: string;
  items: Array<{
    path: string;
    name: string;
    navTitleKey: string;
    navDescriptionKey: string;
    pageCode: string;
    permissionCode: string;
  }>;
}

export const monitorSectionMeta: Record<
  MonitorPageGroupKey,
  { titleKey: string; descriptionKey: string; landingPath: string }
> = {
  dashboard: {
    titleKey: "monitor.sections.dashboard.title",
    descriptionKey: "monitor.sections.dashboard.description",
    landingPath: "/monitor/dashboard",
  },
  monitoring: {
    titleKey: "monitor.sections.monitoring.title",
    descriptionKey: "monitor.sections.monitoring.description",
    landingPath: "/monitor/realtime",
  },
  assets: {
    titleKey: "monitor.sections.assets.title",
    descriptionKey: "monitor.sections.assets.description",
    landingPath: "/monitor/device/list",
  },
  statistics: {
    titleKey: "monitor.sections.statistics.title",
    descriptionKey: "monitor.sections.statistics.description",
    landingPath: "/monitor/statistics",
  },
};

export const monitorPageDefinitions: MonitorPageDefinition[] = [
  {
    path: "dashboard",
    name: "MonitorDashboard",
    titleKey: "monitor.pages.dashboard.title",
    navTitleKey: "monitor.pages.dashboard.title",
    navDescriptionKey: "monitor.pages.dashboard.description",
    pageCode: "DB",
    permissionCode: "monitor:dashboard:view",
    groupKey: "dashboard",
    sectionTitleKey: monitorSectionMeta.dashboard.titleKey,
    sectionDescriptionKey: monitorSectionMeta.dashboard.descriptionKey,
    navIcon: "dashboard",
    component: () => import("@/views/monitor/dashboard/index.vue"),
  },
  {
    path: "realtime",
    name: "RealtimeMonitor",
    titleKey: "monitor.pages.realtime.title",
    navTitleKey: "monitor.pages.realtime.title",
    navDescriptionKey: "monitor.pages.realtime.description",
    pageCode: "RT",
    permissionCode: "monitor:realtime:view",
    groupKey: "monitoring",
    sectionTitleKey: monitorSectionMeta.monitoring.titleKey,
    sectionDescriptionKey: monitorSectionMeta.monitoring.descriptionKey,
    navIcon: "pulse",
    component: () => import("@/views/monitor/realtime/index.vue"),
  },
  {
    path: "history",
    name: "HistoryQuery",
    titleKey: "monitor.pages.history.title",
    navTitleKey: "monitor.pages.history.title",
    navDescriptionKey: "monitor.pages.history.description",
    pageCode: "HS",
    permissionCode: "monitor:history:view",
    groupKey: "monitoring",
    sectionTitleKey: monitorSectionMeta.monitoring.titleKey,
    sectionDescriptionKey: monitorSectionMeta.monitoring.descriptionKey,
    navIcon: "history",
    component: () => import("@/views/monitor/history/index.vue"),
  },
  {
    path: "device/list",
    name: "DeviceList",
    titleKey: "monitor.pages.deviceList.title",
    navTitleKey: "monitor.pages.deviceList.title",
    navDescriptionKey: "monitor.pages.deviceList.description",
    pageCode: "DV",
    permissionCode: "monitor:device:list:view",
    groupKey: "assets",
    sectionTitleKey: monitorSectionMeta.assets.titleKey,
    sectionDescriptionKey: monitorSectionMeta.assets.descriptionKey,
    navIcon: "device",
    component: () => import("@/views/monitor/device/list/index.vue"),
  },
  {
    path: "device/type",
    name: "DeviceType",
    titleKey: "monitor.pages.deviceType.title",
    navTitleKey: "monitor.pages.deviceType.title",
    navDescriptionKey: "monitor.pages.deviceType.description",
    pageCode: "TP",
    permissionCode: "monitor:device:type:view",
    groupKey: "assets",
    sectionTitleKey: monitorSectionMeta.assets.titleKey,
    sectionDescriptionKey: monitorSectionMeta.assets.descriptionKey,
    navIcon: "layers",
    component: () => import("@/views/monitor/device/type/index.vue"),
  },
  {
    path: "device/field",
    name: "DeviceField",
    titleKey: "monitor.pages.deviceField.title",
    navTitleKey: "monitor.pages.deviceField.title",
    navDescriptionKey: "monitor.pages.deviceField.description",
    pageCode: "FD",
    permissionCode: "monitor:device:field:view",
    groupKey: "assets",
    sectionTitleKey: monitorSectionMeta.assets.titleKey,
    sectionDescriptionKey: monitorSectionMeta.assets.descriptionKey,
    navIcon: "field",
    component: () => import("@/views/monitor/device/field/index.vue"),
  },
  {
    path: "datasource",
    name: "Datasource",
    titleKey: "monitor.pages.datasource.title",
    navTitleKey: "monitor.pages.datasource.title",
    navDescriptionKey: "monitor.pages.datasource.description",
    pageCode: "DS",
    permissionCode: "monitor:datasource:view",
    groupKey: "assets",
    sectionTitleKey: monitorSectionMeta.assets.titleKey,
    sectionDescriptionKey: monitorSectionMeta.assets.descriptionKey,
    navIcon: "database",
    component: () => import("@/views/monitor/datasource/index.vue"),
  },
  {
    path: "alarm/monitoring",
    name: "AlarmMonitoring",
    titleKey: "monitor.pages.alarmMonitoring.title",
    navTitleKey: "monitor.pages.alarmMonitoring.title",
    navDescriptionKey: "monitor.pages.alarmMonitoring.description",
    pageCode: "AM",
    permissionCode: "monitor:alarm:monitoring:view",
    groupKey: "monitoring",
    sectionTitleKey: monitorSectionMeta.monitoring.titleKey,
    sectionDescriptionKey: monitorSectionMeta.monitoring.descriptionKey,
    navIcon: "alarm",
    component: () => import("@/views/monitor/alarm/monitoring/index.vue"),
  },
  {
    path: "alarm/rules",
    name: "AlarmRules",
    titleKey: "monitor.pages.alarmRules.title",
    navTitleKey: "monitor.pages.alarmRules.title",
    navDescriptionKey: "monitor.pages.alarmRules.description",
    pageCode: "AR",
    permissionCode: "monitor:alarm:rules:view",
    groupKey: "statistics",
    sectionTitleKey: monitorSectionMeta.statistics.titleKey,
    sectionDescriptionKey: monitorSectionMeta.statistics.descriptionKey,
    navIcon: "rule",
    component: () => import("@/views/monitor/alarm/rules/index.vue"),
  },
  {
    path: "alarm/records",
    name: "AlarmRecords",
    titleKey: "monitor.pages.alarmRecords.title",
    navTitleKey: "monitor.pages.alarmRecords.title",
    navDescriptionKey: "monitor.pages.alarmRecords.description",
    pageCode: "RC",
    permissionCode: "monitor:alarm:records:view",
    groupKey: "statistics",
    sectionTitleKey: monitorSectionMeta.statistics.titleKey,
    sectionDescriptionKey: monitorSectionMeta.statistics.descriptionKey,
    navIcon: "alarm",
    component: () => import("@/views/monitor/alarm/records/index.vue"),
  },
  {
    path: "statistics",
    name: "MonitorStatistics",
    titleKey: "monitor.pages.statistics.title",
    navTitleKey: "monitor.pages.statistics.title",
    navDescriptionKey: "monitor.pages.statistics.description",
    pageCode: "ST",
    permissionCode: "monitor:statistics:view",
    groupKey: "statistics",
    sectionTitleKey: monitorSectionMeta.statistics.titleKey,
    sectionDescriptionKey: monitorSectionMeta.statistics.descriptionKey,
    navIcon: "chart",
    component: () => import("@/views/monitor/statistics/index.vue"),
  },
];

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "monitor",
  rootPath: "/monitor",
  pages: monitorPageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: item.sectionTitleKey,
    sectionDescriptionKey: item.sectionDescriptionKey,
    sectionPath: monitorSectionMeta[item.groupKey].landingPath,
    navIcon: item.navIcon,
  })),
};

/** 组件映射表，用于后端驱动路由注册时匹配组件。 */
export const componentMap: Record<string, unknown> = Object.fromEntries(
  monitorPageDefinitions.map((item) => [item.name, item.component]),
);

export const monitorNavigationSections: MonitorNavSection[] = (
  Object.keys(monitorSectionMeta) as MonitorPageGroupKey[]
).map((key) => ({
  key,
  titleKey: monitorSectionMeta[key].titleKey,
  descriptionKey: monitorSectionMeta[key].descriptionKey,
  items: monitorPageDefinitions
    .filter((item) => item.groupKey === key)
    .map(({ path, name, navTitleKey, navDescriptionKey, pageCode, permissionCode }) => ({
      path,
      name,
      navTitleKey,
      navDescriptionKey,
      pageCode,
      permissionCode,
    })),
}));
