import { ref, computed, Ref } from 'vue';

export interface Rect {
  left: number;
  top: number;
  width: number;
  height: number;
  right: number;
  bottom: number;
  centerX: number;
  centerY: number;
}

export interface AlignmentGuideOptions {
  snapThreshold?: number;
  enabled?: boolean;
}

export function useAlignmentGuides(options: AlignmentGuideOptions = {}) {
  const snapThreshold = options.snapThreshold ?? 5;
  const enabled = ref(options.enabled ?? true);
  
  // 当前拖拽的元素矩形
  const draggingRect = ref<Rect | null>(null);
  
  // 其他元素的矩形列表
  const otherRects = ref<Rect[]>([]);
  
  // 吸附偏移
  const snapOffset = ref({ x: 0, y: 0 });

  // 从 DOM 元素获取矩形信息
  const getRectFromElement = (element: HTMLElement, containerRect?: DOMRect): Rect => {
    const rect = element.getBoundingClientRect();
    const offsetLeft = containerRect?.left ?? 0;
    const offsetTop = containerRect?.top ?? 0;
    
    const left = rect.left - offsetLeft;
    const top = rect.top - offsetTop;
    const width = rect.width;
    const height = rect.height;
    
    return {
      left,
      top,
      width,
      height,
      right: left + width,
      bottom: top + height,
      centerX: left + width / 2,
      centerY: top + height / 2,
    };
  };

  // 开始拖拽
  const startDrag = (element: HTMLElement, allElements: HTMLElement[], containerRect?: DOMRect) => {
    if (!enabled.value) return;
    
    draggingRect.value = getRectFromElement(element, containerRect);
    otherRects.value = allElements
      .filter(el => el !== element)
      .map(el => getRectFromElement(el, containerRect));
    snapOffset.value = { x: 0, y: 0 };
  };

  // 更新拖拽位置
  const updateDrag = (element: HTMLElement, containerRect?: DOMRect) => {
    if (!enabled.value || !draggingRect.value) return;
    
    draggingRect.value = getRectFromElement(element, containerRect);
  };

  // 手动更新拖拽矩形（用于拖拽过程中）
  const updateDragRect = (rect: Partial<Rect>) => {
    if (!enabled.value || !draggingRect.value) return;
    
    const current = draggingRect.value;
    const newRect = {
      ...current,
      ...rect,
    };
    
    // 重新计算派生值
    if (rect.left !== undefined || rect.width !== undefined) {
      newRect.right = newRect.left + newRect.width;
      newRect.centerX = newRect.left + newRect.width / 2;
    }
    if (rect.top !== undefined || rect.height !== undefined) {
      newRect.bottom = newRect.top + newRect.height;
      newRect.centerY = newRect.top + newRect.height / 2;
    }
    
    draggingRect.value = newRect;
  };

  // 结束拖拽
  const endDrag = () => {
    draggingRect.value = null;
    otherRects.value = [];
    snapOffset.value = { x: 0, y: 0 };
  };

  // 处理吸附
  const handleSnap = (offset: { x: number; y: number }) => {
    snapOffset.value = offset;
  };

  // 应用吸附到位置
  const applySnap = (position: { x: number; y: number }): { x: number; y: number } => {
    if (!enabled.value) return position;
    
    return {
      x: position.x + snapOffset.value.x,
      y: position.y + snapOffset.value.y,
    };
  };

  // 切换启用状态
  const toggleEnabled = (value?: boolean) => {
    enabled.value = value ?? !enabled.value;
    if (!enabled.value) {
      endDrag();
    }
  };

  // 计算对齐信息（用于外部调用）
  const calculateAlignment = (
    dragRect: Rect,
    targets: Rect[]
  ): { snapX: number; snapY: number; alignedX: boolean; alignedY: boolean } => {
    let snapX = 0;
    let snapY = 0;
    let alignedX = false;
    let alignedY = false;

    for (const target of targets) {
      // 垂直对齐
      const vAlignments = [
        { drag: dragRect.left, target: target.left },
        { drag: dragRect.left, target: target.right },
        { drag: dragRect.left, target: target.centerX },
        { drag: dragRect.right, target: target.left },
        { drag: dragRect.right, target: target.right },
        { drag: dragRect.right, target: target.centerX },
        { drag: dragRect.centerX, target: target.left },
        { drag: dragRect.centerX, target: target.right },
        { drag: dragRect.centerX, target: target.centerX },
      ];

      for (const align of vAlignments) {
        const diff = Math.abs(align.drag - align.target);
        if (diff <= snapThreshold && !alignedX) {
          snapX = align.target - align.drag;
          alignedX = true;
          break;
        }
      }

      // 水平对齐
      const hAlignments = [
        { drag: dragRect.top, target: target.top },
        { drag: dragRect.top, target: target.bottom },
        { drag: dragRect.top, target: target.centerY },
        { drag: dragRect.bottom, target: target.top },
        { drag: dragRect.bottom, target: target.bottom },
        { drag: dragRect.bottom, target: target.centerY },
        { drag: dragRect.centerY, target: target.top },
        { drag: dragRect.centerY, target: target.bottom },
        { drag: dragRect.centerY, target: target.centerY },
      ];

      for (const align of hAlignments) {
        const diff = Math.abs(align.drag - align.target);
        if (diff <= snapThreshold && !alignedY) {
          snapY = align.target - align.drag;
          alignedY = true;
          break;
        }
      }

      if (alignedX && alignedY) break;
    }

    return { snapX, snapY, alignedX, alignedY };
  };

  return {
    // 状态
    enabled,
    draggingRect,
    otherRects,
    snapOffset,
    snapThreshold,
    
    // 方法
    getRectFromElement,
    startDrag,
    updateDrag,
    updateDragRect,
    endDrag,
    handleSnap,
    applySnap,
    toggleEnabled,
    calculateAlignment,
  };
}

export type UseAlignmentGuidesReturn = ReturnType<typeof useAlignmentGuides>;
