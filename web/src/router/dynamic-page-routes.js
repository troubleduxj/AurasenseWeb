/**
 * 动态页面路由管理器
 * 负责加载和管理通过页面设计器发布的动态页面路由
 */

import { getPageConfigList } from '@/api/v2/page-config'

// 动态页面渲染器组件
const DynamicPageRenderer = () => import('@/views/app-design/page-design/DynamicPageRenderer.vue')

// Layout组件
const Layout = () => import('@/layout/index.vue')

/**
 * 动态页面路由管理器类
 */
class DynamicPageRouteManager {
  constructor() {
    this.router = null
    this.loadedPageRoutes = new Map() // pageId -> routeName
    this.isInitialized = false
  }

  /**
   * 设置路由器实例
   * @param {Router} router Vue Router实例
   */
  setRouter(router) {
    this.router = router
  }

  /**
   * 初始化动态页面路由
   * 从后端获取已发布的页面并注册路由
   */
  async initialize() {
    if (!this.router) {
      console.warn('DynamicPageRouteManager: Router not set')
      return
    }

    if (this.isInitialized) {
      console.log('DynamicPageRouteManager: Already initialized')
      return
    }

    try {
      console.log('🔄 DynamicPageRouteManager: Initializing...')
      await this.loadPublishedPageRoutes()
      this.isInitialized = true
      console.log('✅ DynamicPageRouteManager: Initialized successfully')
    } catch (error) {
      console.error('❌ DynamicPageRouteManager: Initialization failed:', error)
    }
  }

  /**
   * 加载已发布的页面路由
   */
  async loadPublishedPageRoutes() {
    try {
      // 获取所有已发布的页面
      const res = await getPageConfigList({
        is_published: true,
        page_size: 100
      })

      if (res.code !== 200 || !res.data?.items) {
        console.warn('DynamicPageRouteManager: No published pages found')
        return
      }

      const publishedPages = res.data.items
      console.log(`📄 Found ${publishedPages.length} published pages`)

      // 为每个已发布的页面注册路由
      for (const page of publishedPages) {
        await this.registerPageRoute(page)
      }
    } catch (error) {
      console.error('DynamicPageRouteManager: Failed to load published pages:', error)
      throw error
    }
  }

  /**
   * 为单个页面注册路由
   * @param {Object} page 页面配置对象
   */
  async registerPageRoute(page) {
    if (!page.is_published || !page.route_path) {
      console.warn(`DynamicPageRouteManager: Page ${page.id} is not properly published`)
      return
    }

    const routeName = this.generateRouteName(page)
    
    // 检查路由是否已存在
    if (this.router.hasRoute(routeName)) {
      console.log(`⚠️ Route ${routeName} already exists, skipping`)
      return
    }

    // 解析路由路径
    const routePath = page.route_path.startsWith('/') 
      ? page.route_path 
      : `/${page.route_path}`

    // 创建路由配置
    const route = {
      name: routeName,
      path: routePath,
      component: Layout,
      meta: {
        title: page.page_name,
        icon: 'FileOutlined',
        isDynamicPage: true,
        pageId: page.id,
        pageCode: page.page_code
      },
      children: [
        {
          name: `${routeName}Default`,
          path: '',
          component: DynamicPageRenderer,
          meta: {
            title: page.page_name,
            icon: 'FileOutlined',
            isDynamicPage: true,
            pageId: page.id,
            pageCode: page.page_code,
            isHidden: true
          },
          props: (route) => ({
            pageId: page.id,
            pageCode: page.page_code
          })
        }
      ]
    }

    try {
      this.router.addRoute(route)
      this.loadedPageRoutes.set(page.id, routeName)
      console.log(`✅ Registered dynamic page route: ${routeName} -> ${routePath}`)
    } catch (error) {
      console.error(`❌ Failed to register route for page ${page.id}:`, error)
    }
  }

