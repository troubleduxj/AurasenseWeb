import { createRouter, createWebHistory, type RouteRecordRaw } from "vue-router";

import { resolveFirstAccessiblePath, hasPermission } from "@/features/system/access";
import { buildDynamicRoutes } from "./dynamic";
import { pinia } from "@/store";
import { useAccessStore } from "@/store/access";
import { useAuthStore } from "@/store/auth";

const routes: RouteRecordRaw[] = [
  {
    path: "/",
    redirect: () => resolveFirstAccessiblePath(),
  },
  {
    path: "/login",
    name: "Login",
    component: () => import("@/views/system/login/index.vue"),
    meta: { public: true, requiresAuth: false },
  },
  {
    path: "/login/callback",
    name: "LoginCallback",
    component: () => import("@/views/system/login/callback.vue"),
    meta: { public: true, requiresAuth: false },
  },
  // 动态插件路由从注册表构建
  ...buildDynamicRoutes(),
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0, left: 0 }),
});

router.beforeEach(async (to) => {
  const authStore = useAuthStore(pinia);
  const accessStore = useAccessStore(pinia);
  const isPublicRoute = to.matched.some((record) => record.meta.public === true);
  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth === true);
  const requiredPermissionCode = to.matched
    .map((record) => record.meta.permissionCode)
    .find((permissionCode): permissionCode is string => typeof permissionCode === "string");

  await authStore.initialize();

  if ((to.name === "Login" || to.name === "LoginCallback") && authStore.isAuthenticated) {
    return { path: resolveFirstAccessiblePath(), replace: true };
  }

  if (!isPublicRoute && requiresAuth && !authStore.isAuthenticated) {
    return {
      path: "/login",
      query: {
        redirect: to.fullPath,
      },
      replace: true,
    };
  }

  if (authStore.isAuthenticated && requiredPermissionCode && !hasPermission(requiredPermissionCode)) {
    const fallbackPath = resolveFirstAccessiblePath();

    if (to.path === fallbackPath) {
      return false;
    }

    if (fallbackPath === "/login" && accessStore.permissions.length === 0) {
      await authStore.logout();
      return { path: "/login", replace: true };
    }

    return {
      path: fallbackPath,
      replace: true,
    };
  }

  return true;
});

export default router;
