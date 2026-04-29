/**
 * 权限路由守卫
 * 实现基于权限的路由访问控制
 */

import { useUserStore } from "@/store/modules/user";
import { useEnhancedPermissionStore } from "@/store/modules/permission";
import { getToken, isNullOrWhitespace } from "@/utils";
import { dynamicRouteManager } from "@/router/dynamic-routes";

const isDev = import.meta.env.MODE === "development";

/**
 * 白名单路由 - 不需要权限检查的路由
 */
const WHITE_LIST = ["/login", "/404", "/403", "/error-page", "/"];

/**
 * 公开路由 - 登录后可以访问但不需要特定权限的路由
 */
const PUBLIC_ROUTES = [
  "/workbench",
  "/profile",
  "/test", // 测试路由也设为公开
];

/**
 * 检查路由是否在白名单中
 */
function isWhiteListRoute(path) {
  return WHITE_LIST.some((route) => {
    if (route === path) return true;
    // 支持通配符匹配
    if (route.endsWith("*")) {
      return path.startsWith(route.slice(0, -1));
    }
    return false;
  });
}

/**
 * 检查路由是否为公开路由
 */
function isPublicRoute(path) {
  return PUBLIC_ROUTES.some((route) => {
    if (route === path) return true;
    // 支持子路由匹配
    return path.startsWith(route + "/");
  });
}

/**
 * 检查路由权限
 */
function checkRoutePermission(route, permissionStore, userStore) {
  // 超级用户拥有所有权限
  if (userStore.isSuperUser) {
    return true;
  }

  // 检查路由元信息中的权限要求
  const routePermissions = route.meta?.permissions;
  if (!routePermissions || routePermissions.length === 0) {
    return true; // 没有权限要求的路由允许访问
  }

  // 使用权限Store检查权限
  return permissionStore.hasPermission(routePermissions, "any");
}

/**
 * 创建权限路由守卫
 */
export function createPermissionGuard(router) {
  router.beforeEach(async (to, from, next) => {
    const token = getToken();
    const userStore = useUserStore();
    const permissionStore = useEnhancedPermissionStore();

    if (!isWhiteListRoute(to.path) || !isNullOrWhitespace(token)) {
      console.log("=== 权限路由守卫 ===", {
        to: to.path,
        from: from.path,
        hasToken: !isNullOrWhitespace(token),
        isLoggingOut: userStore.isLoggingOut,
      });
    }

    // 如果正在登出，允许访问白名单路由
    if (userStore.isLoggingOut) {
      if (isWhiteListRoute(to.path)) {
        next();
        return;
      } else {
        next("/login");
        return;
      }
    }

    // 登录态和登录页跳转由 auth-guard 负责，这里只处理已登录后的权限准入
    if (isWhiteListRoute(to.path)) {
      next();
      return;
    }

    if (isNullOrWhitespace(token)) {
      next();
      return;
    }

    // 公开路由不再承担动态路由初始化职责，直接放行
    if (isPublicRoute(to.path)) {
      next();
      return;
    }

    // 守卫仅负责准入判断；动态路由初始化由路由主链路统一承担
    if (!dynamicRouteManager.isInitialized && isDev) {
      console.warn(
        "受保护路由访问时动态路由系统尚未初始化，当前按现有路由结果继续执行准入判断"
      );
    }

    // 检查路由权限
    const hasPermission = checkRoutePermission(to, permissionStore, userStore);

    console.log("路由权限检查结果:", {
      route: to.path,
      hasPermission,
      isSuperUser: userStore.isSuperUser,
      routePermissions: to.meta?.permissions,
    });

    if (!hasPermission) {
      console.log("权限不足，重定向到403页面");
      next("/403");
      return;
    }

    // 所有检查通过，允许访问
    next();
  });
}

/**
 * 权限路由守卫配置
 */
export const PermissionGuardConfig = {
  // 白名单路由配置
  whiteList: WHITE_LIST,

  // 公开路由配置
  publicRoutes: PUBLIC_ROUTES,

  // 添加白名单路由
  addWhiteListRoute(route) {
    if (!WHITE_LIST.includes(route)) {
      WHITE_LIST.push(route);
    }
  },

  // 添加公开路由
  addPublicRoute(route) {
    if (!PUBLIC_ROUTES.includes(route)) {
      PUBLIC_ROUTES.push(route);
    }
  },

  // 移除白名单路由
  removeWhiteListRoute(route) {
    const index = WHITE_LIST.indexOf(route);
    if (index > -1) {
      WHITE_LIST.splice(index, 1);
    }
  },

  // 移除公开路由
  removePublicRoute(route) {
    const index = PUBLIC_ROUTES.indexOf(route);
    if (index > -1) {
      PUBLIC_ROUTES.splice(index, 1);
    }
  },
};

export default createPermissionGuard;
