/**
 * 状态管理优化 Composable
 * 实现状态分片、选择性更新、防抖/节流
 */

import { ref, shallowRef, computed, watch, type Ref, type WatchSource } from 'vue'

// 状态分片配置
export interface ShardConfig {
  key: string
  selector: (state: any) => any
  equals?: (a: any, b: any) => boolean
}

// 防抖/节流配置
export interface ThrottleOptions {
  leading?: boolean
  trailing?: boolean
}

/**
 * 浅比较
 */
function shallowEqual(a: any, b: any): boolean {
  if (a === b) return true
  if (typeof a !== 'object' || typeof b !== 'object') return false
  if (a === null || b === null) return false
  
  const keysA = Object.keys(a)
  const keysB = Object.keys(b)
  
  if (keysA.length !== keysB.length) return false
  
  for (const key of keysA) {
    if (a[key] !== b[key]) return false
  }
  
  return true
}

/**
 * 创建防抖函数
 */
export function debounce<T extends (...args: any[]) => any>(
  fn: T,
  delay: number
): T & { cancel: () => void; flush: () => void } {
  let timeoutId: ReturnType<typeof setTimeout> | null = null
  let lastArgs: Parameters<T> | null = null

  const debounced = ((...args: Parameters<T>) => {
    lastArgs = args
    if (timeoutId) clearTimeout(timeoutId)
    timeoutId = setTimeout(() => {
      fn(...args)
      timeoutId = null
      lastArgs = null
    }, delay)
  }) as T & { cancel: () => void; flush: () => void }

  debounced.cancel = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
      lastArgs = null
    }
  }

  debounced.flush = () => {
    if (timeoutId && lastArgs) {
      clearTimeout(timeoutId)
      fn(...lastArgs)
      timeoutId = null
      lastArgs = null
    }
  }

  return debounced
}

/**
 * 创建节流函数
 */
export function throttle<T extends (...args: any[]) => any>(
  fn: T,
  limit: number,
  options: ThrottleOptions = {}
): T & { cancel: () => void } {
  const { leading = true, trailing = true } = options
  let lastCall = 0
  let timeoutId: ReturnType<typeof setTimeout> | null = null
  let lastArgs: Parameters<T> | null = null

  const throttled = ((...args: Parameters<T>) => {
    const now = Date.now()
    
    if (!lastCall && !leading) {
      lastCall = now
    }

    const remaining = limit - (now - lastCall)

    if (remaining <= 0) {
      if (timeoutId) {
        clearTimeout(timeoutId)
        timeoutId = null
      }
      lastCall = now
      fn(...args)
    } else if (trailing && !timeoutId) {
      lastArgs = args
      timeoutId = setTimeout(() => {
        lastCall = leading ? Date.now() : 0
        timeoutId = null
        if (lastArgs) {
          fn(...lastArgs)
          lastArgs = null
        }
      }, remaining)
    }
  }) as T & { cancel: () => void }

  throttled.cancel = () => {
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
    lastCall = 0
    lastArgs = null
  }

  return throttled
}

/**
 * 创建状态分片
 */
export function createStateShard<S, T>(
  state: Ref<S>,
  selector: (state: S) => T,
  equals: (a: T, b: T) => boolean = shallowEqual
): Ref<T> {
  const shard = shallowRef<T>(selector(state.value))

  watch(
    state,
    (newState) => {
      const newValue = selector(newState)
      if (!equals(shard.value, newValue)) {
        shard.value = newValue
      }
    },
    { deep: true }
  )

  return shard as Ref<T>
}

/**
 * 批量更新管理器
 */
