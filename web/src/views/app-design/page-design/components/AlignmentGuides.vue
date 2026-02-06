<template>
  <div class="alignment-guides" v-if="visible">
    <!-- 垂直辅助线 -->
    <div
      v-for="(line, index) in verticalLines"
      :key="`v-${index}`"
      class="guide-line vertical"
      :style="{
        left: `${line.position}px`,
        top: `${line.top}px`,
        height: `${line.height}px`,
      }"
    >
      <div v-if="line.showDistance" class="distance-label vertical">
        {{ line.distance }}px
      </div>
    </div>

    <!-- 水平辅助线 -->
    <div
      v-for="(line, index) in horizontalLines"
      :key="`h-${index}`"
      class="guide-line horizontal"
      :style="{
        top: `${line.position}px`,
        left: `${line.left}px`,
        width: `${line.width}px`,
      }"
    >
      <div v-if="line.showDistance" class="distance-label horizontal">
        {{ line.distance }}px
      </div>
    </div>

    <!-- 中心点标记 -->
    <div
      v-for="(point, index) in centerPoints"
      :key="`c-${index}`"
      class="center-point"
      :style="{
        left: `${point.x - 4}px`,
        top: `${point.y - 4}px`,
      }"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';

interface Rect {
  left: number;
  top: number;
  width: number;
  height: number;
  right: number;
  bottom: number;
  centerX: number;
  centerY: number;
}

interface GuideLine {
  position: number;
  top?: number;
  height?: number;
  left?: number;
  width?: number;
  showDistance?: boolean;
  distance?: number;
}

interface CenterPoint {
  x: number;
  y: number;
}

const props = defineProps<{
  // 当前拖拽的元素矩形
  draggingRect: Rect | null;
  // 其他元素的矩形列表
  otherRects: Rect[];
  // 画布容器的偏移
  containerOffset: { left: number; top: number };
  // 吸附阈值（像素）
  snapThreshold?: number;
  // 是否启用
  enabled?: boolean;
}>();

const emit = defineEmits<{
  (e: 'snap', offset: { x: number; y: number }): void;
}>();

// 默认吸附阈值
const threshold = computed(() => props.snapThreshold ?? 5);

// 是否显示辅助线
const visible = computed(() => props.enabled !== false && props.draggingRect !== null);

// 垂直辅助线
const verticalLines = ref<GuideLine[]>([]);

// 水平辅助线
const horizontalLines = ref<GuideLine[]>([]);

// 中心点
const centerPoints = ref<CenterPoint[]>([]);

