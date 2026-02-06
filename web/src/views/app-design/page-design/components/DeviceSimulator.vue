<template>
  <div class="device-simulator" :class="{ 'show-frame': showFrame }">
    <!-- 设备外框 -->
    <div
      v-if="showFrame && device"
      class="device-frame"
      :class="[`device-${device.type}`, orientation]"
      :style="frameStyle"
    >
      <!-- 设备顶部（刘海/听筒） -->
      <div class="device-notch" v-if="device.type === 'mobile'" />
      
      <!-- 屏幕区域 -->
      <div class="device-screen" :style="screenStyle">
        <iframe
          ref="iframeRef"
          :src="previewUrl"
          :style="iframeStyle"
          frameborder="0"
          @load="handleIframeLoad"
        />
      </div>
      
      <!-- 设备底部（Home 键） -->
      <div class="device-home" v-if="device.type === 'mobile'" />
    </div>
    
    <!-- 无外框模式 -->
    <div v-else class="preview-container" :style="containerStyle">
      <iframe
        ref="iframeRef"
        :src="previewUrl"
        :style="iframeStyle"
        frameborder="0"
        @load="handleIframeLoad"
      />
    </div>
    
    <!-- 尺寸标注 -->
    <div class="size-indicator" v-if="showSizeIndicator">
      {{ displayWidth }} × {{ displayHeight }}
      <span v-if="device" class="device-name">{{ device.name }}</span>
    </div>
    
    <!-- 二维码预览 -->
    <n-modal v-model:show="showQRCode" preset="card" title="手机扫码预览" style="width: 320px">
      <div class="qr-code-container">
        <canvas ref="qrCanvasRef" />
        <p class="qr-tip">使用手机扫描二维码在真机上预览</p>
        <n-input v-model:value="previewUrl" readonly size="small">
          <template #suffix>
            <n-button text @click="copyUrl">
              <n-icon :component="CopyOutline" />
            </n-button>
          </template>
        </n-input>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { NModal, NInput, NButton, NIcon, useMessage } from 'naive-ui'
import { CopyOutline } from '@vicons/ionicons5'
import QRCode from 'qrcode'
import type { DevicePreset } from '../types/responsive'

interface Props {
  previewUrl: string
  device?: DevicePreset | null
  width: number
  height: number
  scale: number
  orientation: 'portrait' | 'landscape'
  showFrame?: boolean
  showSizeIndicator?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  device: null,
  scale: 1,
  orientation: 'portrait',
  showFrame: true,
  showSizeIndicator: true
})

const emit = defineEmits<{
  (e: 'load'): void
}>()

const message = useMessage()
const iframeRef = ref<HTMLIFrameElement>()
const qrCanvasRef = ref<HTMLCanvasElement>()
const showQRCode = ref(false)

// 计算显示尺寸
const displayWidth = computed(() => {
  if (props.device) {
    return props.orientation === 'landscape' ? props.device.height : props.device.width
  }
  return props.width
})

const displayHeight = computed(() => {
  if (props.device) {
    return props.orientation === 'landscape' ? props.device.width : props.device.height
  }
  return props.height
})

// 设备外框样式
const frameStyle = computed(() => ({
  transform: `scale(${props.scale})`,
  transformOrigin: 'top center'
}))

// 屏幕样式
const screenStyle = computed(() => ({
  width: `${displayWidth.value}px`,
  height: `${displayHeight.value}px`
}))

// 容器样式（无外框模式）
const containerStyle = computed(() => ({
  width: `${displayWidth.value * props.scale}px`,
  height: `${displayHeight.value * props.scale}px`
}))

// iframe 样式
const iframeStyle = computed(() => ({
  width: `${displayWidth.value}px`,
  height: `${displayHeight.value}px`,
  transform: props.showFrame ? 'none' : `scale(${props.scale})`,
  transformOrigin: 'top left'
}))

function handleIframeLoad() {
  emit('load')
  
  // 注入移动端 viewport meta
  if (iframeRef.value?.contentDocument) {
    const doc = iframeRef.value.contentDocument
    let viewport = doc.querySelector('meta[name="viewport"]')
    if (!viewport) {
      viewport = doc.createElement('meta')
      viewport.setAttribute('name', 'viewport')
      doc.head.appendChild(viewport)
    }
    viewport.setAttribute('content', 'width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no')
  }
}

// 生成二维码
async function generateQRCode() {
  if (!qrCanvasRef.value) return
  
  try {
    await QRCode.toCanvas(qrCanvasRef.value, props.previewUrl, {
      width: 200,
      margin: 2,
      color: {
        dark: '#000',
        light: '#fff'
      }
    })
  } catch (err) {
    console.error('生成二维码失败:', err)
  }
}

// 显示二维码
function showQRCodeModal() {
  showQRCode.value = true
  nextTick(generateQRCode)
}

// 复制链接
function copyUrl() {
  navigator.clipboard.writeText(props.previewUrl)
  message.success('链接已复制')
}

// 刷新预览
function refresh() {
  if (iframeRef.value) {
    iframeRef.value.src = props.previewUrl
  }
}

// 模拟手势
function simulateGesture(type: 'tap' | 'swipe' | 'pinch', options?: any) {
  if (!iframeRef.value?.contentWindow) return
  
  const event = new CustomEvent('simulate-gesture', {
    detail: { type, options }
  })
  iframeRef.value.contentWindow.dispatchEvent(event)
}

// 暴露方法
defineExpose({
  showQRCodeModal,
  refresh,
  simulateGesture
})

watch(() => props.previewUrl, () => {
  if (showQRCode.value) {
    nextTick(generateQRCode)
  }
})
</script>

<style scoped>
.device-simulator {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  background: #f5f5f5;
  min-height: 100%;
}

.device-frame {
  position: relative;
  background: #1a1a1a;
  border-radius: 40px;
  padding: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
}

.device-frame.device-mobile {
  border-radius: 40px;
  padding: 60px 12px;
}

.device-frame.device-tablet {
  border-radius: 20px;
  padding: 20px;
}

.device-frame.device-desktop {
  border-radius: 8px;
  padding: 8px;
  background: #333;
}

.device-frame.landscape {
  /* 横屏时旋转 */
}

.device-notch {
  position: absolute;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 30px;
  background: #000;
  border-radius: 0 0 20px 20px;
  z-index: 10;
}

.device-home {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  width: 120px;
  height: 5px;
  background: #333;
  border-radius: 3px;
}

.device-screen {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
}

.preview-container {
  background: #fff;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  border-radius: 4px;
  overflow: hidden;
}

.preview-container iframe,
.device-screen iframe {
  display: block;
  border: none;
}

.size-indicator {
  margin-top: 16px;
  padding: 8px 16px;
  background: rgba(0, 0, 0, 0.6);
  color: #fff;
  border-radius: 4px;
  font-size: 12px;
}

.device-name {
  margin-left: 8px;
  opacity: 0.7;
}

.qr-code-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.qr-code-container canvas {
  border: 1px solid #eee;
  border-radius: 4px;
}

.qr-tip {
  color: #666;
  font-size: 12px;
  margin: 0;
}
</style>
