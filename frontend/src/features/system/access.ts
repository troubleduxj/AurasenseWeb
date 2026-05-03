import { pinia } from "@/store";
import { useAccessStore } from "@/store/access";
import { getRegisteredPlugins } from "@/router/dynamic";

/**
 * 从动态路由注册表生成路径-权限映射。
 * 优先顺序：按插件注册顺序，每个插件内部按页面定义顺序。
 */
function generatePrioritizedPaths(): Array<{ path: string; permissionCode: string }> {
  const plugins = getRegisteredPlugins();
  const paths: Array<{ path: string; permissionCode: string }> = [];

  for (const plugin of plugins) {
    for (const page of plugin.pages) {
      paths.push({
        path: `${plugin.rootPath}/${page.path}`,
        permissionCode: page.permissionCode,
      });
    }
  }

  return paths;
}

/**
 * 从后端菜单生成路径-权限映射（备用方案）。
 */
function generatePathsFromMenus(
  menus: ReturnType<typeof useAccessStore>["menus"],
): Array<{ path: string; permissionCode: string }> {
  const paths: Array<{ path: string; permissionCode: string }> = [];

  function traverse(menuList: typeof menus) {
    for (const menu of menuList) {
      if (menu.path && menu.permission_code) {
        paths.push({
          path: menu.path,
          permissionCode: menu.permission_code,
        });
      }
      if (menu.children?.length) {
        traverse(menu.children);
      }
    }
  }

  traverse(menus);
  return paths;
}

export function hasPermission(permissionCode: string | null | undefined): boolean {
  if (!permissionCode) {
    return true;
  }

  const accessStore = useAccessStore(pinia);
  return accessStore.hasPermission(permissionCode);
}

export function hasAnyPermission(permissionCodes: Array<string | null | undefined>): boolean {
  return permissionCodes.some((permissionCode) => hasPermission(permissionCode));
}

function flattenMenuPaths(
  menus: ReturnType<typeof useAccessStore>["menus"],
  collector: string[] = [],
): string[] {
  for (const menu of menus) {
    if (menu.path) {
      collector.push(menu.path);
    }

    if (menu.children.length > 0) {
      flattenMenuPaths(menu.children, collector);
    }
  }

  return collector;
}

/**
 * 解析用户第一个可访问的路径。
 * 优先级：
 * 1. 动态路由注册表中用户有权限的第一个页面
 * 2. 后端返回的菜单中第一个有权限的路径
 * 3. "/login"（无权限时）
 */
export function resolveFirstAccessiblePath(): string {
  const accessStore = useAccessStore(pinia);

  // 0. 优先跳转到首页（最高优先级默认入口）
  if (hasPermission("home:dashboard:view")) {
    return "/home";
  }

  // 0.5. 首页不可访问时，优先进入新的系统看板中心
  if (hasPermission("monitor:dashboard:view")) {
    return "/dashboard/system";
  }

  // 1. 从动态路由注册表获取路径（支持新插件系统）
  const dynamicPaths = generatePrioritizedPaths();
  const dynamicMatch = dynamicPaths.find((item) => hasPermission(item.permissionCode));
  if (dynamicMatch) {
    return dynamicMatch.path;
  }

  // 2. 从后端菜单获取路径（兼容旧系统）
  const menuPaths = generatePathsFromMenus(accessStore.menus);
  const menuMatch = menuPaths.find((item) => hasPermission(item.permissionCode));
  if (menuMatch) {
    return menuMatch.path;
  }

  // 3. 从菜单路径中找任意可访问路径（无权限校验，兜底）
  const allPaths = flattenMenuPaths(accessStore.menus).filter((path) => path.startsWith("/"));
  if (allPaths.length > 0) {
    return allPaths[0];
  }

  return "/login";
}
