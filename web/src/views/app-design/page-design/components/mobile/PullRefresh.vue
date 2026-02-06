<template>
  <div
    ref="containerRef"
    class="pull-refresh-container"
    @touchstart="handleTouchStart"
    @touchmove="handleTouchMove"
    @touchend="handleTouchEnd"
  >
    <!-- 下拉提示区域 -->
    <div
      class="pull-refresh-track"
      :style="{ transform: `translateY(${pullDistance}px)` }"
    >
      <div class="pull-refresh-head" :style="{ height: `${headHeight}px` }">
        <div class="pull-refresh-text">
          <n-spin v-if="status === 'loading'" :size="20" />
          <n-icon v-else :component="ArrowDownOutline" :size="20" :class="{ rotated: status === 'loosing' }" />
          <span class="status-text">{{ statusText }}</span>
        </div>
      </div>
      
      <!-- 内容区域 -->
      <div class="pull-refresh-content">
        <slot />
      </div>
    </div>
    
    <!-- 成功提示 -->
    <transition name="fade">
      <div v-if="showSuccess" class="pull-refresh-success">
        <n-icon :component="CheckmarkCircleOutline" :size="16" />
        <span>{{ successText }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { NIcon, NSpin } from 'naive-ui'
import { ArrowDownOutline, CheckmarkCircleOutline } from '@vicons/ionicons5'

type PullStatus = 'normal' | 'pulling' | 'loosing' | 'loading' | 'success'

interface Props {
  modelValue?: boolean
  pullingText?: string
  loosingText?: string
  loadingText?: string
  successText?: string
  successDuration?: number
  headHeight?: number
  threshold?: number
  disabled?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: false,
  pullingText: '下拉刷新',
  loosingText: '释放刷新',
  loadingText: '加载中...',
  successText: '刷新成功',
  successDuration: 500,
  headHeight: 50,
  threshold: 50,
  disabled: false
})

const emit = defineEmits<{
  (e: 'update:modelValue', value: boolean): void
  (e: 'refresh'): void
}>()

const containerRef = ref<HTMLElement>()
const status = ref<PullStatus>('normal')
const pullDistance = ref(0)
const startY = ref(0)
const showSuccess = ref(false)

const statusText = computed(() => {
  switch (status.value) {
    case 'pulling': return props.pullingText
    case 'loosing': return props.loosingText
    case 'loading': return props.loadingText
    case 'success': return props.successText
    default: return ''
  }
})

watch(() => props.modelValue, (loading) => {
  if (!loading && status.value === 'loading') {
    status.value = 'success'
    showSuccess.value = true
    setTimeout(() => {
      showSuccess.value = false
      status.value = 'normal'
      pullDistance.value = 0
    }, props.successDuration)
  }
})

function getScrollTop() {
  return containerRef.value?.scrollTop || 0
}

function handleTouchStart(e: TouchEvent) {
  if (props.disabled || status.value === 'loading') return
  if (getScrollTop() > 0) return
  startY.value = e.touches[0].clientY
}

function handleTouchMove(e: TouchEvent) {
  if (props.disabled || status.value === 'loading') return
  if (getScrollTop() > 0) return
  
  const deltaY = e.touches[0].clientY - startY.value
  if (deltaY <= 0) return
  
  // 阻尼效果
  const distance = Math.min(deltaY * 0.5, props.headHeight * 2)
  pullDistance.value = distance
  
  if (distance >= props.threshold) {
    status.value = 'loosing'
  } else {
    status.value = 'pulling'
  }
  
  e.preventDefault()
}

function handleTouchEnd() {
  if (props.disabled || status.value === 'loading') return
  
  if (status.value === 'loosing') {
    status.value = 'loading'
    pullDistance.value = props.headHeight
    emit('update:modelValue', true)
    emit('refresh')
  } else {
    status.value = 'normal'
    pullDistance.value = 0
  }
}
</script>

<style scoped>
.pull-refresh-container {
  position: relative;
  overflow: hidden;
  height: 100%;
}

.pull-refresh-track {
  position: relative;
  transition: transform 0.3s;
}

.pull-refresh-head {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  transform: translateY(-100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.pull-refresh-text {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
  font-size: 14px;
}

.pull-refresh-text .n-icon {
  transition: transform 0.3s;
}

.pull-refresh-text .n-icon.rotated {
  transform: rotate(180deg);
}

.status-text {
  white-space: nowrap;
}

.pull-refresh-content {
  min-height: 100%;
}

.pull-refresh-success {
  position: fixed;
  top: 50px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  border-radius: 4px;
  font-size: 14px;
  z-index: 1000;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