  /**
   * 生成路由名称
   * @param {Object} page 页面配置对象
   * @returns {string} 路由名称
   */
  generateRouteName(page) {
    // 使用页面编码或ID生成唯一的路由名称
    const baseName = page.page_code || `DynamicPage${page.id}`
    // 转换为PascalCase
    return baseName
      .split(/[-_]/)
      .map(part => part.charAt(0).toUpperCase() + part.slice(1))
      .join('')
  }

  /**
   * 移除页面路由
   * @param {number} pageId 页面ID
   */
  removePageRoute(pageId) {
    const routeName = this.loadedPageRoutes.get(pageId)
    if (routeName && this.router.hasRoute(routeName)) {
      this.router.removeRoute(routeName)
      this.loadedPageRoutes.delete(pageId)
      console.log(`🗑️ Removed dynamic page route: ${routeName}`)
    }
  }

  /**
   * 刷新页面路由
   * @param {number} pageId 页面ID
   * @param {Object} page 新的页面配置
   */
  async refreshPageRoute(pageId, page) {
    // 先移除旧路由
    this.removePageRoute(pageId)
    
    // 如果页面仍然是发布状态，重新注册
    if (page && page.is_published) {
      await this.registerPageRoute(page)
    }
  }

  /**
   * 刷新所有动态页面路由
   */
  async refreshAllRoutes() {
    console.log('🔄 Refreshing all dynamic page routes...')
    
    // 清除所有已加载的路由
    for (const [pageId, routeName] of this.loadedPageRoutes) {
      if (this.router.hasRoute(routeName)) {
        this.router.removeRoute(routeName)
      }
    }
    this.loadedPageRoutes.clear()
    
    // 重新加载
    await this.loadPublishedPageRoutes()
    
    console.log('✅ Dynamic page routes refreshed')
  }

  /**
   * 重置管理器状态
   */
  reset() {
    // 移除所有动态页面路由
    for (const [pageId, routeName] of this.loadedPageRoutes) {
      if (this.router && this.router.hasRoute(routeName)) {
        this.router.removeRoute(routeName)
      }
    }
    this.loadedPageRoutes.clear()
    this.isInitialized = false
    console.log('🔄 DynamicPageRouteManager: Reset')
  }

  /**
   * 获取已加载的页面路由信息
   * @returns {Array} 已加载的路由信息
   */
  getLoadedRoutes() {
    return Array.from(this.loadedPageRoutes.entries()).map(([pageId, routeName]) => ({
      pageId,
      routeName
    }))
  }

  /**
   * 检查页面路由是否已加载
   * @param {number} pageId 页面ID
   * @returns {boolean}
   */
  isPageRouteLoaded(pageId) {
    return this.loadedPageRoutes.has(pageId)
  }

  /**
   * 导航到动态页面
   * @param {number} pageId 页面ID
   * @param {Object} query 查询参数
   */
  async navigateToPage(pageId, query = {}) {
    if (!this.router) {
      console.error('DynamicPageRouteManager: Router not set')
      return
    }

    const routeName = this.loadedPageRoutes.get(pageId)
    if (routeName) {
      await this.router.push({ name: routeName, query })
    } else {
      // 如果路由未加载，尝试通过pageId参数访问
      await this.router.push({
        path: '/dynamic-page',
        query: { pageId, ...query }
      })
    }
  }
}

// 创建单例实例
export const dynamicPageRouteManager = new DynamicPageRouteManager()

/**
 * 初始化动态页面路由
 * @param {Router} router Vue Router实例
 */
export async function initializeDynamicPageRoutes(router) {
  dynamicPageRouteManager.setRouter(router)
  await dynamicPageRouteManager.initialize()
}

/**
 * 刷新动态页面路由
 */
export async function refreshDynamicPageRoutes() {
  await dynamicPageRouteManager.refreshAllRoutes()
}

/**
 * 重置动态页面路由
 */
export function resetDynamicPageRoutes() {
  dynamicPageRouteManager.reset()
}

export default dynamicPageRouteManager
