/**
 * 组件懒加载 Composable
 * 实现组件的动态导入、骨架屏和错误处理
 */

import { defineAsyncComponent, h, ref, shallowRef, type Component, type AsyncComponentLoader } from 'vue'
import { NSpin, NSkeleton, NResult, NButton } from 'naive-ui'

// 组件加载状态
export type LoadingState = 'idle' | 'loading' | 'success' | 'error'

// 懒加载配置
export interface LazyComponentOptions {
  loader: AsyncComponentLoader
  loadingComponent?: Component
  errorComponent?: Component
  delay?: number
  timeout?: number
  suspensible?: boolean
  onError?: (error: Error, retry: () => void, fail: () => void, attempts: number) => void
}

// 默认加载组件（骨架屏）
const DefaultLoadingComponent = {
  name: 'ComponentSkeleton',
  setup() {
    return () => h('div', { class: 'component-skeleton' }, [
      h(NSkeleton, { height: '100%', width: '100%', animated: true })
    ])
  }
}

// 默认错误组件
const DefaultErrorComponent = {
  name: 'ComponentError',
  props: ['error', 'retry'],
  setup(props: { error: Error; retry: () => void }) {
    return () => h(NResult, {
      status: 'error',
      title: '组件加载失败',
      description: props.error?.message || '未知错误',
      size: 'small'
    }, {
      footer: () => h(NButton, {
        size: 'small',
        onClick: props.retry
      }, () => '重试')
    })
  }
}

/**
 * 创建懒加载组件
 */
export function createLazyComponent(options: LazyComponentOptions): Component {
  return defineAsyncComponent({
    loader: options.loader,
    loadingComponent: options.loadingComponent || DefaultLoadingComponent,
    errorComponent: options.errorComponent || DefaultErrorComponent,
    delay: options.delay ?? 200,
    timeout: options.timeout ?? 30000,
    suspensible: options.suspensible ?? false,
    onError: options.onError || ((error, retry, fail, attempts) => {
      if (attempts <= 3) {
        // 自动重试3次
        setTimeout(retry, 1000 * attempts)
      } else {
        fail()
      }
    })
  })
}

/**
 * 组件注册表（懒加载版本）
 */
const componentRegistry = new Map<string, () => Promise<Component>>()

/**
 * 注册懒加载组件
 */
export function registerLazyComponent(name: string, loader: () => Promise<Component>) {
  componentRegistry.set(name, loader)
}

/**
 * 获取懒加载组件
 */
export function getLazyComponent(name: string): Component | null {
  const loader = componentRegistry.get(name)
  if (!loader) return null
  
  return createLazyComponent({ loader })
}

/**
 * 预加载组件
 */
export async function preloadComponent(name: string): Promise<void> {
  const loader = componentRegistry.get(name)
  if (loader) {
    await loader()
  }
}

/**
 * 批量预加载组件
 */
export async function preloadComponents(names: string[]): Promise<void> {
  await Promise.all(names.map(preloadComponent))
}

// 注册内置组件
const builtinComponents: Record<string, () => Promise<any>> = {
  // 图表组件
  'line-chart': () => import('../components/charts/LineChart.vue'),
  'bar-chart': () => import('../components/charts/BarChart.vue'),
  'pie-chart': () => import('../components/charts/PieChart.vue'),
  'gauge-chart': () => import('../components/charts/GaugeChart.vue'),
  'progress-bar': () => import('../components/charts/ProgressBar.vue'),
  'number-flip': () => import('../components/charts/NumberFlip.vue'),
  
  // 媒体组件
  'rich-text-editor': () => import('../components/media/RichTextEditor.vue'),
  'image-viewer': () => import('../components/media/ImageViewer.vue'),
  'video-player': () => import('../components/media/VideoPlayer.vue'),
  'file-upload': () => import('../components/media/FileUpload.vue'),
  'qr-code': () => import('../components/media/QRCode.vue'),
  
  // 高级组件
  'editable-table': () => import('../components/advanced/EditableTable.vue'),
  'tree-table': () => import('../components/advanced/TreeTable.vue'),
  'virtual-table': () => import('../components/advanced/VirtualTable.vue'),
  
  // 表单组件
  'form-designer': () => import('../components/form/FormDesigner.vue'),
  'form-field': () => import('../components/form/FormField.vue'),
  
  // 移动端组件
  'bottom-nav': () => import('../components/mobile/BottomNav.vue'),
  'pull-refresh': () => import('../components/mobile/PullRefresh.vue'),
  'infinite-scroll': () => import('../components/mobile/InfiniteScroll.vue'),
  'swipe-cell': () => import('../components/mobile/SwipeCell.vue'),
}

// 初始化注册
Object.entries(builtinComponents).forEach(([name, loader]) => {
  registerLazyComponent(name, loader)
})

/**
 * useLazyComponent Hook
 */
export function useLazyComponent() {
  const loadingState = ref<LoadingState>('idle')
  const loadedComponents = shallowRef<Set<string>>(new Set())
  const errorComponents = shallowRef<Map<string, Error>>(new Map())

  async function loadComponent(name: string): Promise<Component | null> {
    if (loadedComponents.value.has(name)) {
      return getLazyComponent(name)
    }

    loadingState.value = 'loading'
    
    try {
      await preloadComponent(name)
      loadedComponents.value.add(name)
      loadingState.value = 'success'
      return getLazyComponent(name)
    } catch (error) {
      loadingState.value = 'error'
      errorComponents.value.set(name, error as Error)
      return null
    }
  }

  function isLoaded(name: string): boolean {
    return loadedComponents.value.has(name)
  }

  function getError(name: string): Error | undefined {
    return errorComponents.value.get(name)
  }

  function clearError(name: string): void {
    errorComponents.value.delete(name)
  }

  return {
    loadingState,
    loadedComponents,
    errorComponents,
    loadComponent,
    isLoaded,
    getError,
    clearError,
    getLazyComponent,
    preloadComponent,
    preloadComponents
  }
}

export default useLazyComponent
