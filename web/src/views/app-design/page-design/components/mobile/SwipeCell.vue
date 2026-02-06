<template>
  <div
    ref="cellRef"
    class="swipe-cell"
    @touchstart="handleTouchStart"
    @touchmove="handleTouchMove"
    @touchend="handleTouchEnd"
  >
    <!-- 左侧操作按钮 -->
    <div ref="leftRef" class="swipe-cell-left" v-if="$slots.left">
      <slot name="left" />
    </div>
    
    <!-- 内容区域 -->
    <div
      class="swipe-cell-content"
      :style="{ transform: `translateX(${offset}px)` }"
      @click="handleContentClick"
    >
      <slot />
    </div>
    
    <!-- 右侧操作按钮 -->
    <div ref="rightRef" class="swipe-cell-right" v-if="$slots.right">
      <slot name="right" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'

type SwipePosition = 'left' | 'right' | 'cell'

interface Props {
  disabled?: boolean
  leftWidth?: number
  rightWidth?: number
  beforeClose?: (position: SwipePosition) => boolean | Promise<boolean>
  stopPropagation?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  disabled: false,
  leftWidth: 0,
  rightWidth: 0,
  stopPropagation: false
})

const emit = defineEmits<{
  (e: 'open', position: SwipePosition): void
  (e: 'close', position: SwipePosition): void
  (e: 'click', position: SwipePosition): void
}>()

const cellRef = ref<HTMLElement>()
const leftRef = ref<HTMLElement>()
const rightRef = ref<HTMLElement>()

const offset = ref(0)
const startX = ref(0)
const startOffset = ref(0)
const opened = ref<SwipePosition | null>(null)
const dragging = ref(false)

const leftWidth = computed(() => {
  if (props.leftWidth) return props.leftWidth
  return leftRef.value?.offsetWidth || 0
})

const rightWidth = computed(() => {
  if (props.rightWidth) return props.rightWidth
  return rightRef.value?.offsetWidth || 0
})

function handleTouchStart(e: TouchEvent) {
  if (props.disabled) return
  
  startX.value = e.touches[0].clientX
  startOffset.value = offset.value
  dragging.value = true
}

function handleTouchMove(e: TouchEvent) {
  if (props.disabled || !dragging.value) return
  
  const deltaX = e.touches[0].clientX - startX.value
  let newOffset = startOffset.value + deltaX
  
  // 限制滑动范围
  newOffset = Math.max(-rightWidth.value, Math.min(leftWidth.value, newOffset))
  offset.value = newOffset
  
  if (props.stopPropagation) {
    e.stopPropagation()
  }
}

function handleTouchEnd() {
  if (props.disabled || !dragging.value) return
  
  dragging.value = false
  const threshold = 0.3
  
  if (offset.value > leftWidth.value * threshold) {
    open('left')
  } else if (offset.value < -rightWidth.value * threshold) {
    open('right')
  } else {
    close('cell')
  }
}

async function open(position: 'left' | 'right') {
  if (props.beforeClose) {
    const result = await props.beforeClose(position)
    if (!result) {
      close('cell')
      return
    }
  }
  
  if (position === 'left') {
    offset.value = leftWidth.value
  } else {
    offset.value = -rightWidth.value
  }
  
  opened.value = position
  emit('open', position)
}

async function close(position: SwipePosition) {
  if (props.beforeClose && opened.value) {
    const result = await props.beforeClose(position)
    if (!result) return
  }
  
  offset.value = 0
  opened.value = null
  emit('close', position)
}

function handleContentClick() {
  if (opened.value) {
    close('cell')
  } else {
    emit('click', 'cell')
  }
}

// 暴露方法
defineExpose({
  open,
  close
})

// 点击外部关闭
function handleClickOutside(e: MouseEvent) {
  if (!cellRef.value?.contains(e.target as Node) && opened.value) {
    close('cell')
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.swipe-cell {
  position: relative;
  overflow: hidden;
  background: #fff;
}

.swipe-cell-content {
  position: relative;
  z-index: 1;
  background: #fff;
  transition: transform 0.3s;
}

.swipe-cell-left,
.swipe-cell-right {
  position: absolute;
  top: 0;
  bottom: 0;
  display: flex;
  align-items: stretch;
}

.swipe-cell-left {
  left: 0;
  transform: translateX(-100%);
}

.swipe-cell-right {
  right: 0;
  transform: translateX(100%);
}

/* 操作按钮样式 */
:deep(.swipe-action) {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 16px;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}

:deep(.swipe-action-delete) {
  background: #f5222d;
}

:deep(.swipe-action-edit) {
  background: #1890ff;
}

:deep(.swipe-action-collect) {
  background: #faad14;
}
</style>
