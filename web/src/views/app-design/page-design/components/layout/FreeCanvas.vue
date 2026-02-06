<template>
  <div
    ref="canvasRef"
    class="free-canvas"
    :style="canvasStyle"
    @mousedown="handleCanvasMouseDown"
    @mousemove="handleCanvasMouseMove"
    @mouseup="handleCanvasMouseUp"
    @mouseleave="handleCanvasMouseLeave"
    @contextmenu.prevent="handleCanvasContextMenu"
    @dragover.prevent="handleDragOver"
    @drop="handleDrop"
  >
    <!-- 网格背景 -->
    <div v-if="showGrid" class="canvas-grid" :style="gridStyle" />

    <!-- 对齐辅助线 -->
    <div class="alignment-guides">
      <div
        v-for="(line, index) in alignmentLines"
        :key="index"
        class="guide-line"
        :class="[`guide-${line.type}`, `guide-${line.alignType}`]"
        :style="getGuideStyle(line)"
      />
    </div>

    <!-- 组件渲染 -->
    <FreeLayoutItem
      v-for="component in sortedComponents"
      :key="component.id"
      :component="component"
      :selected="selectedIds.includes(component.id)"
      :multi-selected="selectedIds.length > 1 && selectedIds.includes(component.id)"
      :selection-index="selectedIds.indexOf(component.id)"
      :zoom="zoom"
      @select="handleComponentSelect"
      @drag-start="handleComponentDragStart"
      @drag="handleComponentDrag"
      @drag-end="handleComponentDragEnd"
      @resize-start="handleComponentResizeStart"
      @resize="handleComponentResize"
      @resize-end="handleComponentResizeEnd"
      @contextmenu="handleComponentContextMenu"
      @dblclick="handleComponentDblClick"
    />

    <!-- 框选区域 -->
    <div
      v-if="isBoxSelecting"
      class="selection-box"
      :style="selectionBoxStyle"
    />

    <!-- 坐标/尺寸提示 -->
    <div
      v-if="showPositionTooltip && activeComponent"
      class="position-tooltip"
      :style="tooltipStyle"
    >
      <div class="tooltip-row">
        <span class="tooltip-label">X:</span>
        <span class="tooltip-value">{{ Math.round(activeComponent.position.x) }}</span>
        <span class="tooltip-label ml-2">Y:</span>
        <span class="tooltip-value">{{ Math.round(activeComponent.position.y) }}</span>
      </div>
      <div class="tooltip-row">
        <span class="tooltip-label">W:</span>
        <span class="tooltip-value">{{ Math.round(activeComponent.size.width) }}</span>
        <span class="tooltip-label ml-2">H:</span>
        <span class="tooltip-value">{{ Math.round(activeComponent.size.height) }}</span>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-if="components.length === 0" class="empty-state">
      <div class="empty-icon">
        <n-icon :size="48" class="text-gray-300">
          <ConstructIcon />
        </n-icon>
      </div>
      <div class="empty-text">拖拽组件到画布开始设计</div>
      <div class="empty-hint">支持自由定位和调整大小</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue';
import { NIcon } from 'naive-ui';
import { Construct as ConstructIcon } from '@vicons/ionicons5';
import FreeLayoutItem from './FreeLayoutItem.vue';
import type {
  FreeLayoutComponent,
  Position,
  AlignmentLine,
  ResizeDirection,
} from '../../types/free-layout';

// Props
const props = withDefaults(defineProps<{
  components: FreeLayoutComponent[];
  selectedIds: string[];
  alignmentLines?: AlignmentLine[];
  showGrid?: boolean;
  gridSize?: number;
  zoom?: number;
  canvasWidth?: number;
  canvasHeight?: number;
  backgroundColor?: string;
}>(), {
  alignmentLines: () => [],
  showGrid: true,
  gridSize: 10,
  zoom: 100,
  canvasWidth: 1200,
  canvasHeight: 800,
  backgroundColor: '#ffffff',
});

