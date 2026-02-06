<template>
  <div class="image-viewer" :class="{ 'is-preview-mode': isPreviewMode }">
    <!-- 图片展示 -->
    <div 
      class="image-container"
      :style="containerStyle"
      @click="handleImageClick"
    >
      <img
        v-if="loaded && !error"
        ref="imageRef"
        :src="currentSrc"
        :alt="alt"
        :style="imageStyle"
        class="viewer-image"
        @load="handleLoad"
        @error="handleError"
      />
      
      <!-- 加载中 -->
      <div v-if="loading" class="image-loading">
        <n-spin size="medium" />
      </div>
      
      <!-- 加载失败 -->
      <div v-if="error" class="image-error">
        <n-icon size="48"><ImageOutline /></n-icon>
        <span>图片加载失败</span>
      </div>
      
      <!-- 懒加载占位 -->
      <div v-if="lazy && !loaded && !loading" class="image-placeholder">
        <n-icon size="48"><ImageOutline /></n-icon>
      </div>
    </div>

    <!-- 工具栏 -->
    <div v-if="showToolbar && loaded" class="image-toolbar">
      <n-space>
        <n-button size="small" @click="zoomIn">
          <template #icon><n-icon><AddOutline /></n-icon></template>
        </n-button>
        <n-button size="small" @click="zoomOut">
          <template #icon><n-icon><RemoveOutline /></n-icon></template>
        </n-button>
        <n-button size="small" @click="resetZoom">
          <template #icon><n-icon><RefreshOutline /></n-icon></template>
        </n-button>
        <n-button size="small" @click="rotateLeft">
          <template #icon><n-icon><ArrowUndoOutline /></n-icon></template>
        </n-button>
        <n-button size="small" @click="rotateRight">
          <template #icon><n-icon><ArrowRedoOutline /></n-icon></template>
        </n-button>
        <n-button v-if="downloadable" size="small" @click="downloadImage">
          <template #icon><n-icon><DownloadOutline /></n-icon></template>
        </n-button>
        <n-button v-if="previewable" size="small" @click="openPreview">
          <template #icon><n-icon><ExpandOutline /></n-icon></template>
        </n-button>
      </n-space>
    </div>

    <!-- 全屏预览 -->
    <n-modal v-model:show="showPreview" class="image-preview-modal">
      <div class="preview-container" @click.self="closePreview">
        <img
          :src="currentSrc"
          :alt="alt"
          :style="previewImageStyle"
          class="preview-image"
        />
        
        <!-- 预览工具栏 -->
        <div class="preview-toolbar">
          <n-space>
            <n-button circle @click="zoomIn">
              <template #icon><n-icon><AddOutline /></n-icon></template>
            </n-button>
            <n-button circle @click="zoomOut">
              <template #icon><n-icon><RemoveOutline /></n-icon></template>
            </n-button>
            <n-button circle @click="resetZoom">
              <template #icon><n-icon><RefreshOutline /></n-icon></template>
            </n-button>
            <n-button circle @click="rotateLeft">
              <template #icon><n-icon><ArrowUndoOutline /></n-icon></template>
            </n-button>
            <n-button circle @click="rotateRight">
              <template #icon><n-icon><ArrowRedoOutline /></n-icon></template>
            </n-button>
            <n-button circle @click="closePreview">
              <template #icon><n-icon><CloseOutline /></n-icon></template>
            </n-button>
          </n-space>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue';
import {
  ImageOutline,
  AddOutline,
  RemoveOutline,
  RefreshOutline,
  ArrowUndoOutline,
  ArrowRedoOutline,
  DownloadOutline,
  ExpandOutline,
  CloseOutline,
} from '@vicons/ionicons5';

interface Props {
  src: string;
  alt?: string;
  width?: string | number;
  height?: string | number;
  fit?: 'contain' | 'cover' | 'fill' | 'none' | 'scale-down';
  lazy?: boolean;
  previewable?: boolean;
  downloadable?: boolean;
  showToolbar?: boolean;
  zoomStep?: number;
  minZoom?: number;
  maxZoom?: number;
}

const props = withDefaults(defineProps<Props>(), {
  alt: '',
  width: '100%',
  height: 'auto',
  fit: 'contain',
  lazy: false,
  previewable: true,
  downloadable: true,
  showToolbar: true,
  zoomStep: 0.2,
  minZoom: 0.1,
  maxZoom: 5,
});

const emit = defineEmits<{
  (e: 'load'): void;
  (e: 'error'): void;
  (e: 'click'): void;
}>();