export function createBatchUpdater<T>(
  applyUpdate: (updates: T[]) => void,
  options: { maxBatchSize?: number; maxWaitMs?: number } = {}
) {
  const { maxBatchSize = 100, maxWaitMs = 16 } = options
  
  let pendingUpdates: T[] = []
  let timeoutId: ReturnType<typeof setTimeout> | null = null
  let rafId: number | null = null

  function flush(): void {
    if (pendingUpdates.length === 0) return
    
    const updates = pendingUpdates
    pendingUpdates = []
    
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
    if (rafId) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
    
    applyUpdate(updates)
  }

  function scheduleFlush(): void {
    if (rafId) return
    
    rafId = requestAnimationFrame(() => {
      rafId = null
      flush()
    })
    
    // 备用超时
    if (!timeoutId) {
      timeoutId = setTimeout(flush, maxWaitMs)
    }
  }

  function add(update: T): void {
    pendingUpdates.push(update)
    
    if (pendingUpdates.length >= maxBatchSize) {
      flush()
    } else {
      scheduleFlush()
    }
  }

  function cancel(): void {
    pendingUpdates = []
    if (timeoutId) {
      clearTimeout(timeoutId)
      timeoutId = null
    }
    if (rafId) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  return { add, flush, cancel, pending: () => pendingUpdates.length }
}

/**
 * useStateOptimization Hook
 */
export function useStateOptimization<S extends object>(initialState: S) {
  const state = ref<S>(initialState) as Ref<S>
  const shards = new Map<string, Ref<any>>()

  // 创建分片
  function createShard<T>(key: string, selector: (state: S) => T): Ref<T> {
    if (shards.has(key)) {
      return shards.get(key) as Ref<T>
    }
    const shard = createStateShard(state, selector)
    shards.set(key, shard)
    return shard
  }

  // 获取分片
  function getShard<T>(key: string): Ref<T> | undefined {
    return shards.get(key) as Ref<T> | undefined
  }

  // 选择性更新
  function selectiveUpdate(path: string[], value: any): void {
    const newState = { ...state.value } as any
    let current = newState
    
    for (let i = 0; i < path.length - 1; i++) {
      current[path[i]] = { ...current[path[i]] }
      current = current[path[i]]
    }
    
    current[path[path.length - 1]] = value
    state.value = newState
  }

  // 批量更新
  const batchUpdater = createBatchUpdater<{ path: string[]; value: any }>(
    (updates) => {
      const newState = { ...state.value } as any
      
      for (const { path, value } of updates) {
        let current = newState
        for (let i = 0; i < path.length - 1; i++) {
          if (current[path[i]] === newState[path[i]]) {
            current[path[i]] = { ...current[path[i]] }
          }
          current = current[path[i]]
        }
        current[path[path.length - 1]] = value
      }
      
      state.value = newState
    }
  )

  // 防抖更新
  function createDebouncedUpdate(delay: number = 300) {
    return debounce((path: string[], value: any) => {
      selectiveUpdate(path, value)
    }, delay)
  }

  // 节流更新
  function createThrottledUpdate(limit: number = 100) {
    return throttle((path: string[], value: any) => {
      selectiveUpdate(path, value)
    }, limit)
  }

  return {
    state,
    createShard,
    getShard,
    selectiveUpdate,
    batchUpdate: batchUpdater.add,
    flushBatch: batchUpdater.flush,
    createDebouncedUpdate,
    createThrottledUpdate
  }
}

/**
 * useDebouncedRef - 防抖响应式引用
 */
export function useDebouncedRef<T>(value: T, delay: number = 300): Ref<T> {
  const debouncedValue = ref<T>(value) as Ref<T>
  const immediateValue = ref<T>(value) as Ref<T>

  const updateDebounced = debounce((newValue: T) => {
    debouncedValue.value = newValue
  }, delay)

  watch(immediateValue, (newValue) => {
    updateDebounced(newValue)
  })

  return computed({
    get: () => debouncedValue.value,
    set: (newValue) => {
      immediateValue.value = newValue
    }
  }) as Ref<T>
}

/**
 * useThrottledRef - 节流响应式引用
 */
export function useThrottledRef<T>(value: T, limit: number = 100): Ref<T> {
  const throttledValue = ref<T>(value) as Ref<T>
  const immediateValue = ref<T>(value) as Ref<T>

  const updateThrottled = throttle((newValue: T) => {
    throttledValue.value = newValue
  }, limit)

  watch(immediateValue, (newValue) => {
    updateThrottled(newValue)
  })

  return computed({
    get: () => throttledValue.value,
    set: (newValue) => {
      immediateValue.value = newValue
    }
  }) as Ref<T>
}

export default useStateOptimization
