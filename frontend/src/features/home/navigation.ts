import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export interface HomePageDefinition {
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

export const homePageDefinitions: HomePageDefinition[] = [
  {
    path: "",
    name: "HomeDashboard",
    titleKey: "home.pages.dashboard.title",
    navTitleKey: "home.pages.dashboard.title",
    navDescriptionKey: "home.pages.dashboard.description",
    pageCode: "HD",
    permissionCode: "home:dashboard:view",
    navIcon: "home",
    component: () => import("@/views/home/index.vue"),
  },
];

/** 组件映射表，用于后端驱动路由注册时匹配组件。 */
export const componentMap: Record<string, unknown> = Object.fromEntries(
  homePageDefinitions.map((item) => [item.name, item.component]),
);

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "home",
  rootPath: "/home",
  pages: homePageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: "home.section.title",
    sectionDescriptionKey: "home.section.description",
    sectionPath: "/home",
    navIcon: item.navIcon,
  })),
};
