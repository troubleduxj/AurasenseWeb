import {
  createRouter,
  createWebHistory,
  createWebHashHistory,
} from "vue-router";
import {
  basicRoutes,
  asyncRoutes,
} from "./routes";
import { setupRouterGuard } from "./guard";
import { useUserStore } from "@/store";
import { smartPreloader } from "./lazy-routes";
import { performanceMonitor } from "@/utils/performance";
import { dynamicRouteManager, initializeDynamicRoutes } from "./dynamic-routes";

const isHash = import.meta.env.VITE_USE_HASH === "true";
export const router = createRouter({
  history: isHash ? createWebHashHistory("/") : createWebHistory("/"),
  routes: basicRoutes,
  scrollBehavior: () => ({ left: 0, top: 0 }),
});

// 添加路由性能监控
router.beforeEach((to, from, next) => {
  // 记录路由访问
  if (to.path !== from.path) {
    smartPreloader.recordAccess(to.path);
    performanceMonitor.mark(`route-${to.name || to.path}`);
  }
  next();
});

router.afterEach((to, from) => {
  // 测量路由切换时间
  if (to.path !== from.path) {
    performanceMonitor.measure(`route-${to.name || to.path}`);

    // 预加载相关路由
    smartPreloader.preloadRelatedRoutes(to.path);
  }
});

export async function setupRouter(app) {
  console.log("🛣️ 开始设置路由系统...");

  try {
    console.log("🔧 设置动态路由管理器的router实例...");
    dynamicRouteManager.setRouter(router);
    console.log("✅ 动态路由管理器router实例设置完成");

    console.log("🚀 初始化动态路由管理器...");
    await initializeDynamicRoutes();
    console.log("✅ 动态路由管理器初始化成功");

    console.log("🛡️ 设置路由守卫...");
    setupRouterGuard(router);
    console.log("✅ 路由守卫设置完成");

    console.log("📱 注册路由到应用...");
    app.use(router);
    console.log("✅ 路由注册完成");
  } catch (error) {
    console.error("❌ 路由系统设置失败:", error);
    console.error("错误堆栈:", error.stack);
    throw error;
  }
}

export async function resetRouter() {
  // 使用动态路由管理器重置路由
  dynamicRouteManager.resetDynamicRoutes();
}

export async function refreshRouter() {
  // 刷新动态路由
  await dynamicRouteManager.refreshDynamicRoutes();
}

export async function addDynamicRoutes() {
  performanceMonitor.mark("dynamic-routes");

  try {
    await initializeDynamicRoutes();
    performanceMonitor.measure("dynamic-routes");
  } catch (error) {
    console.error("addDynamicRoutes error:", error);
    console.error("addDynamicRoutes error stack:", error.stack);
    const userStore = useUserStore();
    await userStore.logout();
  }
}

export function getRouteNames(routes) {
  return routes.map((route) => getRouteName(route)).flat(1);
}

function getRouteName(route) {
  const names = [route.name];
  if (route.children && route.children.length) {
    names.push(...route.children.map((item) => getRouteName(item)).flat(1));
  }
  return names;
}
