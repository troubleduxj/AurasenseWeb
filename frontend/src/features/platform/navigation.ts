import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export interface PlatformPageDefinition {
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

export const platformPageDefinitions: PlatformPageDefinition[] = [
  {
    path: "component-showcase",
    name: "PlatformComponentShowcase",
    titleKey: "platform.pages.componentShowcase.title",
    navTitleKey: "platform.pages.componentShowcase.title",
    navDescriptionKey: "platform.pages.componentShowcase.description",
    pageCode: "PS",
    permissionCode: "system:view",
    navIcon: "book",
    component: () => import("@/views/platform/component-showcase.vue"),
  },
  {
    path: "diagnostic",
    name: "PlatformDiagnostic",
    titleKey: "platform.pages.diagnostic.title",
    navTitleKey: "platform.pages.diagnostic.title",
    navDescriptionKey: "platform.pages.diagnostic.description",
    pageCode: "DG",
    permissionCode: "system:view",
    navIcon: "monitor",
    component: () => import("@/views/platform/diagnostic-center.vue"),
  },
  {
    path: "plugin",
    name: "PlatformPlugin",
    titleKey: "platform.pages.plugin.title",
    navTitleKey: "platform.pages.plugin.title",
    navDescriptionKey: "platform.pages.plugin.description",
    pageCode: "PP",
    permissionCode: "system:plugin:view",
    navIcon: "plugin",
    component: () => import("@/views/platform/plugin-management.vue"),
  },
  {
    path: "monitor",
    name: "PlatformMonitor",
    titleKey: "platform.pages.monitor.title",
    navTitleKey: "platform.pages.monitor.title",
    navDescriptionKey: "platform.pages.monitor.description",
    pageCode: "PM",
    permissionCode: "system:view",
    navIcon: "chart",
    component: () => import("@/views/platform/system-monitor.vue"),
  },
  {
    path: "config",
    name: "PlatformConfig",
    titleKey: "platform.pages.config.title",
    navTitleKey: "platform.pages.config.title",
    navDescriptionKey: "platform.pages.config.description",
    pageCode: "PC",
    permissionCode: "system:config:view",
    navIcon: "config",
    component: () => import("@/views/platform/config-center.vue"),
  },
  {
    path: "audit",
    name: "PlatformAudit",
    titleKey: "platform.pages.audit.title",
    navTitleKey: "platform.pages.audit.title",
    navDescriptionKey: "platform.pages.audit.description",
    pageCode: "PA",
    permissionCode: "system:audit-log:view",
    navIcon: "audit",
    component: () => import("@/views/platform/audit-query.vue"),
  },
  {
    path: "api-docs",
    name: "PlatformApiDocs",
    titleKey: "platform.pages.apiDocs.title",
    navTitleKey: "platform.pages.apiDocs.title",
    navDescriptionKey: "platform.pages.apiDocs.description",
    pageCode: "PD",
    permissionCode: "system:view",
    navIcon: "book",
    component: () => import("@/views/platform/api-docs.vue"),
  },
  {
    path: "theme",
    name: "PlatformTheme",
    titleKey: "platform.pages.theme.title",
    navTitleKey: "platform.pages.theme.title",
    navDescriptionKey: "platform.pages.theme.description",
    pageCode: "PT",
    permissionCode: "system:config:view",
    navIcon: "settings",
    component: () => import("@/views/platform/theme-settings.vue"),
  },
];

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "platform",
  rootPath: "/platform",
  pages: platformPageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: "platform.section.title",
    sectionDescriptionKey: "platform.section.description",
    sectionPath: "/platform/plugin",
    navIcon: item.navIcon,
  })),
};

/** 组件映射表，用于后端驱动路由注册时匹配组件。 */
export const componentMap: Record<string, unknown> = Object.fromEntries(
  platformPageDefinitions.map((item) => [item.name, item.component]),
);
