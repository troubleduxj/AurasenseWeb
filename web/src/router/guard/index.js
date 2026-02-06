import { createPageLoadingGuard } from "./page-loading-guard";
import { createPageTitleGuard } from "./page-title-guard";
import { createAuthGuard } from "./auth-guard";
import { createPermissionGuard } from "./permission-guard";
import { createDynamicPageGuard } from "./dynamic-page-guard";

export function setupRouterGuard(router) {
  createPageLoadingGuard(router);
  createAuthGuard(router);
  createDynamicPageGuard(router); // 动态页面守卫在权限守卫之前，确保路由已加载
  createPermissionGuard(router);
  createPageTitleGuard(router);
}

// 导出各个守卫以便单独使用
export { createPageLoadingGuard } from "./page-loading-guard";
export { createPageTitleGuard } from "./page-title-guard";
export { createAuthGuard } from "./auth-guard";
export { createPermissionGuard, PermissionGuardConfig } from "./permission-guard";
export { 
  createDynamicPageGuard, 
  DynamicPageGuardConfig,
  isDynamicPageRoute,
  getDynamicPageId,
  getDynamicPageCode,
  ensureDynamicPageRouteLoaded,
  checkDynamicPagePermission
} from "./dynamic-page-guard";
