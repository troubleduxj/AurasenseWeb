/**
 * 动态路由管理器
 * 负责根据用户权限动态生成和管理路由
 */

import { useUserStore } from "@/store/modules/user";
import { useEnhancedPermissionStore } from "@/store/modules/permission";
import { getToken, isNullOrWhitespace } from "@/utils";
import {
  basicRoutes,
  asyncRoutes,
  NOT_FOUND_ROUTE,
  EMPTY_ROUTE,
} from "./routes";
import { buildDynamicRoutes } from "./route-builder";

const isDev = import.meta.env.MODE === "development";

/**
 * 动态路由管理器类
 */
class DynamicRouteManager {
  constructor() {
    this.isInitialized = false;
    this.isInitializing = false;
    this.loadedRoutes = new Set();
    this.routeUpdateCallbacks = [];
    this.router = null;
    this.bootstrapPromise = null;
  }

  /**
   * 设置路由器实例
   */
  setRouter(router) {
    this.router = router;
  }

  /**
   * 初始化动态路由系统
   */
  async initialize() {
    if (this.isInitialized) {
      if (isDev) {
        console.log("动态路由系统已初始化");
      }
      return;
    }

    if (this.bootstrapPromise) {
      if (isDev) {
        console.log("动态路由系统初始化进行中，复用现有Promise");
      }
      return await this.bootstrapPromise;
    }

    if (isDev) {
      console.log("初始化动态路由系统...");
    }

    this.isInitializing = true;
    this.bootstrapPromise = (async () => {
      try {
        const initialized = await this.loadDynamicRoutes();
        this.isInitialized = initialized === true;
        console.log(
          this.isInitialized
            ? "动态路由系统初始化完成"
            : "动态路由系统未完成初始化，等待登录后再次触发"
        );
      } catch (error) {
        console.error("动态路由系统初始化失败:", error);
        throw error;
      } finally {
        this.isInitializing = false;
        this.bootstrapPromise = null;
      }
    })();

    return await this.bootstrapPromise;
  }

  /**
   * 执行登录后的统一权限初始化
   */
  async bootstrapPermissions() {
    const userStore = useUserStore();
    const permissionStore = useEnhancedPermissionStore();
    const token = getToken();

    if (userStore.isLoggingOut) {
      if (isDev) {
        console.log("正在登出，跳过权限初始化");
      }
      return { routes: [], apis: [] };
    }

    if (isNullOrWhitespace(token)) {
      if (isDev) {
        console.log("无token，跳过权限初始化");
      }
      return { routes: [], apis: [] };
    }

    if (!userStore.userId) {
      await userStore.getUserInfo();
    }

    const userMenus = await permissionStore.getUserMenus();
    const accessRoutes = buildDynamicRoutes(userMenus);
    const accessApis = await permissionStore.getAccessApis();

    return {
      routes: accessRoutes || [],
      apis: accessApis || [],
    };
  }

  /**
   * 加载动态路由
   */
  async loadDynamicRoutes() {
    const userStore = useUserStore();
    const token = getToken();

    // 检查是否正在登出
    if (userStore.isLoggingOut) {
      if (isDev) {
        console.log("正在登出，跳过动态路由加载");
      }
      return false;
    }

    // 检查token
    if (isNullOrWhitespace(token)) {
      if (isDev) {
        console.log("无token，跳过动态路由加载");
      }
      this.addEmptyRoute();
      return false;
    }

    console.log("开始加载动态路由...");

    try {
      const { routes: accessRoutes } = await this.bootstrapPermissions();
      console.log("生成的权限路由数量:", accessRoutes.length);

      // 添加权限路由到路由器
      this.addAccessRoutes(accessRoutes);

      // 添加静态异步路由
      this.addAsyncRoutes();

      // 添加404路由
      this.addNotFoundRoute();

      // 移除空路由
      this.removeEmptyRoute();

      // 触发路由更新回调
      this.triggerRouteUpdateCallbacks();

      console.log("动态路由加载完成");
      return true;
    } catch (error) {
      console.error("加载动态路由失败:", error);
      throw error;
    }
  }

