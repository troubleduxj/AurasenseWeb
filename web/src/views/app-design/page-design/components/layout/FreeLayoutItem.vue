<template>
  <div
    ref="itemRef"
    class="free-layout-item"
    :class="{
      'is-selected': selected,
      'is-multi-selected': multiSelected,
      'is-locked': component.locked,
      'is-hidden': component.hidden,
      'is-dragging': isDragging,
      'is-resizing': isResizing,
    }"
    :style="itemStyle"
    @mousedown.stop="handleMouseDown"
    @contextmenu.stop.prevent="handleContextMenu"
    @dblclick.stop="handleDblClick"
  >
    <!-- 组件内容 -->
    <div class="item-content">
      <!-- 组件标题栏 -->
      <div class="item-header" @mousedown.stop="handleHeaderMouseDown">
        <div class="item-title">
          <n-icon class="item-icon" :size="14">
            <component :is="getComponentIcon(component.type)" />
          </n-icon>
          <span class="item-name">{{ component.name || getComponentName(component.type) }}</span>
        </div>
        <div class="item-badges">
          <n-icon v-if="component.locked" class="badge-icon locked" :size="12">
            <LockClosedIcon />
          </n-icon>
          <n-icon v-if="component.hidden" class="badge-icon hidden" :size="12">
            <EyeOffIcon />
          </n-icon>
        </div>
      </div>

      <!-- 组件预览 -->
      <div class="item-preview">
        <ComponentPreviewRenderer
          :component-type="component.type"
          :props="component.props"
        />
      </div>
    </div>

    <!-- 选中状态边框和控制点 -->
    <template v-if="selected && !component.locked">
      <!-- 多选序号 -->
      <div v-if="multiSelected && selectionIndex >= 0" class="selection-index">
        {{ selectionIndex + 1 }}
      </div>

      <!-- 调整大小控制点 -->
      <div
        v-for="handle in resizeHandles"
        :key="handle.direction"
        class="resize-handle"
        :class="`handle-${handle.direction}`"
        @mousedown.stop.prevent="handleResizeStart($event, handle.direction)"
      />
    </template>

    <!-- 锁定遮罩 -->
    <div v-if="component.locked && selected" class="locked-overlay">
      <n-icon :size="24" class="text-gray-400">
        <LockClosedIcon />
      </n-icon>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { NIcon } from 'naive-ui';
import {
  LockClosed as LockClosedIcon,
  EyeOff as EyeOffIcon,
  Apps as AppsIcon,
  BarChart as ChartIcon,
  List as ListIcon,
  Image as ImageIcon,
  Reader as TextIcon,
  Grid as TableIcon,
  CodeWorking as ButtonIcon,
  ToggleOutline as ToggleIcon,
  CalendarOutline as CalendarIcon,
  OptionsOutline as OptionsIcon,
  StatsChartOutline as StatsChartIcon,
  SpeedometerOutline as SpeedometerIcon,
  HardwareChipOutline as HardwareChipIcon,
  AlertCircleOutline as AlertCircleIcon,
  PersonOutline as PersonIcon,
  NavigateOutline as NavigateIcon,
  SquareOutline as SquareIcon,
} from '@vicons/ionicons5';
import ComponentPreviewRenderer from '../ComponentPreviewRenderer.vue';
import type { FreeLayoutComponent, Position, ResizeDirection } from '../../types/free-layout';

// Props
const props = withDefaults(defineProps<{
  component: FreeLayoutComponent;
  selected?: boolean;
  multiSelected?: boolean;
  selectionIndex?: number;
  zoom?: number;
}>(), {
  selected: false,
  multiSelected: false,
  selectionIndex: -1,
  zoom: 100,
});

// Emits
const emit = defineEmits<{
  (e: 'select', id: string, event: MouseEvent): void;
  (e: 'drag-start', id: string, position: Position): void;
  (e: 'drag', id: string, position: Position): void;
  (e: 'drag-end', id: string): void;
  (e: 'resize-start', id: string, direction: ResizeDirection, position: Position): void;
  (e: 'resize', id: string, position: Position): void;
  (e: 'resize-end', id: string): void;
  (e: 'contextmenu', id: string, event: MouseEvent): void;
  (e: 'dblclick', id: string): void;
}>();

