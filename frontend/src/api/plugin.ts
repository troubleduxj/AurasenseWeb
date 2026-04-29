import { getJson } from "./http";
import type { PluginRouteConfig, PluginPageDefinition } from "@/router/dynamic";

function _placeholderComponent(): Promise<unknown> {
  return import("@/views/placeholder/index.vue");
}

/**
 * 从后端获取插件路由配置。
 */
export async function fetchPluginRouteConfigs(): Promise<PluginRouteConfig[]> {
  const res = await getJson<{ plugin: string; root_path: string; pages: unknown[] }[]>(
    "/api/v1/system/plugins/routes",
  );
  return res.map(normalizeBackendPluginConfig).filter((c): c is PluginRouteConfig => c !== null);
}

/**
 * 将后端返回的菜单/路由数据转换为前端 PluginRouteConfig。
 *
 * 后端数据结构（预期）：
 * {
 *   plugin: "monitor",
 *   root_path: "/monitor",
 *   pages: [
 *     { path: "dashboard", name: "MonitorDashboard", title_key: "...", ... }
 *   ]
 * }
 */
export function normalizeBackendPluginConfig(raw: unknown): PluginRouteConfig | null {
  if (!raw || typeof raw !== "object") return null;

  const r = raw as Record<string, unknown>;
  const plugin = String(r.plugin || "");
  const rootPath = String(r.root_path || "");
  const pagesRaw = Array.isArray(r.pages) ? r.pages : [];

  if (!plugin || !rootPath) return null;

  const mapped = pagesRaw.map((p: unknown) => {
    if (!p || typeof p !== "object") return null;
    const item = p as Record<string, unknown>;
    const path = String(item.path || "");
    const name = String(item.name || "");
    const titleKey = String(item.title_key || "");
    const navTitleKey = String(item.nav_title_key || titleKey);
    const navDescriptionKey = String(item.nav_description_key || "");
    const pageCode = String(item.page_code || "");
    const permissionCode = String(item.permission_code || "");
    const sectionTitleKey = String(item.section_title_key || "");
    const sectionDescriptionKey = String(item.section_description_key || "");
    const sectionPath = String(item.section_path || rootPath);

    if (!path || !name) return null;

    return {
      path,
      name,
      titleKey,
      navTitleKey,
      navDescriptionKey,
      pageCode,
      permissionCode,
      component: _placeholderComponent,
      sectionTitleKey,
      sectionDescriptionKey,
      sectionPath,
    };
  });
  const pages: PluginPageDefinition[] = mapped.filter((p): p is Exclude<typeof p, null> => p !== null);

  return { plugin, rootPath, pages };
}