// Emits
const emit = defineEmits<{
  (e: 'select', id: string, addToSelection: boolean): void;
  (e: 'clear-selection'): void;
  (e: 'box-select', rect: { x: number; y: number; width: number; height: number }): void;
  (e: 'drag-start', id: string, position: Position): void;
  (e: 'drag', id: string, position: Position): void;
  (e: 'drag-end', id: string): void;
  (e: 'resize-start', id: string, direction: ResizeDirection, position: Position): void;
  (e: 'resize', id: string, position: Position): void;
  (e: 'resize-end', id: string): void;
  (e: 'contextmenu', event: MouseEvent, component?: FreeLayoutComponent): void;
  (e: 'dblclick', component: FreeLayoutComponent): void;
  (e: 'drop', type: string, position: Position, data?: any): void;
}>();

// Refs
const canvasRef = ref<HTMLElement | null>(null);

// 框选状态
const isBoxSelecting = ref(false);
const boxSelectStart = ref<Position | null>(null);
const boxSelectCurrent = ref<Position | null>(null);

// 活动组件（拖拽或调整大小中）
const activeComponentId = ref<string | null>(null);
const showPositionTooltip = ref(false);

// 计算属性
const sortedComponents = computed(() => 
  [...props.components]
    .filter(c => !c.hidden)
    .sort((a, b) => a.zIndex - b.zIndex)
);

const activeComponent = computed(() => {
  if (!activeComponentId.value) return null;
  return props.components.find(c => c.id === activeComponentId.value);
});

const canvasStyle = computed(() => ({
  width: `${props.canvasWidth}px`,
  minHeight: `${props.canvasHeight}px`,
  backgroundColor: props.backgroundColor,
  transform: `scale(${props.zoom / 100})`,
  transformOrigin: 'top left',
}));

const gridStyle = computed(() => ({
  backgroundSize: `${props.gridSize}px ${props.gridSize}px`,
}));

const selectionBoxStyle = computed(() => {
  if (!boxSelectStart.value || !boxSelectCurrent.value) return {};
  
  const x = Math.min(boxSelectStart.value.x, boxSelectCurrent.value.x);
  const y = Math.min(boxSelectStart.value.y, boxSelectCurrent.value.y);
  const width = Math.abs(boxSelectCurrent.value.x - boxSelectStart.value.x);
  const height = Math.abs(boxSelectCurrent.value.y - boxSelectStart.value.y);
  
  return {
    left: `${x}px`,
    top: `${y}px`,
    width: `${width}px`,
    height: `${height}px`,
  };
});

const tooltipStyle = computed(() => {
  if (!activeComponent.value) return {};
  return {
    left: `${activeComponent.value.position.x}px`,
    top: `${activeComponent.value.position.y - 50}px`,
  };
});

// 获取辅助线样式
function getGuideStyle(line: AlignmentLine) {
  if (line.type === 'vertical') {
    return {
      left: `${line.position}px`,
      top: `${line.start}px`,
      height: `${line.end - line.start}px`,
    };
  } else {
    return {
      top: `${line.position}px`,
      left: `${line.start}px`,
      width: `${line.end - line.start}px`,
    };
  }
}

// 获取鼠标在画布上的位置
function getCanvasPosition(event: MouseEvent): Position {
  if (!canvasRef.value) return { x: 0, y: 0 };
  
  const rect = canvasRef.value.getBoundingClientRect();
  const scale = props.zoom / 100;
  
  return {
    x: (event.clientX - rect.left) / scale,
    y: (event.clientY - rect.top) / scale,
  };
}

// 画布事件处理
function handleCanvasMouseDown(event: MouseEvent) {
  // 只处理左键点击
  if (event.button !== 0) return;
  
  // 如果点击的是画布本身（不是组件）
  if (event.target === canvasRef.value || (event.target as HTMLElement).classList.contains('canvas-grid')) {
    const position = getCanvasPosition(event);
    
    // 开始框选
    isBoxSelecting.value = true;
    boxSelectStart.value = position;
    boxSelectCurrent.value = position;
    
    // 清除选择（除非按住 Shift）
    if (!event.shiftKey) {
      emit('clear-selection');
    }
  }
}

