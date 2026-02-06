/**
 * 性能监控 Composable
 * 实现 FPS 监控、内存监控和性能报告
 */

import { ref, reactive, onMounted, onUnmounted, computed, type Ref } from 'vue'

// 性能指标
export interface PerformanceMetrics {
  fps: number
  frameTime: number
  memory: MemoryInfo | null
  renderCount: number
  componentCount: number
  lastUpdate: number
}

// 内存信息
export interface MemoryInfo {
  usedJSHeapSize: number
  totalJSHeapSize: number
  jsHeapSizeLimit: number
  usedPercent: number
}

// 性能报告
export interface PerformanceReport {
  avgFps: number
  minFps: number
  maxFps: number
  avgFrameTime: number
  maxFrameTime: number
  memoryTrend: 'stable' | 'increasing' | 'decreasing'
  warnings: string[]
  suggestions: string[]
  timestamp: number
  duration: number
}

// FPS 历史记录
interface FpsHistory {
  values: number[]
  maxLength: number
}

/**
 * FPS 监控器
 */
function createFpsMonitor(onUpdate: (fps: number, frameTime: number) => void) {
  let frameCount = 0
  let lastTime = performance.now()
  let rafId: number | null = null
  let isRunning = false

  function tick(currentTime: number): void {
    frameCount++
    const elapsed = currentTime - lastTime

    if (elapsed >= 1000) {
      const fps = Math.round((frameCount * 1000) / elapsed)
      const frameTime = elapsed / frameCount
      onUpdate(fps, frameTime)
      frameCount = 0
      lastTime = currentTime
    }

    if (isRunning) {
      rafId = requestAnimationFrame(tick)
    }
  }

  function start(): void {
    if (isRunning) return
    isRunning = true
    lastTime = performance.now()
    frameCount = 0
    rafId = requestAnimationFrame(tick)
  }

  function stop(): void {
    isRunning = false
    if (rafId) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  return { start, stop }
}

/**
 * 内存监控器
 */
function getMemoryInfo(): MemoryInfo | null {
  const perf = performance as any
  if (perf.memory) {
    const { usedJSHeapSize, totalJSHeapSize, jsHeapSizeLimit } = perf.memory
    return {
      usedJSHeapSize,
      totalJSHeapSize,
      jsHeapSizeLimit,
      usedPercent: Math.round((usedJSHeapSize / jsHeapSizeLimit) * 100)
    }
  }
  return null
}

/**
 * 格式化字节数
 */
export function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

/**
 * usePerformanceMonitor Hook
 */
export function usePerformanceMonitor(options: { historyLength?: number; memoryInterval?: number } = {}) {
  const { historyLength = 60, memoryInterval = 2000 } = options

  // 当前指标
  const metrics = reactive<PerformanceMetrics>({
    fps: 0,
    frameTime: 0,
    memory: null,
    renderCount: 0,
    componentCount: 0,
    lastUpdate: Date.now()
  })

  // FPS 历史
  const fpsHistory: FpsHistory = {
    values: [],
    maxLength: historyLength
  }

  // 内存历史
  const memoryHistory = ref<number[]>([])

  // 监控状态
  const isMonitoring = ref(false)
  const startTime = ref(0)

  // FPS 监控器
  const fpsMonitor = createFpsMonitor((fps, frameTime) => {
    metrics.fps = fps
    metrics.frameTime = frameTime
    metrics.lastUpdate = Date.now()

    fpsHistory.values.push(fps)
    if (fpsHistory.values.length > fpsHistory.maxLength) {
      fpsHistory.values.shift()
    }
  })

  // 内存监控定时器
  let memoryTimerId: ReturnType<typeof setInterval> | null = null

  function updateMemory(): void {
    const memory = getMemoryInfo()
    metrics.memory = memory

    if (memory) {
      memoryHistory.value.push(memory.usedJSHeapSize)
      if (memoryHistory.value.length > historyLength) {
        memoryHistory.value.shift()
      }
    }
  }

  // 开始监控
  function startMonitoring(): void {
    if (isMonitoring.value) return
    
    isMonitoring.value = true
    startTime.value = Date.now()
    
    fpsMonitor.start()
    updateMemory()
    memoryTimerId = setInterval(updateMemory, memoryInterval)
  }

  // 停止监控
  function stopMonitoring(): void {
    if (!isMonitoring.value) return
    
    isMonitoring.value = false
    fpsMonitor.stop()
    
    if (memoryTimerId) {
      clearInterval(memoryTimerId)
      memoryTimerId = null
    }
  }

  // 记录渲染
  function recordRender(): void {
    metrics.renderCount++
  }

  // 更新组件数量
  function updateComponentCount(count: number): void {
    metrics.componentCount = count
  }

  // 生成性能报告
  function generateReport(): PerformanceReport {
    const fps = fpsHistory.values
    const avgFps = fps.length > 0 ? Math.round(fps.reduce((a, b) => a + b, 0) / fps.length) : 0
    const minFps = fps.length > 0 ? Math.min(...fps) : 0
    const maxFps = fps.length > 0 ? Math.max(...fps) : 0
    const avgFrameTime = avgFps > 0 ? 1000 / avgFps : 0
    const maxFrameTime = minFps > 0 ? 1000 / minFps : 0

    // 分析内存趋势
    let memoryTrend: 'stable' | 'increasing' | 'decreasing' = 'stable'
    if (memoryHistory.value.length >= 10) {
      const recent = memoryHistory.value.slice(-10)
      const first = recent.slice(0, 5).reduce((a, b) => a + b, 0) / 5
      const last = recent.slice(-5).reduce((a, b) => a + b, 0) / 5
      const diff = (last - first) / first
      if (diff > 0.1) memoryTrend = 'increasing'
      else if (diff < -0.1) memoryTrend = 'decreasing'
    }

    // 生成警告和建议
    const warnings: string[] = []
    const suggestions: string[] = []

    if (avgFps < 30) {
      warnings.push('平均帧率低于 30 FPS，可能存在性能问题')
      suggestions.push('考虑减少同时渲染的组件数量')
      suggestions.push('启用虚拟渲染，只渲染可见区域')
    } else if (avgFps < 50) {
      warnings.push('平均帧率低于 50 FPS，体验可能不够流畅')
    }

    if (minFps < 20) {
      warnings.push('存在严重掉帧，最低帧率低于 20 FPS')
      suggestions.push('检查是否有复杂的计算或大量 DOM 操作')
    }

    if (memoryTrend === 'increasing') {
      warnings.push('内存使用持续增长，可能存在内存泄漏')
      suggestions.push('检查是否有未清理的事件监听器或定时器')
      suggestions.push('确保组件卸载时正确清理资源')
    }

    if (metrics.memory && metrics.memory.usedPercent > 80) {
      warnings.push('内存使用率超过 80%')
      suggestions.push('考虑优化数据结构或减少缓存')
    }

    if (metrics.componentCount > 100) {
      suggestions.push('组件数量较多，建议启用懒加载')
    }

    return {
      avgFps,
      minFps,
      maxFps,
      avgFrameTime,
      maxFrameTime,
      memoryTrend,
      warnings,
      suggestions,
      timestamp: Date.now(),
      duration: Date.now() - startTime.value
    }
  }

  // 重置统计
  function resetStats(): void {
    fpsHistory.values = []
    memoryHistory.value = []
    metrics.renderCount = 0
    startTime.value = Date.now()
  }

  // 性能等级
  const performanceLevel = computed(() => {
    if (metrics.fps >= 55) return 'excellent'
    if (metrics.fps >= 45) return 'good'
    if (metrics.fps >= 30) return 'fair'
    return 'poor'
  })

  // 性能等级颜色
  const performanceLevelColor = computed(() => {
    switch (performanceLevel.value) {
      case 'excellent': return '#18a058'
      case 'good': return '#2080f0'
      case 'fair': return '#f0a020'
      case 'poor': return '#d03050'
      default: return '#909399'
    }
  })

  // 生命周期
  onMounted(() => {
    // 可选：自动开始监控
  })

  onUnmounted(() => {
    stopMonitoring()
  })

  return {
    metrics,
    fpsHistory: computed(() => fpsHistory.values),
    memoryHistory,
    isMonitoring,
    performanceLevel,
    performanceLevelColor,
    startMonitoring,
    stopMonitoring,
    recordRender,
    updateComponentCount,
    generateReport,
    resetStats,
    formatBytes
  }
}

export default usePerformanceMonitor
