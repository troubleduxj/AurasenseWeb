import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export interface DashboardPageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  navIcon: string;
  component: NonNullable<RouteRecordRaw["component"]>;
}

export const dashboardPageDefinitions: DashboardPageDefinition[] = [
  {
    path: "system",
    name: "DashboardSystem",
    titleKey: "dashboard.pages.system.title",
    navTitleKey: "dashboard.pages.system.title",
    navDescriptionKey: "dashboard.pages.system.description",
    pageCode: "DS",
    permissionCode: "system:view",
    navIcon: "settings",
    component: () => import("@/views/dashboard/system.vue"),
  },
  {
    path: "device",
    name: "DashboardDevice",
    titleKey: "dashboard.pages.device.title",
    navTitleKey: "dashboard.pages.device.title",
    navDescriptionKey: "dashboard.pages.device.description",
    pageCode: "DD",
    permissionCode: "monitor:dashboard:view",
    navIcon: "device",
    component: () => import("@/views/dashboard/device.vue"),
  },
];

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "dashboard",
  rootPath: "/dashboard",
  pages: dashboardPageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: "dashboard.section.title",
    sectionDescriptionKey: "dashboard.section.description",
    sectionPath: "/dashboard/system",
    navIcon: item.navIcon,
  })),
};

export const componentMap: Record<string, unknown> = Object.fromEntries(
  dashboardPageDefinitions.map((item) => [item.name, item.component]),
);