  /**
   * 添加权限路由
   */
  addAccessRoutes(routes) {
    const routeList = Array.isArray(routes) ? routes : [];
    console.log("📋 开始添加权限路由，共", routeList.length, "个");
    
    // 同步到 PermissionStore，确保侧边菜单能正确显示
    const permissionStore = useEnhancedPermissionStore();
    permissionStore.accessRoutes = routeList;
    
    routeList.forEach((route, index) => {
      try {
        if (!route || typeof route !== "object") {
          console.warn(`📋 [${index + 1}/${routeList.length}] 跳过无效路由项`, route);
          return;
        }
        console.log(
          `📋 [${index + 1}/${routeList.length}] 处理路由:`,
          route.name,
          route.path
        );
        const valid = this.validateAndFixRoute(route, `access_${index}`);
        if (!valid) {
          console.warn(`📋 [${index + 1}/${routeList.length}] 跳过无效路由`, route);
          return;
        }

        if (!this.router.hasRoute(route.name)) {
          this.router.addRoute(route);
          this.loadedRoutes.add(route.name);
          console.log("✅ 添加权限路由:", route.name, route.path);
        } else {
          console.log("⚠️ 路由已存在，跳过:", route.name, route.path);
        }
      } catch (error) {
        console.error(`❌ 添加权限路由失败 ${route?.name || `access_${index}`}:`, error);
      }
    });
    console.log("📋 权限路由添加完成");
  }

  /**
   * 添加静态异步路由
   */
  addAsyncRoutes() {
    asyncRoutes.forEach((route, index) => {
      try {
        if (!route || typeof route !== "object") {
          console.warn("跳过无效异步路由项:", route);
          return;
        }
        const valid = this.validateAndFixRoute(route, `async_${index}`);
        if (!valid) {
          console.warn("跳过无效异步路由:", route);
          return;
        }

        if (!this.router.hasRoute(route.name)) {
          this.router.addRoute(route);
          this.loadedRoutes.add(route.name);
          console.log("添加异步路由:", route.name, route.path);
        }
      } catch (error) {
        console.error(`添加异步路由失败 ${route?.name || `async_${index}`}:`, error);
      }
    });
  }

