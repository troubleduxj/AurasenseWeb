import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { useAccessStore } from "@/store/access";
import type { SystemMenuNode } from "@/api/system/access";
import { resolveSystemMenuMeta } from "@/features/system/navigationResolver";

export interface NavSection {
  key: string;
  title: string;
  description: string;
  items: NavItem[];
}

export interface NavItem {
  key: string;
  title: string;
  description: string;
  path: string;
  icon?: string;
  permissionCode?: string | null;
}

/**
 * 路径到图标映射（兜底策略）
 */
function resolveIconFromPath(path: string): string {
  if (path.includes("/dashboard")) return "dashboard";
  if (path.includes("/realtime")) return "pulse";
  if (path.includes("/history")) return "history";
  if (path.includes("/device/list")) return "device";
  if (path.includes("/device/type")) return "layers";
  if (path.includes("/device/field")) return "field";
  if (path.includes("/datasource")) return "database";
  if (path.includes("/alarm/monitoring") || path.includes("/alarm/records")) return "alarm";
  if (path.includes("/alarm/rules")) return "rule";
  if (path.includes("/statistics")) return "chart";
  if (path.includes("/user")) return "users";
  if (path.includes("/role") || path.includes("/permission")) return "key";
  if (path.includes("/menu")) return "menu";
  if (path.includes("/dict")) return "book";
  if (path.includes("/config")) return "settings";
  if (path.includes("/session")) return "session";
  if (path.includes("/workflow")) return "rule";
  if (path.includes("/audit-log")) return "audit";
  if (path.includes("/dept")) return "org";
  return "settings";
}

/**
 * 从后端菜单构建导航区块
 */
function buildSectionsFromMenus(menus: SystemMenuNode[], t: (key: string) => string): NavSection[] {
  const sections: NavSection[] = [];

  for (const menu of menus) {
    const resolvedMenu = resolveSystemMenuMeta(menu, t);

    // 只处理有子项的菜单作为分组
    if (menu.children?.length > 0) {
      const items = menu.children
        .filter((child) => child.path && !child.path.startsWith("http"))
        .map((child) => {
          const resolvedChild = resolveSystemMenuMeta(child, t);
          return {
            key: child.code || child.id,
            title: resolvedChild.itemTitle || child.title,
            description: resolvedChild.itemDescription || child.description || "",
            path: child.path!,
            icon: resolvedChild.navIcon || resolveIconFromPath(child.path || ""),
            permissionCode: child.permission_code,
          };
        });

      if (items.length > 0) {
        sections.push({
          key: menu.code || menu.id,
          title: resolvedMenu.sectionTitle || menu.title,
          description: resolvedMenu.sectionDescription || menu.description || "",
          items,
        });
      }
    } else if (menu.path && !menu.path.startsWith("http")) {
      // 单层菜单（如 dashboard）
      sections.push({
        key: menu.code || menu.id,
        title: resolvedMenu.itemTitle || resolvedMenu.sectionTitle || menu.title,
        description: resolvedMenu.itemDescription || resolvedMenu.sectionDescription || menu.description || "",
        items: [
          {
            key: menu.code || menu.id,
            title: resolvedMenu.itemTitle || menu.title,
            description: resolvedMenu.itemDescription || menu.description || "",
            path: menu.path,
            icon: resolvedMenu.navIcon || resolveIconFromPath(menu.path),
            permissionCode: menu.permission_code,
          },
        ],
      });
    }
  }

  return sections;
}

/**
 * 使用动态导航数据
 *
 * 优先使用后端返回的菜单数据，菜单为空时使用本地回退配置
 */
export function useDynamicNavigation() {
  const accessStore = useAccessStore();
  const { t } = useI18n();

  const sections = computed<NavSection[]>(() => {
    // 优先使用后端菜单数据
    if (accessStore.menus.length > 0) {
      return buildSectionsFromMenus(accessStore.menus, t);
    }

    return [];
  });

  const hasMenus = computed(() => sections.value.length > 0);

  return {
    sections,
    hasMenus,
  };
}
