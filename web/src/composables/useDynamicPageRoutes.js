/**
 * 动态页面路由 Composable
 * 提供动态页面路由的管理和导航功能
 */

import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { dynamicPageRouteManager } from '@/router/dynamic-page-routes'
import { getPageConfig, getPublishStatus } from '@/api/v2/page-config'
import { 
  isDynamicPageRoute, 
  getDynamicPageId, 
  getDynamicPageCode 
} from '@/router/guard/dynamic-page-guard'

/**
 * 动态页面路由 Composable
 * @returns {Object} 动态页面路由相关的方法和状态
 */
export function useDynamicPageRoutes() {
  const router = useRouter()
  const route = useRoute()
  const isLoading = ref(false)
  const error = ref(null)
  const loadedRoutes = ref([])

  /**
   * 当前路由是否为动态页面
   */
  const isCurrentDynamicPage = computed(() => {
    return isDynamicPageRoute(route)
  })

  /**
   * 当前动态页面ID
   */
  const currentPageId = computed(() => {
    return getDynamicPageId(route)
  })

  /**
   * 当前动态页面编码
   */
  const currentPageCode = computed(() => {
    return getDynamicPageCode(route)
  })

  /**
   * 刷新已加载的路由列表
   */
  const refreshLoadedRoutes = () => {
    loadedRoutes.value = dynamicPageRouteManager.getLoadedRoutes()
  }

  /**
   * 初始化动态页面路由
   */
  const initialize = async () => {
    isLoading.value = true
    error.value = null
    
    try {
      await dynamicPageRouteManager.initialize()
      refreshLoadedRoutes()
    } catch (err) {
      error.value = err.message || '初始化动态页面路由失败'
      console.error('useDynamicPageRoutes: Initialize failed:', err)
    } finally {
      isLoading.value = false
    }
  }

  /**
   * 刷新所有动态页面路由
   */
  const refreshAllRoutes = async () => {
    isLoading.value = true
    error.value = null
    
    try {
      await dynamicPageRouteManager.refreshAllRoutes()
      refreshLoadedRoutes()
    } catch (err) {
      error.value = err.message || '刷新动态页面路由失败'
      console.error('useDynamicPageRoutes: Refresh failed:', err)
    } finally {
      isLoading.value = false
    }
  }

  /**
   * 注册单个页面路由
   * @param {Object} page 页面配置对象
   */
  const registerPageRoute = async (page) => {
    try {
      await dynamicPageRouteManager.registerPageRoute(page)
      refreshLoadedRoutes()
    } catch (err) {
      console.error('useDynamicPageRoutes: Register page route failed:', err)
      throw err
    }
  }

  /**
   * 移除页面路由
   * @param {number} pageId 页面ID
   */
  const removePageRoute = (pageId) => {
    dynamicPageRouteManager.removePageRoute(pageId)
    refreshLoadedRoutes()
  }

  /**
   * 刷新单个页面路由
   * @param {number} pageId 页面ID
   */
  const refreshPageRoute = async (pageId) => {
    try {
      // 获取最新的页面配置
      const res = await getPageConfig(pageId)
      if (res.code === 200 && res.data) {
        await dynamicPageRouteManager.refreshPageRoute(pageId, res.data)
        refreshLoadedRoutes()
      }
    } catch (err) {
      console.error('useDynamicPageRoutes: Refresh page route failed:', err)
      throw err
    }
  }

  /**
   * 导航到动态页面
   * @param {number} pageId 页面ID
   * @param {Object} query 查询参数
   */
  const navigateToPage = async (pageId, query = {}) => {
    // 检查路由是否已加载
    if (!dynamicPageRouteManager.isPageRouteLoaded(pageId)) {
      // 尝试加载页面路由
      try {
        const res = await getPageConfig(pageId)
        if (res.code === 200 && res.data && res.data.is_published) {
          await registerPageRoute(res.data)
        }
      } catch (err) {
        console.error('useDynamicPageRoutes: Failed to load page route:', err)
      }
    }

    // 导航到页面
    await dynamicPageRouteManager.navigateToPage(pageId, query)
  }

  /**
   * 检查页面路由是否已加载
   * @param {number} pageId 页面ID
   * @returns {boolean}
   */
  const isPageRouteLoaded = (pageId) => {
    return dynamicPageRouteManager.isPageRouteLoaded(pageId)
  }

  /**
   * 获取页面的发布状态
   * @param {number} pageId 页面ID
   * @returns {Promise<Object>} 发布状态信息
   */
  const getPagePublishStatus = async (pageId) => {
    try {
      const res = await getPublishStatus(pageId)
      if (res.code === 200) {
        return res.data
      }
      throw new Error(res.message || '获取发布状态失败')
    } catch (err) {
      console.error('useDynamicPageRoutes: Get publish status failed:', err)
      throw err
    }
  }

  /**
   * 页面发布后的回调处理
   * 用于在页面发布成功后刷新路由
   * @param {number} pageId 页面ID
   */
  const onPagePublished = async (pageId) => {
    try {
      const res = await getPageConfig(pageId)
      if (res.code === 200 && res.data) {
        await dynamicPageRouteManager.refreshPageRoute(pageId, res.data)
        refreshLoadedRoutes()
      }
    } catch (err) {
      console.error('useDynamicPageRoutes: Handle page published failed:', err)
    }
  }

  /**
   * 页面取消发布后的回调处理
   * @param {number} pageId 页面ID
   */
  const onPageUnpublished = (pageId) => {
    removePageRoute(pageId)
  }

  // 组件挂载时刷新路由列表
  onMounted(() => {
    refreshLoadedRoutes()
  })

  return {
    // 状态
    isLoading,
    error,
    loadedRoutes,
    isCurrentDynamicPage,
    currentPageId,
    currentPageCode,
    
    // 方法
    initialize,
    refreshAllRoutes,
    registerPageRoute,
    removePageRoute,
    refreshPageRoute,
    navigateToPage,
    isPageRouteLoaded,
    getPagePublishStatus,
    onPagePublished,
    onPageUnpublished
  }
}

export default useDynamicPageRoutes
