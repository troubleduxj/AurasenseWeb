/**
 * 权限状态管理 Store 兼容层
 *
 * 说明：
 * 1. 当前项目同时存在旧权限 store 和增强权限 store
 * 2. P0-1 阶段先将旧 store 收口为增强 store 的兼容适配层
 * 3. 这样可以在不一次性替换所有调用点的前提下，统一权限状态源
 * 4. 当前文件不再作为新的权限状态主入口，后续新增逻辑应优先依赖 enhanced-permission-store
 */

import { computed } from 'vue'
import { defineStore } from 'pinia'
import type { RouteRecordRaw } from 'vue-router'

import {
  useEnhancedPermissionStore,
  PermissionType,
  PermissionMode,
} from './enhanced-permission-store'

export { useEnhancedPermissionStore, PermissionType, PermissionMode } from './enhanced-permission-store'

export const usePermissionStore = defineStore('permission', () => {
  const enhancedStore = useEnhancedPermissionStore()

  // 兼容旧 store 的可读写字段
  const accessRoutes = computed<RouteRecordRaw[]>({
    get: () => enhancedStore.accessRoutes,
    set: (value) => {
      enhancedStore.accessRoutes = value
    },
  })

  const accessApis = computed<string[]>({
    get: () => enhancedStore.accessApis,
    set: (value) => {
      enhancedStore.accessApis = Array.isArray(value) ? value : []
    },
  })

  const isLoadingApis = computed<boolean>({
    get: () => enhancedStore.isLoadingApis,
    set: (value) => {
      enhancedStore.isLoadingApis = Boolean(value)
    },
  })

  // 兼容旧 store 的 getters
  const routes = computed<RouteRecordRaw[]>(() => enhancedStore.routes)
  const menus = computed<RouteRecordRaw[]>(() => enhancedStore.menus)
  const apis = computed<string[]>(() => enhancedStore.apis)

  // 兼容旧 store 的 actions
  const generateRoutes = async (): Promise<RouteRecordRaw[]> => {
    return await enhancedStore.generateRoutes()
  }

  const getAccessApis = async (forceRefresh = false): Promise<string[] | undefined> => {
    return await enhancedStore.getAccessApis(forceRefresh)
  }

  const resetPermission = (): void => {
    enhancedStore.resetPermission()
  }

  return {
    // 状态字段
    accessRoutes,
    accessApis,
    isLoadingApis,

    // 兼容 getter
    routes,
    menus,
    apis,

    // 核心 actions
    generateRoutes,
    getAccessApis,
    resetPermission,

    // 透传增强 store 的常用能力，减少双系统割裂
    getUserMenus: enhancedStore.getUserMenus,
    refreshPermissions: enhancedStore.refreshPermissions,
    clearCache: enhancedStore.clearCache,
    isCacheValid: enhancedStore.isCacheValid,
    getPermissionStats: enhancedStore.getPermissionStats,

    // 权限判断方法
    hasPermission: enhancedStore.hasPermission,
    hasMenuPermission: enhancedStore.hasMenuPermission,
    hasApiPermission: enhancedStore.hasApiPermission,
    hasButtonPermission: enhancedStore.hasButtonPermission,
    hasRoutePermission: enhancedStore.hasRoutePermission,

    // 透传增强 store 中其余常用状态
    userMenus: enhancedStore.userMenus,
    menuPermissions: enhancedStore.menuPermissions,
    buttonPermissions: enhancedStore.buttonPermissions,
    isLoadingRoutes: enhancedStore.isLoadingRoutes,
    isLoadingMenus: enhancedStore.isLoadingMenus,
    allPermissions: enhancedStore.allPermissions,
    cacheHitRate: enhancedStore.cacheHitRate,
    isLoading: enhancedStore.isLoading,

    // 常量
    PermissionType,
    PermissionMode,
  }
})

export default usePermissionStore