const imageRef = ref<HTMLImageElement>();
const loading = ref(false);
const loaded = ref(false);
const error = ref(false);
const showPreview = ref(false);
const isPreviewMode = ref(false);

// 变换状态
const scale = ref(1);
const rotation = ref(0);

// 懒加载观察器
let observer: IntersectionObserver | null = null;

const currentSrc = computed(() => {
  if (props.lazy && !loaded.value && !loading.value) {
    return '';
  }
  return props.src;
});

const containerStyle = computed(() => ({
  width: typeof props.width === 'number' ? `${props.width}px` : props.width,
  height: typeof props.height === 'number' ? `${props.height}px` : props.height,
}));

const imageStyle = computed(() => ({
  objectFit: props.fit,
  transform: `scale(${scale.value}) rotate(${rotation.value}deg)`,
  transition: 'transform 0.3s ease',
}));

const previewImageStyle = computed(() => ({
  transform: `scale(${scale.value}) rotate(${rotation.value}deg)`,
  transition: 'transform 0.3s ease',
  maxWidth: '90vw',
  maxHeight: '90vh',
}));

// 加载图片
function loadImage() {
  if (loaded.value || loading.value) return;
  
  loading.value = true;
  error.value = false;
  
  const img = new Image();
  img.src = props.src;
  
  img.onload = () => {
    loading.value = false;
    loaded.value = true;
    emit('load');
  };
  
  img.onerror = () => {
    loading.value = false;
    error.value = true;
    emit('error');
  };
}

// 处理图片加载
function handleLoad() {
  emit('load');
}

// 处理图片错误
function handleError() {
  error.value = true;
  emit('error');
}

// 处理图片点击
function handleImageClick() {
  emit('click');
  if (props.previewable) {
    openPreview();
  }
}

// 缩放操作
function zoomIn() {
  if (scale.value < props.maxZoom) {
    scale.value = Math.min(scale.value + props.zoomStep, props.maxZoom);
  }
}

function zoomOut() {
  if (scale.value > props.minZoom) {
    scale.value = Math.max(scale.value - props.zoomStep, props.minZoom);
  }
}

function resetZoom() {
  scale.value = 1;
  rotation.value = 0;
}

// 旋转操作
function rotateLeft() {
  rotation.value -= 90;
}

function rotateRight() {
  rotation.value += 90;
}

// 下载图片
function downloadImage() {
  const link = document.createElement('a');
  link.href = props.src;
  link.download = props.alt || 'image';
  link.click();
}

// 预览操作
function openPreview() {
  showPreview.value = true;
  isPreviewMode.value = true;
}

function closePreview() {
  showPreview.value = false;
  isPreviewMode.value = false;
  resetZoom();
}

// 初始化懒加载
function initLazyLoad() {
  if (!props.lazy) {
    loadImage();
    return;
  }
  
  observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        loadImage();
        observer?.disconnect();
      }
    });
  }, {
    rootMargin: '50px',
  });
  
  const container = imageRef.value?.parentElement;
  if (container) {
    observer.observe(container);
  }
}

onMounted(() => {
  initLazyLoad();
});

onUnmounted(() => {
  observer?.disconnect();
});

watch(() => props.src, () => {
  loaded.value = false;
  error.value = false;
  loadImage();
});

// 暴露方法
defineExpose({
  zoomIn,
  zoomOut,
  resetZoom,
  rotateLeft,
  rotateRight,
  openPreview,
  closePreview,
});
</script>

<style scoped lang="scss">
.image-viewer {
  position: relative;
  display: inline-block;
}

.image-container {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: var(--n-color-modal);
  border-radius: 4px;
  cursor: pointer;
}

.viewer-image {
  max-width: 100%;
  max-height: 100%;
}

.image-loading,
.image-error,
.image-placeholder {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: var(--n-text-color-3);
}

.image-toolbar {
  position: absolute;
  bottom: 8px;
  left: 50%;
  transform: translateX(-50%);
  padding: 4px 8px;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 4px;
  opacity: 0;
  transition: opacity 0.3s;
}

.image-viewer:hover .image-toolbar {
  opacity: 1;
}

.preview-container {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.85);
  z-index: 9999;
}

.preview-image {
  object-fit: contain;
}

.preview-toolbar {
  position: fixed;
  bottom: 40px;
  left: 50%;
  transform: translateX(-50%);
  padding: 8px 16px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  backdrop-filter: blur(10px);
}
</style>
