<template>
  <div class="qrcode-component" :style="containerStyle">
    <!-- 二维码/条形码画布 -->
    <canvas ref="canvasRef" class="qrcode-canvas" />
    
    <!-- Logo (仅二维码) -->
    <img
      v-if="type === 'qrcode' && logo"
      :src="logo"
      class="qrcode-logo"
      :style="logoStyle"
    />
    
    <!-- 加载状态 -->
    <div v-if="loading" class="qrcode-loading">
      <n-spin size="small" />
    </div>
    
    <!-- 错误状态 -->
    <div v-if="error" class="qrcode-error">
      <n-icon><AlertCircleOutline /></n-icon>
      <span>生成失败</span>
    </div>
    
    <!-- 工具栏 -->
    <div v-if="showToolbar && !loading && !error" class="qrcode-toolbar">
      <n-button size="small" @click="downloadImage('png')">
        <template #icon><n-icon><DownloadOutline /></n-icon></template>
        PNG
      </n-button>
      <n-button size="small" @click="downloadImage('jpeg')">
        <template #icon><n-icon><DownloadOutline /></n-icon></template>
        JPG
      </n-button>
      <n-button size="small" @click="copyToClipboard">
        <template #icon><n-icon><CopyOutline /></n-icon></template>
        复制
      </n-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue';
import { AlertCircleOutline, DownloadOutline, CopyOutline } from '@vicons/ionicons5';

interface Props {
  value: string;
  type?: 'qrcode' | 'barcode';
  size?: number;
  color?: string;
  backgroundColor?: string;
  logo?: string;
  logoSize?: number;
  errorCorrectionLevel?: 'L' | 'M' | 'Q' | 'H';
  margin?: number;
  showToolbar?: boolean;
  // 条形码特有属性
  barcodeFormat?: string;
  barcodeHeight?: number;
  displayValue?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  value: '',
  type: 'qrcode',
  size: 200,
  color: '#000000',
  backgroundColor: '#ffffff',
  logo: '',
  logoSize: 40,
  errorCorrectionLevel: 'M',
  margin: 4,
  showToolbar: false,
  barcodeFormat: 'CODE128',
  barcodeHeight: 80,
  displayValue: true,
});

const emit = defineEmits<{
  (e: 'generated'): void;
  (e: 'error', error: Error): void;
}>();

const canvasRef = ref<HTMLCanvasElement>();
const loading = ref(false);
const error = ref(false);

const containerStyle = computed(() => ({
  width: `${props.size}px`,
  height: props.type === 'barcode' ? 'auto' : `${props.size}px`,
}));

const logoStyle = computed(() => ({
  width: `${props.logoSize}px`,
  height: `${props.logoSize}px`,
}));

// 生成二维码
async function generateQRCode() {
  if (!canvasRef.value || !props.value) return;
  
  loading.value = true;
  error.value = false;
  
  try {
    const canvas = canvasRef.value;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Canvas context not available');
    
    // 设置画布大小
    canvas.width = props.size;
    canvas.height = props.size;
    
    // 使用简单的二维码生成算法（实际项目中应使用 qrcode 库）
    // 这里使用 Canvas API 绘制一个占位图案
    ctx.fillStyle = props.backgroundColor;
    ctx.fillRect(0, 0, props.size, props.size);
    
    // 绘制二维码图案（简化版本）
    const moduleCount = 25; // 二维码模块数
    const moduleSize = (props.size - props.margin * 2) / moduleCount;
    
    ctx.fillStyle = props.color;
    
    // 生成伪随机图案（基于value的hash）
    const hash = hashCode(props.value);
    for (let row = 0; row < moduleCount; row++) {
      for (let col = 0; col < moduleCount; col++) {
        // 定位图案（三个角）
        if (isPositionPattern(row, col, moduleCount)) {
          ctx.fillRect(
            props.margin + col * moduleSize,
            props.margin + row * moduleSize,
            moduleSize,
            moduleSize
          );
        } else {
          // 数据区域
          const index = row * moduleCount + col;
          if ((hash >> (index % 32)) & 1) {
            ctx.fillRect(
              props.margin + col * moduleSize,
              props.margin + row * moduleSize,
              moduleSize,
              moduleSize
            );
          }
        }
      }
    }
    
    loading.value = false;
    emit('generated');
  } catch (err) {
    loading.value = false;
    error.value = true;
    emit('error', err as Error);
  }
}

