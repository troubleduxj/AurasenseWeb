/**
 * 画布虚拟渲染 Composable
 * 实现视口裁剪和组件缓存，只渲染可见区域的组件
 */

import { ref, computed, watch, shallowRef, type Ref, type ComputedRef } from 'vue'

// 视口信息
export interface Viewport {
  x: number
  y: number
  width: number
  height: number
  scale: number
}

// 组件边界
export interface ComponentBounds {
  id: string
  left: number
  top: number
  right: number
  bottom: number
  width: number
  height: number
}

// 虚拟画布配置
export interface VirtualCanvasOptions {
  bufferSize?: number  // 缓冲区大小（像素）
  cacheSize?: number   // 缓存组件数量
  throttleMs?: number  // 节流时间
}

// 组件缓存项
interface CacheItem<T> {
  component: T
  lastAccess: number
  bounds: ComponentBounds
}

/**
 * 判断两个矩形是否相交
 */
function isIntersecting(a: ComponentBounds, b: { left: number; top: number; right: number; bottom: number }): boolean {
  return !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom)
}

/**
 * 计算组件边界
 */
export function calculateBounds(component: { id: string; position: { x: number; y: number }; size: { width: number; height: number } }): ComponentBounds {
  return {
    id: component.id,
    left: component.position.x,
    top: component.position.y,
    right: component.position.x + component.size.width,
    bottom: component.position.y + component.size.height,
    width: component.size.width,
    height: component.size.height
  }
}

/**
 * 创建组件缓存
 */
function createComponentCache<T>(maxSize: number) {
  const cache = new Map<string, CacheItem<T>>()

  function get(id: string): T | undefined {
    const item = cache.get(id)
    if (item) {
      item.lastAccess = Date.now()
      return item.component
    }
    return undefined
  }

  function set(id: string, component: T, bounds: ComponentBounds): void {
    // 清理过期缓存
    if (cache.size >= maxSize) {
      let oldest: string | null = null
      let oldestTime = Infinity
      cache.forEach((item, key) => {
        if (item.lastAccess < oldestTime) {
          oldestTime = item.lastAccess
          oldest = key
        }
      })
      if (oldest) cache.delete(oldest)
    }
    cache.set(id, { component, lastAccess: Date.now(), bounds })
  }

  function has(id: string): boolean {
    return cache.has(id)
  }

  function remove(id: string): void {
    cache.delete(id)
  }

  function clear(): void {
    cache.clear()
  }

  function size(): number {
    return cache.size
  }

  return { get, set, has, remove, clear, size }
}

/**
 * useVirtualCanvas Hook
 */
export function useVirtualCanvas<T extends { id: string; position: { x: number; y: number }; size: { width: number; height: number } }>(
  components: Ref<T[]>,
  options: VirtualCanvasOptions = {}
) {
  const { bufferSize = 100, cacheSize = 50 } = options

  // 视口状态
  const viewport = ref<Viewport>({
    x: 0,
    y: 0,
    width: 0,
    height: 0,
    scale: 1
  })

  // 组件缓存
  const componentCache = createComponentCache<T>(cacheSize)

  // 所有组件的边界信息
  const componentBounds = shallowRef<Map<string, ComponentBounds>>(new Map())

  // 更新组件边界
  function updateBounds(): void {
    const bounds = new Map<string, ComponentBounds>()
    components.value.forEach(comp => {
      bounds.set(comp.id, calculateBounds(comp))
    })
    componentBounds.value = bounds
  }

  // 监听组件变化
  watch(components, updateBounds, { immediate: true, deep: true })

  // 计算视口边界（包含缓冲区）
  const viewportBounds = computed(() => {
    const { x, y, width, height, scale } = viewport.value
    const buffer = bufferSize / scale
    return {
      left: x - buffer,
      top: y - buffer,
      right: x + width / scale + buffer,
      bottom: y + height / scale + buffer
    }
  })

  // 可见组件列表
  const visibleComponents: ComputedRef<T[]> = computed(() => {
    const bounds = viewportBounds.value
    return components.value.filter(comp => {
      const compBounds = componentBounds.value.get(comp.id)
      if (!compBounds) return false
      return isIntersecting(compBounds, bounds)
    })
  })

  // 可见组件ID集合
  const visibleIds = computed(() => new Set(visibleComponents.value.map(c => c.id)))

  // 更新视口
  function updateViewport(newViewport: Partial<Viewport>): void {
    viewport.value = { ...viewport.value, ...newViewport }
  }

  // 滚动到指定位置
  function scrollTo(x: number, y: number): void {
    updateViewport({ x, y })
  }

  // 滚动到指定组件
  function scrollToComponent(componentId: string): void {
    const bounds = componentBounds.value.get(componentId)
    if (bounds) {
      const { width, height, scale } = viewport.value
      const centerX = bounds.left + bounds.width / 2 - (width / scale) / 2
      const centerY = bounds.top + bounds.height / 2 - (height / scale) / 2
      scrollTo(centerX, centerY)
    }
  }

  // 设置缩放
  function setScale(scale: number): void {
    updateViewport({ scale: Math.max(0.1, Math.min(3, scale)) })
  }

  // 检查组件是否可见
  function isComponentVisible(componentId: string): boolean {
    return visibleIds.value.has(componentId)
  }

  // 获取缓存的组件
  function getCachedComponent(id: string): T | undefined {
    return componentCache.get(id)
  }

  // 缓存组件
  function cacheComponent(component: T): void {
    const bounds = componentBounds.value.get(component.id)
    if (bounds) {
      componentCache.set(component.id, component, bounds)
    }
  }

  // 清理不可见组件的缓存
  function cleanupCache(): void {
    const visible = visibleIds.value
    componentBounds.value.forEach((_, id) => {
      if (!visible.has(id)) {
        componentCache.remove(id)
      }
    })
  }

  // 获取渲染统计
  const renderStats = computed(() => ({
    total: components.value.length,
    visible: visibleComponents.value.length,
    cached: componentCache.size(),
    culled: components.value.length - visibleComponents.value.length
  }))

  return {
    viewport,
    viewportBounds,
    visibleComponents,
    visibleIds,
    componentBounds,
    renderStats,
    updateViewport,
    scrollTo,
    scrollToComponent,
    setScale,
    isComponentVisible,
    getCachedComponent,
    cacheComponent,
    cleanupCache,
    updateBounds
  }
}

export default useVirtualCanvas