// Refs
const itemRef = ref<HTMLElement | null>(null);

// 拖拽状态
const isDragging = ref(false);
const dragStartPos = ref<Position | null>(null);

// 调整大小状态
const isResizing = ref(false);
const resizeDirection = ref<ResizeDirection | null>(null);

// 调整大小控制点
const resizeHandles = [
  { direction: 'n' as ResizeDirection },
  { direction: 's' as ResizeDirection },
  { direction: 'e' as ResizeDirection },
  { direction: 'w' as ResizeDirection },
  { direction: 'nw' as ResizeDirection },
  { direction: 'ne' as ResizeDirection },
  { direction: 'sw' as ResizeDirection },
  { direction: 'se' as ResizeDirection },
];

// 计算属性
const itemStyle = computed(() => ({
  left: `${props.component.position.x}px`,
  top: `${props.component.position.y}px`,
  width: `${props.component.size.width}px`,
  height: `${props.component.size.height}px`,
  zIndex: props.component.zIndex,
}));

// 组件图标映射
const iconMap: Record<string, any> = {
  'stat-card': StatsChartIcon,
  'welcome-card': PersonIcon,
  'module-card': AppsIcon,
  'filter-form': OptionsIcon,
  'view-toggle': ToggleIcon,
  'status-indicator': SpeedometerIcon,
  'data-table': TableIcon,
  'chart': ChartIcon,
  'text': TextIcon,
  'image': ImageIcon,
  'button': ButtonIcon,
  'input': SquareIcon,
  'select': OptionsIcon,
  'date-picker': CalendarIcon,
  'switch': ToggleIcon,
  'alert': AlertCircleIcon,
  'card': SquareIcon,
  'list': ListIcon,
  'nav': NavigateIcon,
};

// 组件名称映射
const nameMap: Record<string, string> = {
  'stat-card': '统计卡片',
  'welcome-card': '欢迎卡片',
  'module-card': '模块卡片',
  'filter-form': '筛选表单',
  'view-toggle': '视图切换',
  'status-indicator': '状态指示器',
  'data-table': '数据表格',
  'chart': '图表',
  'text': '文本',
  'image': '图片',
  'button': '按钮',
  'input': '输入框',
  'select': '选择器',
  'date-picker': '日期选择',
  'switch': '开关',
  'alert': '提示',
  'card': '卡片',
  'list': '列表',
  'nav': '导航',
};

function getComponentIcon(type: string) {
  return iconMap[type] || AppsIcon;
}

function getComponentName(type: string) {
  return nameMap[type] || type;
}

// 事件处理
function handleMouseDown(event: MouseEvent) {
  if (event.button !== 0) return;
  emit('select', props.component.id, event);
}

function handleHeaderMouseDown(event: MouseEvent) {
  if (event.button !== 0 || props.component.locked) return;
  
  // 开始拖拽
  isDragging.value = true;
  dragStartPos.value = { x: event.clientX, y: event.clientY };
  
  // 发送屏幕坐标，让 FreeCanvas 处理坐标转换
  emit('drag-start', props.component.id, { x: event.clientX, y: event.clientY });
  
  // 添加全局事件监听
  document.addEventListener('mousemove', handleDragMove);
  document.addEventListener('mouseup', handleDragEnd);
}

function handleDragMove(event: MouseEvent) {
  if (!isDragging.value) return;
  
  // 发送屏幕坐标，让 FreeCanvas 处理坐标转换
  emit('drag', props.component.id, { x: event.clientX, y: event.clientY });
}

function handleDragEnd() {
  if (isDragging.value) {
    emit('drag-end', props.component.id);
  }
  
  isDragging.value = false;
  dragStartPos.value = null;
  
  document.removeEventListener('mousemove', handleDragMove);
  document.removeEventListener('mouseup', handleDragEnd);
}

