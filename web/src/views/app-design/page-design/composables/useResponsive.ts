/**
 * 响应式配置 Composable
 * 用于管理页面设计器的响应式断点和设备预览
 */

import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import type {
  BreakpointKey,
  Breakpoint,
  ResponsiveProps,
  ResponsiveLayout,
  DevicePreset,
  ResponsiveState
} from '../types/responsive'
import { BREAKPOINTS, DEVICE_PRESETS } from '../types/responsive'

export function useResponsive() {
  // 响应式状态
  const state = ref<ResponsiveState>({
    currentBreakpoint: 'xl',
    currentDevice: null,
    previewMode: 'responsive',
    customWidth: 1200,
    customHeight: 800,
    orientation: 'portrait',
    scale: 1
  })

  // 当前断点信息
  const currentBreakpointInfo = computed(() => {
    return BREAKPOINTS.find(bp => bp.key === state.value.currentBreakpoint) || BREAKPOINTS[4]
  })

  // 预览尺寸
  const previewSize = computed(() => {
    if (state.value.previewMode === 'device' && state.value.currentDevice) {
      const device = state.value.currentDevice
      const isLandscape = state.value.orientation === 'landscape'
      return {
        width: isLandscape ? device.height : device.width,
        height: isLandscape ? device.width : device.height
      }
    }
    return {
      width: state.value.customWidth,
      height: state.value.customHeight
    }
  })

  // 根据宽度获取断点
  function getBreakpointByWidth(width: number): BreakpointKey {
    for (const bp of BREAKPOINTS) {
      if (width >= bp.minWidth && width <= bp.maxWidth) {
        return bp.key
      }
    }
    return 'xl'
  }

  // 设置断点
  function setBreakpoint(key: BreakpointKey) {
    state.value.currentBreakpoint = key
    state.value.previewMode = 'responsive'
    state.value.currentDevice = null
    
    const bp = BREAKPOINTS.find(b => b.key === key)
    if (bp) {
      state.value.customWidth = bp.minWidth || 320
    }
  }

  // 设置设备预览
  function setDevice(device: DevicePreset | null) {
    state.value.currentDevice = device
    state.value.previewMode = device ? 'device' : 'responsive'
    
    if (device) {
      state.value.currentBreakpoint = getBreakpointByWidth(device.width)
    }
  }

  // 设置自定义尺寸
  function setCustomSize(width: number, height: number) {
    state.value.customWidth = width
    state.value.customHeight = height
    state.value.previewMode = 'responsive'
    state.value.currentDevice = null
    state.value.currentBreakpoint = getBreakpointByWidth(width)
  }

  // 切换方向
  function toggleOrientation() {
    state.value.orientation = state.value.orientation === 'portrait' ? 'landscape' : 'portrait'
  }

  // 设置缩放
  function setScale(scale: number) {
    state.value.scale = Math.max(0.25, Math.min(2, scale))
  }

  // 获取组件在当前断点下的属性值
  function getResponsiveValue<T>(
    responsiveProps: Partial<Record<BreakpointKey, T>> | undefined,
    defaultValue: T
  ): T {
    if (!responsiveProps) return defaultValue
    
    // 按断点优先级查找
    const breakpointOrder: BreakpointKey[] = ['xs', 'sm', 'md', 'lg', 'xl', 'xxl']
    const currentIndex = breakpointOrder.indexOf(state.value.currentBreakpoint)
    
    // 从当前断点向下查找
    for (let i = currentIndex; i >= 0; i--) {
      const key = breakpointOrder[i]
      if (responsiveProps[key] !== undefined) {
        return responsiveProps[key] as T
      }
    }
    
    return defaultValue
  }

  // 获取组件响应式样式
  function getResponsiveStyle(props: ResponsiveProps): Record<string, string> {
    const style: Record<string, string> = {}
    
    // 可见性
    const visible = getResponsiveValue(props.visible, true)
    if (!visible) {
      style.display = 'none'
    }
    
    // 自定义样式
    const customStyle = getResponsiveValue(props.style, {})
    Object.assign(style, customStyle)
    
    return style
  }

  // 获取组件响应式类名
  function getResponsiveClass(props: ResponsiveProps): string {
    return getResponsiveValue(props.class, '')
  }

  // 获取栅格属性
  function getGridProps(props: ResponsiveProps) {
    return {
      span: getResponsiveValue(props.span, 24),
      offset: getResponsiveValue(props.offset, 0),
      order: getResponsiveValue(props.order, 0)
    }
  }

  // 获取布局配置
  function getLayoutConfig(layout: ResponsiveLayout) {
    return {
      mode: getResponsiveValue(layout.mode, 'grid'),
      columns: getResponsiveValue(layout.columns, 24),
      gap: getResponsiveValue(layout.gap, 16),
      padding: getResponsiveValue(layout.padding, 16)
    }
  }

  // 监听窗口大小变化（用于实时预览）
  let resizeObserver: ResizeObserver | null = null

  function observeContainer(container: HTMLElement) {
    if (resizeObserver) {
      resizeObserver.disconnect()
    }
    
    resizeObserver = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const width = entry.contentRect.width
        state.value.currentBreakpoint = getBreakpointByWidth(width)
      }
    })
    
    resizeObserver.observe(container)
  }

  function stopObserving() {
    if (resizeObserver) {
      resizeObserver.disconnect()
      resizeObserver = null
    }
  }

  // 生成响应式 CSS 媒体查询
  function generateMediaQueries(componentId: string, props: ResponsiveProps): string {
    const queries: string[] = []
    
    for (const bp of BREAKPOINTS) {
      const style = props.style?.[bp.key]
      const visible = props.visible?.[bp.key]
      
      if (style || visible !== undefined) {
        const rules: string[] = []
        
        if (visible === false) {
          rules.push('display: none !important;')
        }
        
        if (style) {
          for (const [key, value] of Object.entries(style)) {
            rules.push(`${key}: ${value};`)
          }
        }
        
        if (rules.length > 0) {
          const minWidth = bp.minWidth > 0 ? `(min-width: ${bp.minWidth}px)` : ''
          const maxWidth = bp.maxWidth < Infinity ? `(max-width: ${bp.maxWidth}px)` : ''
          const mediaQuery = [minWidth, maxWidth].filter(Boolean).join(' and ')
          
          queries.push(`
            @media ${mediaQuery} {
              [data-component-id="${componentId}"] {
                ${rules.join('\n')}
              }
            }
          `)
        }
      }
    }
    
    return queries.join('\n')
  }

  return {
    state,
    currentBreakpointInfo,
    previewSize,
    breakpoints: BREAKPOINTS,
    devicePresets: DEVICE_PRESETS,
    getBreakpointByWidth,
    setBreakpoint,
    setDevice,
    setCustomSize,
    toggleOrientation,
    setScale,
    getResponsiveValue,
    getResponsiveStyle,
    getResponsiveClass,
    getGridProps,
    getLayoutConfig,
    observeContainer,
    stopObserving,
    generateMediaQueries
  }
}

export type UseResponsiveReturn = ReturnType<typeof useResponsive>