// 生成条形码
async function generateBarcode() {
  if (!canvasRef.value || !props.value) return;
  
  loading.value = true;
  error.value = false;
  
  try {
    const canvas = canvasRef.value;
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Canvas context not available');
    
    // 设置画布大小
    canvas.width = props.size;
    canvas.height = props.barcodeHeight + (props.displayValue ? 20 : 0);
    
    // 绘制背景
    ctx.fillStyle = props.backgroundColor;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // 绘制条形码（简化版本）
    ctx.fillStyle = props.color;
    const barWidth = 2;
    const pattern = generateBarcodePattern(props.value);
    let x = props.margin;
    
    for (const bar of pattern) {
      if (bar === '1') {
        ctx.fillRect(x, 0, barWidth, props.barcodeHeight);
      }
      x += barWidth;
    }
    
    // 绘制文本
    if (props.displayValue) {
      ctx.font = '12px monospace';
      ctx.textAlign = 'center';
      ctx.fillText(props.value, canvas.width / 2, props.barcodeHeight + 15);
    }
    
    loading.value = false;
    emit('generated');
  } catch (err) {
    loading.value = false;
    error.value = true;
    emit('error', err as Error);
  }
}

// 辅助函数：字符串哈希
function hashCode(str: string): number {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    const char = str.charCodeAt(i);
    hash = ((hash << 5) - hash) + char;
    hash = hash & hash;
  }
  return Math.abs(hash);
}

// 辅助函数：判断是否为定位图案
function isPositionPattern(row: number, col: number, size: number): boolean {
  // 左上角
  if (row < 7 && col < 7) return true;
  // 右上角
  if (row < 7 && col >= size - 7) return true;
  // 左下角
  if (row >= size - 7 && col < 7) return true;
  return false;
}

// 辅助函数：生成条形码图案
function generateBarcodePattern(value: string): string {
  // 简化的 CODE128 编码（实际项目中应使用 JsBarcode 库）
  let pattern = '11010010000'; // 起始码
  for (const char of value) {
    const code = char.charCodeAt(0);
    pattern += code.toString(2).padStart(8, '0');
  }
  pattern += '1100011101011'; // 结束码
  return pattern;
}

// 下载图片
function downloadImage(format: 'png' | 'jpeg') {
  if (!canvasRef.value) return;
  
  const link = document.createElement('a');
  link.download = `${props.type}-${Date.now()}.${format}`;
  link.href = canvasRef.value.toDataURL(`image/${format}`);
  link.click();
}

// 复制到剪贴板
async function copyToClipboard() {
  if (!canvasRef.value) return;
  
  try {
    const blob = await new Promise<Blob>((resolve, reject) => {
      canvasRef.value?.toBlob((blob) => {
        if (blob) resolve(blob);
        else reject(new Error('Failed to create blob'));
      });
    });
    
    await navigator.clipboard.write([
      new ClipboardItem({ 'image/png': blob })
    ]);
    
    window.$message?.success('已复制到剪贴板');
  } catch (err) {
    window.$message?.error('复制失败');
  }
}

// 生成码
function generate() {
  if (props.type === 'qrcode') {
    generateQRCode();
  } else {
    generateBarcode();
  }
}

// 监听值变化
watch(() => [props.value, props.type, props.size, props.color, props.backgroundColor], () => {
  nextTick(generate);
}, { immediate: false });

onMounted(() => {
  nextTick(generate);
});

// 暴露方法
defineExpose({
  generate,
  downloadImage,
  copyToClipboard,
  getDataURL: (format: 'png' | 'jpeg' = 'png') => canvasRef.value?.toDataURL(`image/${format}`),
});
</script>

<style scoped lang="scss">
.qrcode-component {
  position: relative;
  display: inline-block;
}

.qrcode-canvas {
  display: block;
}

.qrcode-logo {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  border-radius: 4px;
  background: #fff;
  padding: 2px;
}

.qrcode-loading,
.qrcode-error {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  background: rgba(255, 255, 255, 0.9);
  font-size: 12px;
  color: var(--n-text-color-3);
}

.qrcode-toolbar {
  position: absolute;
  bottom: -36px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.3s;
}

.qrcode-component:hover .qrcode-toolbar {
  opacity: 1;
}
</style>
