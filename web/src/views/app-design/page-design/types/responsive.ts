/**
 * 响应式配置类型定义
 */

// 断点类型
export type BreakpointKey = 'xs' | 'sm' | 'md' | 'lg' | 'xl' | 'xxl'

// 断点配置
export interface Breakpoint {
  key: BreakpointKey
  name: string
  minWidth: number
  maxWidth: number
  icon: string
  description: string
}

// 预设断点
export const BREAKPOINTS: Breakpoint[] = [
  { key: 'xs', name: '超小屏', minWidth: 0, maxWidth: 575, icon: 'phone-portrait', description: '手机竖屏' },
  { key: 'sm', name: '小屏', minWidth: 576, maxWidth: 767, icon: 'phone-landscape', description: '手机横屏' },
  { key: 'md', name: '中屏', minWidth: 768, maxWidth: 991, icon: 'tablet-portrait', description: '平板竖屏' },
  { key: 'lg', name: '大屏', minWidth: 992, maxWidth: 1199, icon: 'tablet-landscape', description: '平板横屏' },
  { key: 'xl', name: '超大屏', minWidth: 1200, maxWidth: 1599, icon: 'laptop', description: '笔记本' },
  { key: 'xxl', name: '巨大屏', minWidth: 1600, maxWidth: Infinity, icon: 'desktop', description: '桌面显示器' }
]

// 组件响应式属性
export interface ResponsiveProps {
  // 可见性
  visible?: Partial<Record<BreakpointKey, boolean>>
  // 栅格占比
  span?: Partial<Record<BreakpointKey, number>>
  // 偏移
  offset?: Partial<Record<BreakpointKey, number>>
  // 顺序
  order?: Partial<Record<BreakpointKey, number>>
  // 自定义样式
  style?: Partial<Record<BreakpointKey, Record<string, string>>>
  // 自定义类名
  class?: Partial<Record<BreakpointKey, string>>
}

// 布局响应式配置
export interface ResponsiveLayout {
  // 布局模式
  mode?: Partial<Record<BreakpointKey, 'grid' | 'free' | 'flex'>>
  // 列数
  columns?: Partial<Record<BreakpointKey, number>>
  // 间距
  gap?: Partial<Record<BreakpointKey, number>>
  // 内边距
  padding?: Partial<Record<BreakpointKey, number>>
}

// 设备预览配置
export interface DevicePreset {
  name: string
  width: number
  height: number
  devicePixelRatio: number
  userAgent: string
  type: 'mobile' | 'tablet' | 'desktop'
}

// 预设设备
export const DEVICE_PRESETS: DevicePreset[] = [
  { name: 'iPhone SE', width: 375, height: 667, devicePixelRatio: 2, userAgent: 'iPhone', type: 'mobile' },
  { name: 'iPhone 12 Pro', width: 390, height: 844, devicePixelRatio: 3, userAgent: 'iPhone', type: 'mobile' },
  { name: 'iPhone 14 Pro Max', width: 430, height: 932, devicePixelRatio: 3, userAgent: 'iPhone', type: 'mobile' },
  { name: 'Pixel 7', width: 412, height: 915, devicePixelRatio: 2.625, userAgent: 'Android', type: 'mobile' },
  { name: 'Samsung Galaxy S21', width: 360, height: 800, devicePixelRatio: 3, userAgent: 'Android', type: 'mobile' },
  { name: 'iPad Mini', width: 768, height: 1024, devicePixelRatio: 2, userAgent: 'iPad', type: 'tablet' },
  { name: 'iPad Pro 11"', width: 834, height: 1194, devicePixelRatio: 2, userAgent: 'iPad', type: 'tablet' },
  { name: 'iPad Pro 12.9"', width: 1024, height: 1366, devicePixelRatio: 2, userAgent: 'iPad', type: 'tablet' },
  { name: 'Surface Pro 7', width: 912, height: 1368, devicePixelRatio: 2, userAgent: 'Windows', type: 'tablet' },
  { name: 'Laptop', width: 1366, height: 768, devicePixelRatio: 1, userAgent: 'Windows', type: 'desktop' },
  { name: 'Desktop HD', width: 1920, height: 1080, devicePixelRatio: 1, userAgent: 'Windows', type: 'desktop' }
]

// 响应式状态
export interface ResponsiveState {
  currentBreakpoint: BreakpointKey
  currentDevice: DevicePreset | null
  previewMode: 'responsive' | 'device'
  customWidth: number
  customHeight: number
  orientation: 'portrait' | 'landscape'
  scale: number
}
