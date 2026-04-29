import type { RouteRecordRaw, Router } from "vue-router";
import AppLayout from "@/layouts/AppLayout.vue";
import { fetchPluginRouteConfigs } from "@/api/plugin";

/**
 * 前端插件路由定义。
 */
export interface PluginPageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  component: () => Promise<unknown>;
  sectionTitleKey: string;
  sectionDescriptionKey: string;
  sectionPath: string;
  navIcon?: string;
}

export interface PluginRouteConfig {
  plugin: string;
  rootPath: string;
  pages: PluginPageDefinition[];
}

/** 组件映射表：由本地 features/{plugin}/navigation.ts 提供。 */
export interface PluginComponentMap {
  [routeName: string]: () => Promise<unknown>;
}

interface PluginRouteModule {
  pluginRouteConfig?: PluginRouteConfig;
  componentMap?: PluginComponentMap;
}

const _registry: PluginRouteConfig[] = [];
const discoveredFeatureModules = import.meta.glob<PluginRouteModule>("../features/**/navigation.ts", {
  eager: true,
});

function loadDiscoveredPluginRoutes(): void {
  if (_registry.length > 0) return;
  for (const module of Object.values(discoveredFeatureModules)) {
    if (module.pluginRouteConfig) {
      _registry.push({ ...module.pluginRouteConfig, pages: module.pluginRouteConfig.pages.map((p) => ({ ...p })) });
    }
  }
}

export function registerPluginRoutes(config: PluginRouteConfig): void {
  loadDiscoveredPluginRoutes();
  const existing = _registry.find((r) => r.plugin === config.plugin);
  if (existing) {
    Object.assign(existing, config);
  } else {
    _registry.push(config);
  }
}

export function getRegisteredPlugins(): ReadonlyArray<Readonly<PluginRouteConfig>> {
  loadDiscoveredPluginRoutes();
  return Object.freeze(_registry.map((r) => Object.freeze({ ...r })));
}

export function clearPluginRoutes(): void {
  _registry.length = 0;
}

/** 收集所有本地 features 模块提供的组件映射表。 */
function buildComponentMap(): PluginComponentMap {
  const map: PluginComponentMap = {};
  for (const mod of Object.values(discoveredFeatureModules)) {
    if (mod.componentMap) {
      Object.assign(map, mod.componentMap);
    }
  }
  return map;
}

/** 将 PluginRouteConfig 转换为 vue-router RouteRecordRaw。 */
function pluginConfigToRoute(
  plugin: PluginRouteConfig,
  componentMap: PluginComponentMap,
  layoutComponent: NonNullable<RouteRecordRaw["component"]> = AppLayout,
): RouteRecordRaw {
  return {
    path: plugin.rootPath,
    name: `${plugin.plugin}-root`,
    component: layoutComponent,
    meta: { requiresAuth: true, plugin: plugin.plugin },
    children: plugin.pages.map((page) => ({
      path: page.path,
      name: page.name,
      component: (componentMap[page.name] as (() => Promise<unknown>) | undefined) || (() => import("@/views/placeholder/index.vue")),
      meta: {
        pageKey: `${plugin.plugin}.${page.path.replace(/\//g, ".")}`,
        titleKey: page.titleKey,
        pageCode: page.pageCode,
        pageGroupKey: page.navTitleKey,
        pageDescriptionKey: page.navDescriptionKey,
        navTitleKey: page.navTitleKey,
        navDescriptionKey: page.navDescriptionKey,
        sectionTitleKey: page.sectionTitleKey,
        sectionDescriptionKey: page.sectionDescriptionKey,
        sectionPath: page.sectionPath,
        navIcon: page.navIcon,
        permissionCode: page.permissionCode,
        requiresAuth: true,
      },
    })),
  };
}

/**
 * 兼容旧模式：从本地 discovered 模块构建动态路由。
 */
export function buildDynamicRoutes(
  layoutComponent: NonNullable<RouteRecordRaw["component"]> = AppLayout,
): RouteRecordRaw[] {
  loadDiscoveredPluginRoutes();
  const componentMap = buildComponentMap();
  return _registry.map((plugin) => pluginConfigToRoute(plugin, componentMap, layoutComponent));
}

/**
 * 从后端拉取插件页面元数据，与本地组件映射合并后注册到 router。
 *
 * 调用多次只会追加尚未注册的路由（幂等）。
 */
export async function loadDynamicPluginRoutesFromBackend(
  router: Router,
  layoutComponent: NonNullable<RouteRecordRaw["component"]> = AppLayout,
): Promise<void> {
  const configs = await fetchPluginRouteConfigs();
  const componentMap = buildComponentMap();

  for (const config of configs) {
    // 若已存在同名插件路由，先移除（支持重新加载）
    const existing = router.getRoutes().find((r) => r.path === config.rootPath && r.meta?.plugin === config.plugin);
    if (existing) {
      router.removeRoute(existing.name as string);
    }
    router.addRoute(pluginConfigToRoute(config, componentMap, layoutComponent));
  }
}