// 计算对齐辅助线
const calculateGuides = () => {
  if (!props.draggingRect || props.otherRects.length === 0) {
    verticalLines.value = [];
    horizontalLines.value = [];
    centerPoints.value = [];
    return;
  }

  const drag = props.draggingRect;
  const vLines: GuideLine[] = [];
  const hLines: GuideLine[] = [];
  const cPoints: CenterPoint[] = [];
  let snapX = 0;
  let snapY = 0;

  // 检查与每个其他元素的对齐
  for (const other of props.otherRects) {
    // 垂直对齐检测（左边缘、右边缘、中心）
    const verticalAlignments = [
      { dragPos: drag.left, otherPos: other.left, type: 'left-left' },
      { dragPos: drag.left, otherPos: other.right, type: 'left-right' },
      { dragPos: drag.left, otherPos: other.centerX, type: 'left-center' },
      { dragPos: drag.right, otherPos: other.left, type: 'right-left' },
      { dragPos: drag.right, otherPos: other.right, type: 'right-right' },
      { dragPos: drag.right, otherPos: other.centerX, type: 'right-center' },
      { dragPos: drag.centerX, otherPos: other.left, type: 'center-left' },
      { dragPos: drag.centerX, otherPos: other.right, type: 'center-right' },
      { dragPos: drag.centerX, otherPos: other.centerX, type: 'center-center' },
    ];

    for (const align of verticalAlignments) {
      const diff = Math.abs(align.dragPos - align.otherPos);
      if (diff <= threshold.value) {
        // 计算辅助线的范围
        const minTop = Math.min(drag.top, other.top);
        const maxBottom = Math.max(drag.bottom, other.bottom);
        
        vLines.push({
          position: align.otherPos,
          top: minTop,
          height: maxBottom - minTop,
          showDistance: false,
        });

        // 计算吸附偏移
        if (align.type.startsWith('left')) {
          snapX = align.otherPos - drag.left;
        } else if (align.type.startsWith('right')) {
          snapX = align.otherPos - drag.right;
        } else {
          snapX = align.otherPos - drag.centerX;
        }

        // 中心对齐时显示中心点
        if (align.type === 'center-center') {
          cPoints.push({ x: align.otherPos, y: drag.centerY });
        }
      }
    }

    // 水平对齐检测（上边缘、下边缘、中心）
    const horizontalAlignments = [
      { dragPos: drag.top, otherPos: other.top, type: 'top-top' },
      { dragPos: drag.top, otherPos: other.bottom, type: 'top-bottom' },
      { dragPos: drag.top, otherPos: other.centerY, type: 'top-center' },
      { dragPos: drag.bottom, otherPos: other.top, type: 'bottom-top' },
      { dragPos: drag.bottom, otherPos: other.bottom, type: 'bottom-bottom' },
      { dragPos: drag.bottom, otherPos: other.centerY, type: 'bottom-center' },
      { dragPos: drag.centerY, otherPos: other.top, type: 'center-top' },
      { dragPos: drag.centerY, otherPos: other.bottom, type: 'center-bottom' },
      { dragPos: drag.centerY, otherPos: other.centerY, type: 'center-center' },
    ];

    for (const align of horizontalAlignments) {
      const diff = Math.abs(align.dragPos - align.otherPos);
      if (diff <= threshold.value) {
        // 计算辅助线的范围
        const minLeft = Math.min(drag.left, other.left);
        const maxRight = Math.max(drag.right, other.right);
        
        hLines.push({
          position: align.otherPos,
          left: minLeft,
          width: maxRight - minLeft,
          showDistance: false,
        });

        // 计算吸附偏移
        if (align.type.startsWith('top')) {
          snapY = align.otherPos - drag.top;
        } else if (align.type.startsWith('bottom')) {
          snapY = align.otherPos - drag.bottom;
        } else {
          snapY = align.otherPos - drag.centerY;
        }

        // 中心对齐时显示中心点
        if (align.type === 'center-center') {
          cPoints.push({ x: drag.centerX, y: align.otherPos });
        }
      }
    }

    // 间距检测（显示元素之间的距离）
    // 水平间距
    if (drag.right < other.left) {
      const distance = other.left - drag.right;
      if (distance < 100) {
        hLines.push({
          position: (drag.bottom + drag.top) / 2,
          left: drag.right,
          width: distance,
          showDistance: true,
          distance: Math.round(distance),
        });
      }
    } else if (drag.left > other.right) {
      const distance = drag.left - other.right;
      if (distance < 100) {
        hLines.push({
          position: (drag.bottom + drag.top) / 2,
          left: other.right,
          width: distance,
          showDistance: true,
          distance: Math.round(distance),
        });
      }
    }

    // 垂直间距
    if (drag.bottom < other.top) {
      const distance = other.top - drag.bottom;
      if (distance < 100) {
        vLines.push({
          position: (drag.left + drag.right) / 2,
          top: drag.bottom,
          height: distance,
          showDistance: true,
          distance: Math.round(distance),
        });
      }
    } else if (drag.top > other.bottom) {
      const distance = drag.top - other.bottom;
      if (distance < 100) {
        vLines.push({
          position: (drag.left + drag.right) / 2,
          top: other.bottom,
          height: distance,
          showDistance: true,
          distance: Math.round(distance),
        });
      }
    }
  }

  // 去重
  verticalLines.value = deduplicateLines(vLines, 'vertical');
  horizontalLines.value = deduplicateLines(hLines, 'horizontal');
  centerPoints.value = cPoints;

  // 发送吸附偏移
  if (snapX !== 0 || snapY !== 0) {
    emit('snap', { x: snapX, y: snapY });
  }
};

// 去重辅助线
const deduplicateLines = (lines: GuideLine[], type: 'vertical' | 'horizontal'): GuideLine[] => {
  const seen = new Set<number>();
  return lines.filter(line => {
    const key = Math.round(line.position);
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
};

// 监听拖拽矩形变化
watch(
  () => props.draggingRect,
  () => {
    calculateGuides();
  },
  { deep: true }
);

// 清除辅助线
const clear = () => {
  verticalLines.value = [];
  horizontalLines.value = [];
  centerPoints.value = [];
};

// 暴露方法
defineExpose({
  clear,
  calculateGuides,
});
</script>

<style scoped>
.alignment-guides {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  pointer-events: none;
  z-index: 1000;
}

.guide-line {
  position: absolute;
  background: #3b82f6;
  z-index: 1001;
}

.guide-line.vertical {
  width: 1px;
}

.guide-line.horizontal {
  height: 1px;
}

.distance-label {
  position: absolute;
  background: #3b82f6;
  color: white;
  font-size: 10px;
  padding: 1px 4px;
  border-radius: 2px;
  white-space: nowrap;
}

.distance-label.vertical {
  left: 4px;
  top: 50%;
  transform: translateY(-50%);
}

.distance-label.horizontal {
  top: -16px;
  left: 50%;
  transform: translateX(-50%);
}

.center-point {
  position: absolute;
  width: 8px;
  height: 8px;
  background: #ef4444;
  border-radius: 50%;
  z-index: 1002;
}
</style>
