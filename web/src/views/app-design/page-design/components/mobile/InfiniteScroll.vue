<template>
  <div ref="containerRef" class="infinite-scroll-container" @scroll="handleScroll">
    <!-- 内容区域 -->
    <div class="infinite-scroll-content">
      <slot />
    </div>
    
    <!-- 加载状态 -->
    <div class="infinite-scroll-footer">
      <template v-if="loading">
        <n-spin :size="20" />
        <span class="loading-text">{{ loadingText }}</span>
      </template>
      <template v-else-if="finished">
        <span class="finished-text">{{ finishedText }}</span>
      </template>
      <template v-else-if="error">
        <span class="error-text" @click="handleRetry">{{ errorText }}</span>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { NSpin } from 'naive-ui'

interface Props {
  loading?: boolean
  finished?: boolean
  error?: boolean
  loadingText?: string
  finishedText?: string
  errorText?: string
  offset?: number
  immediateCheck?: boolean
  disabled?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  loading: false,
  finished: false,
  error: false,
  loadingText: '加载中...',
  finishedText: '没有更多了',
  errorText: '加载失败，点击重试',
  offset: 100,
  immediateCheck: true,
  disabled: false
})

const emit = defineEmits<{
  (e: 'load'): void
  (e: 'retry'): void
}>()

const containerRef = ref<HTMLElement>()

function checkLoad() {
  if (props.loading || props.finished || props.error || props.disabled) return
  
  const container = containerRef.value
  if (!container) return
  
  const { scrollTop, scrollHeight, clientHeight } = container
  const remainingDistance = scrollHeight - scrollTop - clientHeight
  
  if (remainingDistance <= props.offset) {
    emit('load')
  }
}

function handleScroll() {
  checkLoad()
}

function handleRetry() {
  emit('retry')
}

// 监听 loading 变化，加载完成后检查是否需要继续加载
watch(() => props.loading, (loading) => {
  if (!loading) {
    // 延迟检查，等待 DOM 更新
    setTimeout(checkLoad, 100)
  }
})

onMounted(() => {
  if (props.immediateCheck) {
    checkLoad()
  }
})
</script>

<style scoped>
.infinite-scroll-container {
  height: 100%;
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
}

.infinite-scroll-content {
  min-height: 100%;
}

.infinite-scroll-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 16px;
  color: #999;
  font-size: 14px;
}

.loading-text,
.finished-text {
  color: #999;
}

.error-text {
  color: #f5222d;
  cursor: pointer;
}

.error-text:active {
  opacity: 0.7;
}
</style>