function handleCanvasMouseMove(event: MouseEvent) {
  if (isBoxSelecting.value) {
    boxSelectCurrent.value = getCanvasPosition(event);
  }
}

function handleCanvasMouseUp(event: MouseEvent) {
  if (isBoxSelecting.value && boxSelectStart.value && boxSelectCurrent.value) {
    const x = Math.min(boxSelectStart.value.x, boxSelectCurrent.value.x);
    const y = Math.min(boxSelectStart.value.y, boxSelectCurrent.value.y);
    const width = Math.abs(boxSelectCurrent.value.x - boxSelectStart.value.x);
    const height = Math.abs(boxSelectCurrent.value.y - boxSelectStart.value.y);
    
    // 只有当框选区域足够大时才触发
    if (width > 5 && height > 5) {
      emit('box-select', { x, y, width, height });
    }
  }
  
  isBoxSelecting.value = false;
  boxSelectStart.value = null;
  boxSelectCurrent.value = null;
}

function handleCanvasMouseLeave() {
  if (isBoxSelecting.value) {
    isBoxSelecting.value = false;
    boxSelectStart.value = null;
    boxSelectCurrent.value = null;
  }
}

function handleCanvasContextMenu(event: MouseEvent) {
  emit('contextmenu', event);
}

// 拖放处理
function handleDragOver(event: DragEvent) {
  event.preventDefault();
  if (event.dataTransfer) {
    event.dataTransfer.dropEffect = 'copy';
  }
}

function handleDrop(event: DragEvent) {
  event.preventDefault();
  
  const position = getCanvasPosition(event);
  
  // 尝试获取 JSON 格式的数据
  const dataStr = event.dataTransfer?.getData('application/json');
  
  if (dataStr) {
    try {
      const data = JSON.parse(dataStr);
      emit('drop', data.type || data.component, position, data);
      return;
    } catch (e) {
      console.error('Failed to parse drop data:', e);
    }
  }
  
  // 兼容组件库的拖拽格式 (component_code)
  const componentCode = event.dataTransfer?.getData('component_code');
  if (componentCode) {
    emit('drop', componentCode, position, { component: componentCode });
    return;
  }
  
  // 尝试获取纯文本格式
  const textData = event.dataTransfer?.getData('text/plain');
  if (textData) {
    emit('drop', textData, position, { component: textData });
  }
}


// 组件事件处理
function handleComponentSelect(id: string, event: MouseEvent) {
  emit('select', id, event.ctrlKey || event.metaKey || event.shiftKey);
}

// 拖拽偏移量（用于计算组件新位置）
const dragOffset = ref<{ x: number; y: number } | null>(null);

function handleComponentDragStart(id: string, screenPosition: Position) {
  activeComponentId.value = id;
  showPositionTooltip.value = true;
  
  // 获取被拖拽组件的当前位置
  const component = props.components.find(c => c.id === id);
  if (component && canvasRef.value) {
    const rect = canvasRef.value.getBoundingClientRect();
    const scale = props.zoom / 100;
    
    // 计算鼠标在画布上的位置
    const canvasX = (screenPosition.x - rect.left) / scale;
    const canvasY = (screenPosition.y - rect.top) / scale;
    
    // 计算偏移量（鼠标位置相对于组件左上角的偏移）
    dragOffset.value = {
      x: canvasX - component.position.x,
      y: canvasY - component.position.y,
    };
  }
  
  // 转换为画布坐标
  const canvasPosition = getCanvasPosition({ clientX: screenPosition.x, clientY: screenPosition.y } as MouseEvent);
  emit('drag-start', id, canvasPosition);
}

