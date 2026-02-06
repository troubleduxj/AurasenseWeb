/**
 * 组件市场 Composable
 * 
 * 提供组件动态加载、注册、版本管理等功能
 */

import { ref, shallowRef, markRaw, computed } from 'vue'
import { componentMarketApi } from '@/api/v2/component-market'

// 组件注册表类型
interface ComponentRegistryItem {
  code: string
  name: string
  category: string
  version: string
  component: any
  config: Record<string, any>
  isMarket: boolean // 是否来自市场
}

// 已安装组件缓存
const installedComponentsCache = ref<Map<string, ComponentRegistryItem>>(new Map())

// 组件加载状态
const loadingComponents = ref<Set<string>>(new Set())

// 组件加载错误
const componentErrors = ref<Map<string, string>>(new Map())

/**
 * 组件市场 Composable
 */
export function useComponentMarket() {
  // 已安装组件列表
  const installedComponents = ref<any[]>([])
  const loading = ref(false)
  
  /**
   * 加载已安装组件列表
   */
  async function loadInstalledComponents() {
    loading.value = true
    try {
      const res = await componentMarketApi.getInstalled({ page_size: 100 })
      if (res.data?.success) {
        installedComponents.value = res.data.data || []
        // 预加载组件
        for (const comp of installedComponents.value) {
          if (comp.is_active) {
            await registerMarketComponent(comp)
          }
        }
      }
    } catch (error) {
      console.error('加载已安装组件失败:', error)
    } finally {
      loading.value = false
    }
  }
  
  /**
   * 注册市场组件
   */
  async function registerMarketComponent(componentInfo: any) {
    const code = componentInfo.component_code
    
    // 已注册则跳过
    if (installedComponentsCache.value.has(code)) {
      return installedComponentsCache.value.get(code)
    }
    
    // 标记加载中
    loadingComponents.value.add(code)
    componentErrors.value.delete(code)
    
    try {
      // 获取组件详情
      const res = await componentMarketApi.getDetail(code)
      if (!res.data?.success) {
        throw new Error('获取组件详情失败')
      }
      
      const detail = res.data.data
      const config = detail.component_config || {}
      
      // 动态加载组件
      let component = null
      
      if (config.vue_component) {
        // 如果有指定 Vue 组件路径，尝试动态导入
        try {
          // 这里需要根据实际项目结构调整导入路径
          // 市场组件可能存储在特定目录或通过 URL 加载
          component = await loadComponentFromPath(config.vue_component)
        } catch (e) {
          console.warn(`无法加载组件 ${code} 的 Vue 文件:`, e)
          // 使用占位组件
          component = createPlaceholderComponent(detail)
        }
      } else {
        // 使用占位组件
        component = createPlaceholderComponent(detail)
      }
      
      // 注册到缓存
      const registryItem: ComponentRegistryItem = {
        code,
        name: detail.name,
        category: detail.category,
        version: detail.version,
        component: markRaw(component),
        config,
        isMarket: true,
      }
      
      installedComponentsCache.value.set(code, registryItem)
      
      return registryItem
    } catch (error: any) {
      componentErrors.value.set(code, error.message || '加载失败')
      console.error(`注册组件 ${code} 失败:`, error)
      return null
    } finally {
      loadingComponents.value.delete(code)
    }
  }
  
  /**
   * 从路径加载组件
   */
  async function loadComponentFromPath(path: string) {
    // 根据路径格式决定加载方式
    if (path.startsWith('http://') || path.startsWith('https://')) {
      // 远程组件 - 需要特殊处理
      throw new Error('暂不支持远程组件加载')
    }
    
    // 本地组件 - 使用动态导入
    // 注意：Vite 需要使用 glob 导入或明确的路径
    // @ts-ignore - Vite specific feature
    const modules = import.meta.glob('@/views/app-design/page-design/components/**/*.vue')
    
    // 尝试匹配路径
    const matchedPath = Object.keys(modules).find(p => p.includes(path))
    if (matchedPath && modules[matchedPath]) {
      const module = await modules[matchedPath]()
      return (module as any).default
    }
    
    throw new Error(`找不到组件: ${path}`)
  }
  
  /**
   * 创建占位组件
   */
  function createPlaceholderComponent(detail: any) {
    return {
      name: `MarketComponent_${detail.code}`,
      props: {
        config: {
          type: Object,
          default: () => ({}),
        },
      },
      setup(props: any) {
        return () => {
          const h = (window as any).Vue?.h || require('vue').h
          return h('div', {
            class: 'market-component-placeholder',
            style: {
              padding: '20px',
              background: '#f5f5f5',
              borderRadius: '8px',
              textAlign: 'center',
            },
          }, [
            h('div', { style: { fontWeight: 'bold', marginBottom: '8px' } }, detail.name),
            h('div', { style: { fontSize: '12px', color: '#999' } }, `v${detail.version}`),
            h('div', { style: { fontSize: '12px', color: '#666', marginTop: '8px' } }, 
              detail.description || '市场组件'),
          ])
        }
      },
    }
  }
  
  /**
   * 获取已注册的组件
   */
  function getRegisteredComponent(code: string) {
    return installedComponentsCache.value.get(code)
  }
  
  /**
   * 检查组件是否已注册
   */
  function isComponentRegistered(code: string) {
    return installedComponentsCache.value.has(code)
  }
  
  /**
   * 卸载组件
   */
  async function unregisterComponent(code: string) {
    try {
      const res = await componentMarketApi.uninstall(code)
      if (res.data?.success) {
        installedComponentsCache.value.delete(code)
        // 从已安装列表中移除
        const idx = installedComponents.value.findIndex(c => c.component_code === code)
        if (idx > -1) {
          installedComponents.value.splice(idx, 1)
        }
        return true
      }
      return false
    } catch (error) {
      console.error(`卸载组件 ${code} 失败:`, error)
      return false
    }
  }
  
  /**
   * 升级组件
   */
  async function upgradeComponent(code: string) {
    try {
      const res = await componentMarketApi.upgrade(code)
      if (res.data?.success) {
        // 重新注册组件
        installedComponentsCache.value.delete(code)
        const comp = installedComponents.value.find(c => c.component_code === code)
        if (comp) {
          comp.installed_version = res.data.data.new_version
          comp.has_update = false
          await registerMarketComponent(comp)
        }
        return true
      }
      return false
    } catch (error) {
      console.error(`升级组件 ${code} 失败:`, error)
      return false
    }
  }
  
  /**
   * 获取所有已注册的市场组件
   */
  const registeredMarketComponents = computed(() => {
    return Array.from(installedComponentsCache.value.values())
      .filter(item => item.isMarket)
  })
  
  /**
   * 检查组件是否正在加载
   */
  function isComponentLoading(code: string) {
    return loadingComponents.value.has(code)
  }
  
  /**
   * 获取组件加载错误
   */
  function getComponentError(code: string) {
    return componentErrors.value.get(code)
  }
  
  /**
   * 清除组件缓存
   */
  function clearCache() {
    installedComponentsCache.value.clear()
    loadingComponents.value.clear()
    componentErrors.value.clear()
  }
  
  return {
    // 状态
    installedComponents,
    loading,
    registeredMarketComponents,
    
    // 方法
    loadInstalledComponents,
    registerMarketComponent,
    getRegisteredComponent,
    isComponentRegistered,
    unregisterComponent,
    upgradeComponent,
    isComponentLoading,
    getComponentError,
    clearCache,
  }
}

/**
 * 组件市场单例
 * 用于全局共享组件注册状态
 */
let marketInstance: ReturnType<typeof useComponentMarket> | null = null

export function useComponentMarketSingleton() {
  if (!marketInstance) {
    marketInstance = useComponentMarket()
  }
  return marketInstance
}

export default useComponentMarket
