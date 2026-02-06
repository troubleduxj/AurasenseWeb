<template>
  <div class="responsive-panel">
    <!-- 断点选择器 -->
    <div class="panel-section">
      <div class="section-title">断点预览</div>
      <div class="breakpoint-selector">
        <n-tooltip v-for="bp in breakpoints" :key="bp.key" :delay="300">
          <template #trigger>
            <div
              class="breakpoint-item"
              :class="{ active: currentBreakpoint === bp.key }"
              @click="handleBreakpointClick(bp.key)"
            >
              <n-icon :component="getBreakpointIcon(bp.icon)" :size="20" />
              <span class="bp-label">{{ bp.name }}</span>
            </div>
          </template>
          {{ bp.description }} ({{ bp.minWidth }}px - {{ bp.maxWidth === Infinity ? '∞' : bp.maxWidth + 'px' }})
        </n-tooltip>
      </div>
    </div>

    <!-- 设备选择器 -->
    <div class="panel-section">
      <div class="section-title">设备预览</div>
      <n-select
        v-model:value="selectedDevice"
        :options="deviceOptions"
        placeholder="选择设备"
        clearable
        @update:value="handleDeviceChange"
      />
    </div>

    <!-- 自定义尺寸 -->
    <div class="panel-section">
      <div class="section-title">自定义尺寸</div>
      <div class="size-inputs">
        <n-input-number
          v-model:value="customWidth"
          :min="320"
          :max="2560"
          size="small"
          @update:value="handleSizeChange"
        >
          <template #prefix>W</template>
        </n-input-number>
        <span class="size-separator">×</span>
        <n-input-number
          v-model:value="customHeight"
          :min="480"
          :max="1600"
          size="small"
          @update:value="handleSizeChange"
        >
          <template #prefix>H</template>
        </n-input-number>
      </div>
    </div>

    <!-- 方向切换 -->
    <div class="panel-section">
      <div class="section-title">屏幕方向</div>
      <n-radio-group v-model:value="orientation" @update:value="handleOrientationChange">
        <n-radio-button value="portrait">
          <n-icon :component="PhonePortraitOutline" />
          竖屏
        </n-radio-button>
        <n-radio-button value="landscape">
          <n-icon :component="PhoneLandscapeOutline" />
          横屏
        </n-radio-button>
      </n-radio-group>
    </div>

    <!-- 缩放控制 -->
    <div class="panel-section">
      <div class="section-title">缩放比例</div>
      <div class="scale-control">
        <n-slider
          v-model:value="scale"
          :min="25"
          :max="200"
          :step="25"
          :format-tooltip="(v) => `${v}%`"
          @update:value="handleScaleChange"
        />
        <span class="scale-value">{{ scale }}%</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { NIcon, NTooltip, NSelect, NInputNumber, NRadioGroup, NRadioButton, NSlider } from 'naive-ui'
import {
  PhonePortraitOutline,
  PhoneLandscapeOutline,
  TabletPortraitOutline,
  TabletLandscapeOutline,
  LaptopOutline,
  DesktopOutline
} from '@vicons/ionicons5'
import type { BreakpointKey, DevicePreset } from '../types/responsive'
import { BREAKPOINTS, DEVICE_PRESETS } from '../types/responsive'

interface Props {
  currentBreakpoint: BreakpointKey
  currentDevice: DevicePreset | null
  previewWidth: number
  previewHeight: number
  previewOrientation: 'portrait' | 'landscape'
  previewScale: number
}

const props = defineProps<Props>()

const emit = defineEmits<{
  (e: 'update:breakpoint', value: BreakpointKey): void
  (e: 'update:device', value: DevicePreset | null): void
  (e: 'update:size', width: number, height: number): void
  (e: 'update:orientation', value: 'portrait' | 'landscape'): void
  (e: 'update:scale', value: number): void
}>()

const breakpoints = BREAKPOINTS

const customWidth = ref(props.previewWidth)
const customHeight = ref(props.previewHeight)
const orientation = ref(props.previewOrientation)
const scale = ref(props.previewScale * 100)
const selectedDevice = ref<string | null>(props.currentDevice?.name || null)

// 设备选项
const deviceOptions = computed(() => {
  const groups = [
    { type: 'mobile', label: '手机' },
    { type: 'tablet', label: '平板' },
    { type: 'desktop', label: '桌面' }
  ]
  
  return groups.map(group => ({
    type: 'group',
    label: group.label,
    key: group.type,
    children: DEVICE_PRESETS
      .filter(d => d.type === group.type)
      .map(d => ({
        label: `${d.name} (${d.width}×${d.height})`,
        value: d.name
      }))
  }))
})

// 获取断点图标
function getBreakpointIcon(iconName: string) {
  const iconMap: Record<string, any> = {
    'phone-portrait': PhonePortraitOutline,
    'phone-landscape': PhoneLandscapeOutline,
    'tablet-portrait': TabletPortraitOutline,
    'tablet-landscape': TabletLandscapeOutline,
    'laptop': LaptopOutline,
    'desktop': DesktopOutline
  }
  return iconMap[iconName] || PhonePortraitOutline
}

function handleBreakpointClick(key: BreakpointKey) {
  emit('update:breakpoint', key)
  selectedDevice.value = null
}

function handleDeviceChange(deviceName: string | null) {
  const device = deviceName ? DEVICE_PRESETS.find(d => d.name === deviceName) || null : null
  emit('update:device', device)
}

function handleSizeChange() {
  emit('update:size', customWidth.value, customHeight.value)
}

function handleOrientationChange(value: 'portrait' | 'landscape') {
  emit('update:orientation', value)
}

function handleScaleChange(value: number) {
  emit('update:scale', value / 100)
}

// 同步外部属性变化
watch(() => props.previewWidth, (val) => { customWidth.value = val })
watch(() => props.previewHeight, (val) => { customHeight.value = val })
watch(() => props.previewOrientation, (val) => { orientation.value = val })
watch(() => props.previewScale, (val) => { scale.value = val * 100 })
watch(() => props.currentDevice, (val) => { selectedDevice.value = val?.name || null })
</script>

<style scoped>
.responsive-panel {
  padding: 12px;
}

.panel-section {
  margin-bottom: 16px;
}

.section-title {
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

.breakpoint-selector {
  display: flex;
  gap: 4px;
}

.breakpoint-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px 4px;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

.breakpoint-item:hover {
  border-color: #18a058;
  background: #f0faf5;
}

.breakpoint-item.active {
  border-color: #18a058;
  background: #18a058;
  color: #fff;
}

.bp-label {
  font-size: 10px;
  margin-top: 4px;
}

.size-inputs {
  display: flex;
  align-items: center;
  gap: 8px;
}

.size-separator {
  color: #999;
}

.scale-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.scale-control .n-slider {
  flex: 1;
}

.scale-value {
  font-size: 12px;
  color: #666;
  min-width: 40px;
  text-align: right;
}
</style>