  /**
   * 验证和修复路由配置
   */
  validateAndFixRoute(route, fallbackName = "UnnamedRoute") {
    if (!route || typeof route !== "object") {
      return false;
    }

    if (typeof route.path !== "string") {
      route.path = "";
    }

    // 验证父路由路径格式
    if (route.path && !route.path.startsWith("/")) {
      console.warn(
        `父路由路径应以'/'开头: "${route.path}" -> "/${route.path}"`
      );
      route.path = `/${route.path}`;
    }

    // 验证子路由路径格式
    if (Array.isArray(route.children) && route.children.length > 0) {
      route.children = route.children.filter((child) => child && typeof child === "object");
      route.children.forEach((child) => {
        if (typeof child.path !== "string") {
          child.path = "";
        }
        if (child.path && child.path.startsWith("/") && child.path !== "/") {
          console.warn(
            `子路由路径应为相对路径: "${child.path}" -> "${child.path.substring(
              1
            )}"`
          );
          child.path = child.path.substring(1);
        }
      });
    }

    // 确保路由有名称
    if (!route.name) {
      console.warn("路由缺少名称:", route.path);
      if (!route.path) {
        route.path = `/${fallbackName}`;
      }
      route.name =
        route.path.replace(/\//g, "_").replace(/^_/, "") || fallbackName;
    }
    return true;
  }

  /**
   * 添加404路由
   */
  addNotFoundRoute() {
    if (!this.router.hasRoute(NOT_FOUND_ROUTE.name)) {
      this.router.addRoute(NOT_FOUND_ROUTE);
      console.log("添加404路由");
    }
  }

  /**
   * 添加空路由
   */
  addEmptyRoute() {
    if (!this.router.hasRoute(EMPTY_ROUTE.name)) {
      this.router.addRoute(EMPTY_ROUTE);
      console.log("添加空路由");
    }
  }

  /**
   * 移除空路由
   */
  removeEmptyRoute() {
    if (this.router.hasRoute(EMPTY_ROUTE.name)) {
      this.router.removeRoute(EMPTY_ROUTE.name);
      console.log("移除空路由");
    }
  }

  /**
   * 重置动态路由
   */
  resetDynamicRoutes() {
    console.log("重置动态路由...");

    // 获取基础路由名称
    const basicRouteNames = this.getRouteNames(basicRoutes);

    // 移除所有动态添加的路由
    this.router.getRoutes().forEach((route) => {
      if (route.name && !basicRouteNames.includes(route.name)) {
        this.router.removeRoute(route.name);
        console.log("移除动态路由:", route.name);
      }
    });

    // 清空已加载路由记录
    this.loadedRoutes.clear();
    this.isInitialized = false;

    // 清空 PermissionStore 中的 accessRoutes
    const permissionStore = useEnhancedPermissionStore();
    permissionStore.accessRoutes = [];

    console.log("动态路由重置完成");
  }

  /**
   * 刷新动态路由
   */
  async refreshDynamicRoutes() {
    console.log("刷新动态路由...");

    try {
      if (this.bootstrapPromise) {
        console.log("动态路由刷新前等待现有初始化完成...");
        await this.bootstrapPromise;
      }

      // 重置路由
      this.resetDynamicRoutes();

      // 重新加载路由
      const initialized = await this.loadDynamicRoutes();
      this.isInitialized = initialized === true;

      console.log("动态路由刷新完成");
    } catch (error) {
      console.error("刷新动态路由失败:", error);
      throw error;
    }
  }

  /**
   * 获取路由名称列表
   */
  getRouteNames(routes) {
    const names = [];

    const extractNames = (routeList) => {
      routeList.forEach((route) => {
        if (route.name) {
          names.push(route.name);
        }
        if (route.children && route.children.length > 0) {
          extractNames(route.children);
        }
      });
    };

    extractNames(routes);
    return names;
  }

  /**
   * 检查路由是否已加载
   */
  isRouteLoaded(routeName) {
    return this.loadedRoutes.has(routeName);
  }

  /**
   * 获取所有已加载的路由
   */
  getLoadedRoutes() {
    return Array.from(this.loadedRoutes);
  }

  /**
   * 添加路由更新回调
   */
  onRouteUpdate(callback) {
    if (typeof callback === "function") {
      this.routeUpdateCallbacks.push(callback);
    }
  }

  /**
   * 移除路由更新回调
   */
  offRouteUpdate(callback) {
    const index = this.routeUpdateCallbacks.indexOf(callback);
    if (index > -1) {
      this.routeUpdateCallbacks.splice(index, 1);
    }
  }

  /**
   * 触发路由更新回调
   */
  triggerRouteUpdateCallbacks() {
    this.routeUpdateCallbacks.forEach((callback) => {
      try {
        callback(this.getLoadedRoutes());
      } catch (error) {
        console.error("路由更新回调执行失败:", error);
      }
    });
  }

  /**
   * 获取当前路由统计信息
   */
  getRouteStats() {
    const allRoutes = this.router.getRoutes();
    const basicRouteNames = this.getRouteNames(basicRoutes);

    return {
      total: allRoutes.length,
      basic: basicRouteNames.length,
      dynamic: this.loadedRoutes.size,
      isInitialized: this.isInitialized,
      loadedRoutes: this.getLoadedRoutes(),
    };
  }
}

// 创建单例实例
export const dynamicRouteManager = new DynamicRouteManager();

/**
 * 初始化动态路由系统
 */
export async function initializeDynamicRoutes() {
  return await dynamicRouteManager.initialize();
}

/**
 * 重置动态路由
 */
export function resetDynamicRoutes() {
  return dynamicRouteManager.resetDynamicRoutes();
}

/**
 * 刷新动态路由
 */
export async function refreshDynamicRoutes() {
  return await dynamicRouteManager.refreshDynamicRoutes();
}

/**
 * 获取路由统计信息
 */
export function getRouteStats() {
  return dynamicRouteManager.getRouteStats();
}

export default dynamicRouteManager;