function handleComponentDrag(id: string, screenPosition: Position) {
  if (!canvasRef.value || !dragOffset.value) return;
  
  const rect = canvasRef.value.getBoundingClientRect();
  const scale = props.zoom / 100;
  
  // 计算鼠标在画布上的位置
  const canvasX = (screenPosition.x - rect.left) / scale;
  const canvasY = (screenPosition.y - rect.top) / scale;
  
  // 计算组件新位置（减去偏移量）
  const newPosition = {
    x: canvasX - dragOffset.value.x,
    y: canvasY - dragOffset.value.y,
  };
  
  emit('drag', id, newPosition);
}

function handleComponentDragEnd(id: string) {
  activeComponentId.value = null;
  showPositionTooltip.value = false;
  dragOffset.value = null;
  emit('drag-end', id);
}

function handleComponentResizeStart(id: string, direction: ResizeDirection, screenPosition: Position) {
  activeComponentId.value = id;
  showPositionTooltip.value = true;
  
  // 转换为画布坐标
  const canvasPosition = getCanvasPosition({ clientX: screenPosition.x, clientY: screenPosition.y } as MouseEvent);
  emit('resize-start', id, direction, canvasPosition);
}

function handleComponentResize(id: string, screenPosition: Position) {
  // 转换为画布坐标
  const canvasPosition = getCanvasPosition({ clientX: screenPosition.x, clientY: screenPosition.y } as MouseEvent);
  emit('resize', id, canvasPosition);
}

function handleComponentResizeEnd(id: string) {
  activeComponentId.value = null;
  showPositionTooltip.value = false;
  emit('resize-end', id);
}

function handleComponentContextMenu(id: string, event: MouseEvent) {
  const component = props.components.find(c => c.id === id);
  emit('contextmenu', event, component);
}

function handleComponentDblClick(id: string) {
  const component = props.components.find(c => c.id === id);
  if (component) {
    emit('dblclick', component);
  }
}

// 键盘事件
function handleKeyDown(event: KeyboardEvent) {
  // Delete 键删除选中组件
  if (event.key === 'Delete' && props.selectedIds.length > 0) {
    // 由父组件处理删除
  }
  
  // Escape 取消选择
  if (event.key === 'Escape') {
    emit('clear-selection');
  }
  
  // Ctrl+A 全选
  if ((event.ctrlKey || event.metaKey) && event.key === 'a') {
    event.preventDefault();
    // 由父组件处理全选
  }
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown);
});

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown);
});
</script>

<style scoped>
.free-canvas {
  position: relative;
  overflow: visible;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.canvas-grid {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background-image: 
    linear-gradient(to right, rgba(0, 0, 0, 0.05) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(0, 0, 0, 0.05) 1px, transparent 1px);
  border-radius: inherit;
}

.alignment-guides {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 1000;
}

.guide-line {
  position: absolute;
  background-color: #1890ff;
}

.guide-vertical {
  width: 1px;
}

.guide-horizontal {
  height: 1px;
}

.guide-center {
  background-color: #ff4d4f;
}

.selection-box {
  position: absolute;
  border: 1px dashed #1890ff;
  background-color: rgba(24, 144, 255, 0.1);
  pointer-events: none;
  z-index: 999;
}

.position-tooltip {
  position: absolute;
  padding: 4px 8px;
  background-color: rgba(0, 0, 0, 0.75);
  color: #fff;
  font-size: 11px;
  border-radius: 4px;
  pointer-events: none;
  z-index: 1001;
  white-space: nowrap;
}

.tooltip-row {
  display: flex;
  align-items: center;
  gap: 4px;
}

.tooltip-label {
  color: rgba(255, 255, 255, 0.7);
}

.tooltip-value {
  font-weight: 500;
  min-width: 32px;
}

.ml-2 {
  margin-left: 8px;
}

.empty-state {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  pointer-events: none;
}

.empty-icon {
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  color: #8c8c8c;
  margin-bottom: 8px;
}

.empty-hint {
  font-size: 12px;
  color: #bfbfbf;
}
</style>