function handleResizeStart(event: MouseEvent, direction: ResizeDirection) {
  if (props.component.locked) return;
  
  isResizing.value = true;
  resizeDirection.value = direction;
  
  emit('resize-start', props.component.id, direction, { x: event.clientX, y: event.clientY });
  
  document.addEventListener('mousemove', handleResizeMove);
  document.addEventListener('mouseup', handleResizeEnd);
}

function handleResizeMove(event: MouseEvent) {
  if (!isResizing.value) return;
  emit('resize', props.component.id, { x: event.clientX, y: event.clientY });
}

function handleResizeEnd() {
  if (isResizing.value) {
    emit('resize-end', props.component.id);
  }
  
  isResizing.value = false;
  resizeDirection.value = null;
  
  document.removeEventListener('mousemove', handleResizeMove);
  document.removeEventListener('mouseup', handleResizeEnd);
}

function handleContextMenu(event: MouseEvent) {
  emit('contextmenu', props.component.id, event);
}

function handleDblClick() {
  emit('dblclick', props.component.id);
}

// 清理
onUnmounted(() => {
  document.removeEventListener('mousemove', handleDragMove);
  document.removeEventListener('mouseup', handleDragEnd);
  document.removeEventListener('mousemove', handleResizeMove);
  document.removeEventListener('mouseup', handleResizeEnd);
});
</script>


<style scoped>
.free-layout-item {
  position: absolute;
  background: #fff;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
  transition: box-shadow 0.2s, border-color 0.2s;
  cursor: move;
}

.free-layout-item:hover {
  border-color: #d9d9d9;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.free-layout-item.is-selected {
  border-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.free-layout-item.is-multi-selected {
  border-color: #722ed1;
  box-shadow: 0 0 0 2px rgba(114, 46, 209, 0.2);
}

.free-layout-item.is-locked {
  cursor: not-allowed;
  opacity: 0.8;
}

.free-layout-item.is-hidden {
  opacity: 0.4;
}

.free-layout-item.is-dragging {
  opacity: 0.8;
  cursor: grabbing;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.free-layout-item.is-resizing {
  opacity: 0.9;
}

.item-content {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 10px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
  cursor: grab;
}

.item-header:active {
  cursor: grabbing;
}

.item-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #595959;
  overflow: hidden;
}

.item-icon {
  flex-shrink: 0;
  color: #8c8c8c;
}

.item-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-badges {
  display: flex;
  align-items: center;
  gap: 4px;
}

.badge-icon {
  color: #8c8c8c;
}

.badge-icon.locked {
  color: #faad14;
}

.badge-icon.hidden {
  color: #ff4d4f;
}

.item-preview {
  flex: 1;
  padding: 8px;
  overflow: hidden;
}

/* 选中序号 */
.selection-index {
  position: absolute;
  top: -10px;
  left: -10px;
  width: 20px;
  height: 20px;
  background: #722ed1;
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
}

/* 调整大小控制点 */
.resize-handle {
  position: absolute;
  background: #fff;
  border: 2px solid #1890ff;
  border-radius: 2px;
  z-index: 10;
}

.handle-n,
.handle-s {
  width: 10px;
  height: 6px;
  left: 50%;
  transform: translateX(-50%);
  cursor: ns-resize;
}

.handle-n {
  top: -4px;
}

.handle-s {
  bottom: -4px;
}

.handle-e,
.handle-w {
  width: 6px;
  height: 10px;
  top: 50%;
  transform: translateY(-50%);
  cursor: ew-resize;
}

.handle-e {
  right: -4px;
}

.handle-w {
  left: -4px;
}

.handle-nw,
.handle-ne,
.handle-sw,
.handle-se {
  width: 8px;
  height: 8px;
}

.handle-nw {
  top: -4px;
  left: -4px;
  cursor: nwse-resize;
}

.handle-ne {
  top: -4px;
  right: -4px;
  cursor: nesw-resize;
}

.handle-sw {
  bottom: -4px;
  left: -4px;
  cursor: nesw-resize;
}

.handle-se {
  bottom: -4px;
  right: -4px;
  cursor: nwse-resize;
}

/* 锁定遮罩 */
.locked-overlay {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 5;
}
</style>
