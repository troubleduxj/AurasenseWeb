import type { SystemMenuNode } from "@/api/system/access";
import { getRegisteredPlugins, type PluginPageDefinition, type PluginRouteConfig } from "@/router/dynamic";

export interface ResolvedSystemMenuMeta {
  sectionTitle?: string;
  sectionDescription?: string;
  itemTitle?: string;
  itemDescription?: string;
  navIcon?: string | null;
}

type Translate = (key: string, ...args: unknown[]) => string;

const ROOT_MENU_I18N_MAP: Record<
  string,
  {
    titleKey: string;
    descriptionKey?: string;
  }
> = {
  home: {
    titleKey: "home.section.title",
    descriptionKey: "home.section.description",
  },
  dashboard: {
    titleKey: "dashboard.section.title",
    descriptionKey: "dashboard.section.description",
  },
  monitor: {
    titleKey: "home.modules.monitor",
    descriptionKey: "monitor.sections.monitoring.description",
  },
  system: {
    titleKey: "system.section.title",
    descriptionKey: "system.section.description",
  },
  platform: {
    titleKey: "platform.section.title",
    descriptionKey: "platform.section.description",
  },
};

function normalizePath(path?: string | null): string | null {
  if (!path) return null;
  return path.startsWith("/") ? path : `/${path}`;
}

function normalizeSectionPath(path?: string | null): string | null {
  const normalized = normalizePath(path);
  if (!normalized) return null;
  return normalized.replace(/\/+$/, "") || "/";
}

function buildPluginIndexes(plugins: ReadonlyArray<Readonly<PluginRouteConfig>>) {
  const pageByPath = new Map<string, PluginPageDefinition>();
  const pageByPermission = new Map<string, PluginPageDefinition>();
  const sectionByPath = new Map<string, { titleKey: string; descriptionKey: string }>();

  for (const plugin of plugins) {
    for (const page of plugin.pages) {
      const fullPath = normalizePath(`${plugin.rootPath}/${page.path}`.replace(/\/+/g, "/"));
      if (fullPath) {
        pageByPath.set(fullPath, page);
      }

      if (page.permissionCode) {
        pageByPermission.set(page.permissionCode, page);
      }

      const sectionPath = normalizeSectionPath(page.sectionPath);
      if (sectionPath && !sectionByPath.has(sectionPath)) {
        sectionByPath.set(sectionPath, {
          titleKey: page.sectionTitleKey,
          descriptionKey: page.sectionDescriptionKey,
        });
      }
    }
  }

  return { pageByPath, pageByPermission, sectionByPath };
}

function resolvePageDefinition(
  menu: Pick<SystemMenuNode, "path" | "permission_code">,
  indexes: ReturnType<typeof buildPluginIndexes>,
): PluginPageDefinition | null {
  const normalizedPath = normalizePath(menu.path);
  if (normalizedPath && indexes.pageByPath.has(normalizedPath)) {
    return indexes.pageByPath.get(normalizedPath) ?? null;
  }

  if (menu.permission_code && indexes.pageByPermission.has(menu.permission_code)) {
    return indexes.pageByPermission.get(menu.permission_code) ?? null;
  }

  return null;
}

export function resolveSystemMenuMeta(
  menu: Pick<SystemMenuNode, "path" | "permission_code" | "title" | "description" | "icon" | "children">,
  t: Translate,
): ResolvedSystemMenuMeta {
  const plugins = getRegisteredPlugins();
  const indexes = buildPluginIndexes(plugins);
  const rootPath = normalizePath(menu.path)?.split("/").filter(Boolean)[0];
  const rootMapping = rootPath ? ROOT_MENU_I18N_MAP[rootPath] : undefined;

  if (rootMapping && menu.children?.length) {
    return {
      sectionTitle: t(rootMapping.titleKey),
      sectionDescription: rootMapping.descriptionKey ? t(rootMapping.descriptionKey) : menu.description ?? "",
      itemTitle: menu.title,
      itemDescription: menu.description ?? "",
      navIcon: menu.icon,
    };
  }

  const page = resolvePageDefinition(menu, indexes);

  if (page) {
    const sectionPath = normalizeSectionPath(page.sectionPath);
    const section = sectionPath ? indexes.sectionByPath.get(sectionPath) : undefined;

    return {
      sectionTitle: section ? t(section.titleKey) : undefined,
      sectionDescription: section ? t(section.descriptionKey) : undefined,
      itemTitle: t(page.navTitleKey),
      itemDescription: t(page.navDescriptionKey),
      navIcon: page.navIcon ?? menu.icon,
    };
  }

  const sectionPath = normalizeSectionPath(menu.path);
  const section = sectionPath ? indexes.sectionByPath.get(sectionPath) : undefined;

  return {
    sectionTitle: rootMapping ? t(rootMapping.titleKey) : section ? t(section.titleKey) : menu.title,
    sectionDescription: rootMapping?.descriptionKey
      ? t(rootMapping.descriptionKey)
      : section
        ? t(section.descriptionKey)
        : menu.description ?? "",
    itemTitle: menu.title,
    itemDescription: menu.description ?? "",
    navIcon: menu.icon,
  };
}
