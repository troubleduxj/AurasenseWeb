/**
 * 动态页面路由守卫
 * 专门处理通过页面设计器发布的动态页面的路由守卫逻辑
 */

import { dynamicPageRouteManager } from "@/router/dynamic-page-routes";
import { getPageConfig } from "@/api/v2/page-config";

/**
 * 动态页面路由前缀
 */
const DYNAMIC_PAGE_PREFIXES = ["/custom/", "/dynamic-page"];

/**
 * 检查路由是否为动态页面路由
 * @param {Object} route 路由对象
 * @returns {boolean}
 */
export function isDynamicPageRoute(route) {
  // 1. 检查路由 meta 中的 isDynamicPage 标记
  if (route.meta?.isDynamicPage) {
    return true;
  }
  
  // 2. 检查路由路径是否匹配动态页面前缀
  const path = route.path;
  return DYNAMIC_PAGE_PREFIXES.some(prefix => path.startsWith(prefix));
}

/**
 * 获取动态页面ID
 * @param {Object} route 路由对象
 * @returns {number|null}
 */
export function getDynamicPageId(route) {
  // 优先从 meta 获取
  if (route.meta?.pageId) {
    return parseInt(route.meta.pageId, 10);
  }
  
  // 从查询参数获取
  if (route.query?.pageId) {
    return parseInt(route.query.pageId, 10);
  }
  
  return null;
}

/**
 * 获取动态页面编码
 * @param {Object} route 路由对象
 * @returns {string|null}
 */
export function getDynamicPageCode(route) {
  // 优先从 meta 获取
  if (route.meta?.pageCode) {
    return route.meta.pageCode;
  }
  
  // 从路由参数获取
  if (route.params?.pageCode) {
    return route.params.pageCode;
  }
  
  // 从查询参数获取
  if (route.query?.pageCode) {
    return route.query.pageCode;
  }
  
  return null;
}

/**
 * 确保动态页面路由已加载
 * @param {Object} route 路由对象
 * @returns {Promise<{success: boolean, page: Object|null}>}
 */
export async function ensureDynamicPageRouteLoaded(route) {
  const pageId = getDynamicPageId(route);
  
  if (!pageId) {
    return { success: true, page: null };
  }

  // 检查路由是否已加载
  if (dynamicPageRouteManager.isPageRouteLoaded(pageId)) {
    return { success: true, page: null };
  }

  try {
    // 尝试加载页面路由
    const res = await getPageConfig(pageId);
    
    if (res.code === 200 && res.data) {
      const page = res.data;
      
      if (page.is_published) {
        await dynamicPageRouteManager.registerPageRoute(page);
        return { success: true, page };
      } else {
        console.warn(`Dynamic page ${pageId} is not published`);
        return { success: false, page };
      }
    }
    
    return { success: false, page: null };
  } catch (error) {
    console.error(`Failed to load dynamic page route for page ${pageId}:`, error);
    return { success: false, page: null };
  }
}

/**
 * 检查动态页面权限
 * @param {Object} route 路由对象
 * @param {Object} page 页面配置对象（可选）
 * @param {Object} permissionStore 权限Store
 * @param {Object} userStore 用户Store
 * @returns {Promise<boolean>}
 */
export async function checkDynamicPagePermission(route, page, permissionStore, userStore) {
  // 超级用户拥有所有权限
  if (userStore.isSuperUser) {
    return true;
  }

  // 如果没有传入页面配置，尝试获取
  let pageConfig = page;
  if (!pageConfig) {
    const pageId = getDynamicPageId(route);
    
    if (!pageId) {
      // 如果没有页面ID，检查路由是否已注册
      // 已注册的动态页面路由说明用户有权限访问
      return true;
    }

    try {
      const res = await getPageConfig(pageId);
      if (res.code === 200 && res.data) {
        pageConfig = res.data;
      }
    } catch (error) {
      console.error(`Failed to get page config for permission check:`, error);
      return true; // 出错时默认允许访问
    }
  }

  if (!pageConfig) {
    return true;
  }

  // 检查页面是否已发布
  if (!pageConfig.is_published) {
    console.warn(`Dynamic page ${pageConfig.id} is not published`);
    return false;
  }

  // 检查页面权限配置
  const pagePermissions = pageConfig.permission_code;
  
  if (!pagePermissions) {
    // 没有配置权限的页面允许所有登录用户访问
    return true;
  }

  // 使用权限Store检查权限
  const permissions = Array.isArray(pagePermissions) 
    ? pagePermissions 
    : [pagePermissions];
  
  return permissionStore.hasPermission(permissions, "any");
}

/**
 * 创建动态页面路由守卫
 * 可以单独使用或与权限守卫配合使用
 */
export function createDynamicPageGuard(router) {
  router.beforeEach(async (to, from, next) => {
    // 只处理动态页面路由
    if (!isDynamicPageRoute(to)) {
      next();
      return;
    }

    console.log("=== 动态页面路由守卫 ===", {
      to: to.path,
      pageId: getDynamicPageId(to),
      pageCode: getDynamicPageCode(to),
    });

    // 确保动态页面路由已加载
    const { success, page } = await ensureDynamicPageRouteLoaded(to);
    
    if (!success) {
      console.log("动态页面路由加载失败，重定向到404");
      next("/404");
      return;
    }

    // 权限检查由 permission-guard 处理
    next();
  });
}

/**
 * 动态页面守卫配置
 */
export const DynamicPageGuardConfig = {
  // 动态页面路由前缀
  prefixes: DYNAMIC_PAGE_PREFIXES,

  // 添加动态页面路由前缀
  addPrefix(prefix) {
    if (!DYNAMIC_PAGE_PREFIXES.includes(prefix)) {
      DYNAMIC_PAGE_PREFIXES.push(prefix);
    }
  },

  // 移除动态页面路由前缀
  removePrefix(prefix) {
    const index = DYNAMIC_PAGE_PREFIXES.indexOf(prefix);
    if (index > -1) {
      DYNAMIC_PAGE_PREFIXES.splice(index, 1);
    }
  },
};

export default createDynamicPageGuard;
