/**
 * 自由布局 Composable
 * 
 * 提供自由布局模式的核心功能，包括组件位置管理、层级管理、对齐分布等
 * 
 * @module page-design/composables/useFreeLayout
 */

import { ref, reactive, computed, watch, toRaw } from 'vue';
import type {
  LayoutMode,
  Position,
  Size,
  FreeLayoutComponent,
  ComponentGroup,
  FreeLayoutState,
  DragState,
  ResizeState,
  ResizeDirection,
  AlignDirection,
  DistributeDirection,
  ZIndexAction,
  AlignmentLine,
  SnapResult,
  FreeLayoutConfig,
  GridToFreeConvertOptions,
  FreeToGridConvertOptions,
} from '../types/free-layout';
import type { LayoutRow, LayoutColumn } from '../types/template';

// 生成唯一 ID
function generateId(): string {
  return `comp_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

// 深拷贝
function deepClone<T>(obj: T): T {
  return JSON.parse(JSON.stringify(obj));
}

export interface UseFreeLayoutOptions {
  /** 初始配置 */
  config?: Partial<FreeLayoutConfig>;
  /** 状态变化回调 */
  onChange?: (components: FreeLayoutComponent[]) => void;
}

export function useFreeLayout(options: UseFreeLayoutOptions = {}) {
  // 默认配置
  const defaultConfig: FreeLayoutConfig = {
    canvasWidth: 1200,
    canvasHeight: 800,
    gridSize: 10,
    showGrid: true,
    snapToGrid: true,
    snapToComponent: true,
    snapThreshold: 5,
    minComponentWidth: 50,
    minComponentHeight: 30,
    backgroundColor: '#ffffff',
  };

  const config = reactive<FreeLayoutConfig>({
    ...defaultConfig,
    ...options.config,
  });


  // 布局状态
  const state = reactive<FreeLayoutState>({
    mode: 'grid',
    components: [],
    groups: [],
    selectedIds: [],
    clipboard: [],
    clipboardAction: null,
    maxZIndex: 0,
    canvasSize: { width: config.canvasWidth, height: config.canvasHeight },
    gridSize: config.gridSize,
    snapToGrid: config.snapToGrid,
    snapToComponent: config.snapToComponent,
    snapThreshold: config.snapThreshold,
  });

  // 拖拽状态
  const dragState = reactive<DragState>({
    isDragging: false,
    componentId: null,
    startPosition: null,
    currentPosition: null,
    offset: null,
  });

  // 调整大小状态
  const resizeState = reactive<ResizeState>({
    isResizing: false,
    componentId: null,
    direction: null,
    startSize: null,
    startPosition: null,
    startMousePosition: null,
  });

  // 当前显示的对齐辅助线
  const alignmentLines = ref<AlignmentLine[]>([]);

  // ==================== 计算属性 ====================

  /** 是否为自由布局模式 */
  const isFreeMode = computed(() => state.mode === 'free');

  /** 选中的组件列表 */
  const selectedComponents = computed(() => 
    state.components.filter(c => state.selectedIds.includes(c.id))
  );

  /** 是否有选中的组件 */
  const hasSelection = computed(() => state.selectedIds.length > 0);

  /** 是否多选 */
  const isMultiSelect = computed(() => state.selectedIds.length > 1);

  /** 可见的组件（未隐藏） */
  const visibleComponents = computed(() => 
    state.components.filter(c => !c.hidden)
  );

  /** 按层级排序的组件 */
  const sortedComponents = computed(() => 
    [...state.components].sort((a, b) => a.zIndex - b.zIndex)
  );

  // ==================== 布局模式切换 ====================

  /** 切换布局模式 */
  function toggleMode(): void {
    state.mode = state.mode === 'grid' ? 'free' : 'grid';
  }

  /** 设置布局模式 */
  function setMode(mode: LayoutMode): void {
    state.mode = mode;
  }

  // ==================== 组件管理 ====================

  /** 添加组件 */
  function addComponent(
    type: string,
    position: Position,
    size: Size,
    props: Record<string, unknown> = {}
  ): FreeLayoutComponent {
    state.maxZIndex++;
    const component: FreeLayoutComponent = {
      id: generateId(),
      type,
      position: snapToGrid(position),
      size,
      zIndex: state.maxZIndex,
      locked: false,
      hidden: false,
      props,
    };
    state.components.push(component);
    notifyChange();
    return component;
  }

  /** 删除组件 */
  function removeComponent(id: string): void {
    const index = state.components.findIndex(c => c.id === id);
    if (index !== -1) {
      state.components.splice(index, 1);
      state.selectedIds = state.selectedIds.filter(sid => sid !== id);
      notifyChange();
    }
  }

  /** 批量删除组件 */
  function removeComponents(ids: string[]): void {
    state.components = state.components.filter(c => !ids.includes(c.id));
    state.selectedIds = state.selectedIds.filter(sid => !ids.includes(sid));
    notifyChange();
  }

  /** 获取组件 */
  function getComponent(id: string): FreeLayoutComponent | undefined {
    return state.components.find(c => c.id === id);
  }

  /** 更新组件 */
  function updateComponent(id: string, updates: Partial<FreeLayoutComponent>): void {
    const component = getComponent(id);
    if (component) {
      Object.assign(component, updates);
      notifyChange();
    }
  }

  /** 复制组件 */
  function duplicateComponent(id: string, offset: Position = { x: 20, y: 20 }): FreeLayoutComponent | null {
    const source = getComponent(id);
    if (!source) return null;

    state.maxZIndex++;
    const newComponent: FreeLayoutComponent = {
      ...deepClone(source),
      id: generateId(),
      position: {
        x: source.position.x + offset.x,
        y: source.position.y + offset.y,
      },
      zIndex: state.maxZIndex,
      groupId: undefined,
    };
    state.components.push(newComponent);
    notifyChange();
    return newComponent;
  }


  // ==================== 位置与尺寸管理 ====================

  /** 移动组件 */
  function moveComponent(id: string, position: Position): void {
    const component = getComponent(id);
    if (component && !component.locked) {
      component.position = config.snapToGrid ? snapToGrid(position) : position;
      notifyChange();
    }
  }

  /** 批量移动组件 */
  function moveComponents(ids: string[], delta: Position): void {
    ids.forEach(id => {
      const component = getComponent(id);
      if (component && !component.locked) {
        const newPosition = {
          x: component.position.x + delta.x,
          y: component.position.y + delta.y,
        };
        component.position = config.snapToGrid ? snapToGrid(newPosition) : newPosition;
      }
    });
    notifyChange();
  }

  /** 调整组件大小 */
  function resizeComponent(id: string, size: Size, position?: Position): void {
    const component = getComponent(id);
    if (component && !component.locked) {
      component.size = {
        width: Math.max(size.width, config.minComponentWidth),
        height: Math.max(size.height, config.minComponentHeight),
      };
      if (position) {
        component.position = config.snapToGrid ? snapToGrid(position) : position;
      }
      notifyChange();
    }
  }

  /** 网格吸附 */
  function snapToGrid(position: Position): Position {
    if (!config.snapToGrid) return position;
    return {
      x: Math.round(position.x / config.gridSize) * config.gridSize,
      y: Math.round(position.y / config.gridSize) * config.gridSize,
    };
  }

  /** 组件吸附检测 */
  function snapToComponents(
    componentId: string,
    position: Position,
    size: Size
  ): SnapResult {
    const result: SnapResult = {
      x: position.x,
      y: position.y,
      snappedX: false,
      snappedY: false,
      guides: [],
    };

    if (!config.snapToComponent) return result;

    const threshold = config.snapThreshold;
    const otherComponents = state.components.filter(
      c => c.id !== componentId && !c.hidden
    );

    const currentBounds = {
      left: position.x,
      right: position.x + size.width,
      top: position.y,
      bottom: position.y + size.height,
      centerX: position.x + size.width / 2,
      centerY: position.y + size.height / 2,
    };

    // 检测与其他组件的对齐
    for (const other of otherComponents) {
      const otherBounds = {
        left: other.position.x,
        right: other.position.x + other.size.width,
        top: other.position.y,
        bottom: other.position.y + other.size.height,
        centerX: other.position.x + other.size.width / 2,
        centerY: other.position.y + other.size.height / 2,
      };

      // 水平对齐检测
      if (!result.snappedX) {
        // 左边对齐
        if (Math.abs(currentBounds.left - otherBounds.left) < threshold) {
          result.x = otherBounds.left;
          result.snappedX = true;
          result.guides.push(createVerticalGuide(otherBounds.left, currentBounds, otherBounds));
        }
        // 右边对齐
        else if (Math.abs(currentBounds.right - otherBounds.right) < threshold) {
          result.x = otherBounds.right - size.width;
          result.snappedX = true;
          result.guides.push(createVerticalGuide(otherBounds.right, currentBounds, otherBounds));
        }
        // 左边对右边
        else if (Math.abs(currentBounds.left - otherBounds.right) < threshold) {
          result.x = otherBounds.right;
          result.snappedX = true;
          result.guides.push(createVerticalGuide(otherBounds.right, currentBounds, otherBounds));
        }
        // 右边对左边
        else if (Math.abs(currentBounds.right - otherBounds.left) < threshold) {
          result.x = otherBounds.left - size.width;
          result.snappedX = true;
          result.guides.push(createVerticalGuide(otherBounds.left, currentBounds, otherBounds));
        }
        // 中心对齐
        else if (Math.abs(currentBounds.centerX - otherBounds.centerX) < threshold) {
          result.x = otherBounds.centerX - size.width / 2;
          result.snappedX = true;
          result.guides.push(createVerticalGuide(otherBounds.centerX, currentBounds, otherBounds, 'center'));
        }
      }

      // 垂直对齐检测
      if (!result.snappedY) {
        // 顶部对齐
        if (Math.abs(currentBounds.top - otherBounds.top) < threshold) {
          result.y = otherBounds.top;
          result.snappedY = true;
          result.guides.push(createHorizontalGuide(otherBounds.top, currentBounds, otherBounds));
        }
        // 底部对齐
        else if (Math.abs(currentBounds.bottom - otherBounds.bottom) < threshold) {
          result.y = otherBounds.bottom - size.height;
          result.snappedY = true;
          result.guides.push(createHorizontalGuide(otherBounds.bottom, currentBounds, otherBounds));
        }
        // 顶部对底部
        else if (Math.abs(currentBounds.top - otherBounds.bottom) < threshold) {
          result.y = otherBounds.bottom;
          result.snappedY = true;
          result.guides.push(createHorizontalGuide(otherBounds.bottom, currentBounds, otherBounds));
        }
        // 底部对顶部
        else if (Math.abs(currentBounds.bottom - otherBounds.top) < threshold) {
          result.y = otherBounds.top - size.height;
          result.snappedY = true;
          result.guides.push(createHorizontalGuide(otherBounds.top, currentBounds, otherBounds));
        }
        // 中心对齐
        else if (Math.abs(currentBounds.centerY - otherBounds.centerY) < threshold) {
          result.y = otherBounds.centerY - size.height / 2;
          result.snappedY = true;
          result.guides.push(createHorizontalGuide(otherBounds.centerY, currentBounds, otherBounds, 'center'));
        }
      }
    }

    return result;
  }

  function createVerticalGuide(x: number, current: any, other: any, alignType: 'edge' | 'center' = 'edge'): AlignmentLine {
    return {
      type: 'vertical',
      position: x,
      start: Math.min(current.top, other.top),
      end: Math.max(current.bottom, other.bottom),
      alignType,
    };
  }

  function createHorizontalGuide(y: number, current: any, other: any, alignType: 'edge' | 'center' = 'edge'): AlignmentLine {
    return {
      type: 'horizontal',
      position: y,
      start: Math.min(current.left, other.left),
      end: Math.max(current.right, other.right),
      alignType,
    };
  }


  // ==================== 层级管理 ====================

  /** 置顶 */
  function bringToFront(id: string): void {
    const component = getComponent(id);
    if (component) {
      state.maxZIndex++;
      component.zIndex = state.maxZIndex;
      notifyChange();
    }
  }

  /** 置底 */
  function sendToBack(id: string): void {
    const component = getComponent(id);
    if (component) {
      // 将所有其他组件的 zIndex 加 1
      state.components.forEach(c => {
        if (c.id !== id) c.zIndex++;
      });
      component.zIndex = 1;
      notifyChange();
    }
  }

  /** 上移一层 */
  function bringForward(id: string): void {
    const component = getComponent(id);
    if (!component) return;

    const currentZ = component.zIndex;
    const above = state.components
      .filter(c => c.zIndex > currentZ)
      .sort((a, b) => a.zIndex - b.zIndex)[0];

    if (above) {
      const tempZ = component.zIndex;
      component.zIndex = above.zIndex;
      above.zIndex = tempZ;
      notifyChange();
    }
  }

  /** 下移一层 */
  function sendBackward(id: string): void {
    const component = getComponent(id);
    if (!component) return;

    const currentZ = component.zIndex;
    const below = state.components
      .filter(c => c.zIndex < currentZ)
      .sort((a, b) => b.zIndex - a.zIndex)[0];

    if (below) {
      const tempZ = component.zIndex;
      component.zIndex = below.zIndex;
      below.zIndex = tempZ;
      notifyChange();
    }
  }

  /** 执行层级操作 */
  function changeZIndex(id: string, action: ZIndexAction): void {
    switch (action) {
      case 'bringToFront':
        bringToFront(id);
        break;
      case 'sendToBack':
        sendToBack(id);
        break;
      case 'bringForward':
        bringForward(id);
        break;
      case 'sendBackward':
        sendBackward(id);
        break;
    }
  }

  // ==================== 选择管理 ====================

  /** 选择组件 */
  function selectComponent(id: string, addToSelection = false): void {
    if (addToSelection) {
      if (!state.selectedIds.includes(id)) {
        state.selectedIds.push(id);
      }
    } else {
      state.selectedIds = [id];
    }
  }

  /** 取消选择组件 */
  function deselectComponent(id: string): void {
    state.selectedIds = state.selectedIds.filter(sid => sid !== id);
  }

  /** 切换选择状态 */
  function toggleSelection(id: string): void {
    if (state.selectedIds.includes(id)) {
      deselectComponent(id);
    } else {
      state.selectedIds.push(id);
    }
  }

  /** 全选 */
  function selectAll(): void {
    state.selectedIds = state.components.filter(c => !c.hidden && !c.locked).map(c => c.id);
  }

  /** 清除选择 */
  function clearSelection(): void {
    state.selectedIds = [];
  }

  /** 框选组件 */
  function selectByRect(rect: { x: number; y: number; width: number; height: number }): void {
    const selected: string[] = [];
    state.components.forEach(c => {
      if (c.hidden || c.locked) return;
      
      // 检查组件是否与选择框相交
      const intersects = !(
        c.position.x + c.size.width < rect.x ||
        c.position.x > rect.x + rect.width ||
        c.position.y + c.size.height < rect.y ||
        c.position.y > rect.y + rect.height
      );
      
      if (intersects) {
        selected.push(c.id);
      }
    });
    state.selectedIds = selected;
  }

  // ==================== 对齐与分布 ====================

  /** 对齐组件 */
  function alignComponents(ids: string[], direction: AlignDirection): void {
    if (ids.length < 2) return;

    const components = ids.map(id => getComponent(id)).filter(Boolean) as FreeLayoutComponent[];
    if (components.length < 2) return;

    let targetValue: number;

    switch (direction) {
      case 'left':
        targetValue = Math.min(...components.map(c => c.position.x));
        components.forEach(c => { c.position.x = targetValue; });
        break;
      case 'center':
        const centerXs = components.map(c => c.position.x + c.size.width / 2);
        targetValue = (Math.min(...centerXs) + Math.max(...centerXs)) / 2;
        components.forEach(c => { c.position.x = targetValue - c.size.width / 2; });
        break;
      case 'right':
        targetValue = Math.max(...components.map(c => c.position.x + c.size.width));
        components.forEach(c => { c.position.x = targetValue - c.size.width; });
        break;
      case 'top':
        targetValue = Math.min(...components.map(c => c.position.y));
        components.forEach(c => { c.position.y = targetValue; });
        break;
      case 'middle':
        const centerYs = components.map(c => c.position.y + c.size.height / 2);
        targetValue = (Math.min(...centerYs) + Math.max(...centerYs)) / 2;
        components.forEach(c => { c.position.y = targetValue - c.size.height / 2; });
        break;
      case 'bottom':
        targetValue = Math.max(...components.map(c => c.position.y + c.size.height));
        components.forEach(c => { c.position.y = targetValue - c.size.height; });
        break;
    }

    notifyChange();
  }

  /** 分布组件 */
  function distributeComponents(ids: string[], direction: DistributeDirection): void {
    if (ids.length < 3) return;

    const components = ids.map(id => getComponent(id)).filter(Boolean) as FreeLayoutComponent[];
    if (components.length < 3) return;

    if (direction === 'horizontal') {
      // 按 X 坐标排序
      components.sort((a, b) => a.position.x - b.position.x);
      const first = components[0];
      const last = components[components.length - 1];
      const totalWidth = components.reduce((sum, c) => sum + c.size.width, 0);
      const availableSpace = (last.position.x + last.size.width) - first.position.x - totalWidth;
      const gap = availableSpace / (components.length - 1);

      let currentX = first.position.x + first.size.width + gap;
      for (let i = 1; i < components.length - 1; i++) {
        components[i].position.x = currentX;
        currentX += components[i].size.width + gap;
      }
    } else {
      // 按 Y 坐标排序
      components.sort((a, b) => a.position.y - b.position.y);
      const first = components[0];
      const last = components[components.length - 1];
      const totalHeight = components.reduce((sum, c) => sum + c.size.height, 0);
      const availableSpace = (last.position.y + last.size.height) - first.position.y - totalHeight;
      const gap = availableSpace / (components.length - 1);

      let currentY = first.position.y + first.size.height + gap;
      for (let i = 1; i < components.length - 1; i++) {
        components[i].position.y = currentY;
        currentY += components[i].size.height + gap;
      }
    }

    notifyChange();
  }


  // ==================== 组合管理 ====================

  /** 创建组合 */
  function groupComponents(ids: string[]): ComponentGroup | null {
    if (ids.length < 2) return null;

    const groupId = generateId();
    const group: ComponentGroup = {
      id: groupId,
      name: `组合 ${state.groups.length + 1}`,
      componentIds: [...ids],
      locked: false,
    };

    // 更新组件的 groupId
    ids.forEach(id => {
      const component = getComponent(id);
      if (component) {
        component.groupId = groupId;
      }
    });

    state.groups.push(group);
    notifyChange();
    return group;
  }

  /** 解散组合 */
  function ungroupComponents(groupId: string): void {
    const groupIndex = state.groups.findIndex(g => g.id === groupId);
    if (groupIndex === -1) return;

    const group = state.groups[groupIndex];
    
    // 清除组件的 groupId
    group.componentIds.forEach(id => {
      const component = getComponent(id);
      if (component) {
        component.groupId = undefined;
      }
    });

    state.groups.splice(groupIndex, 1);
    notifyChange();
  }

  /** 获取组合 */
  function getGroup(groupId: string): ComponentGroup | undefined {
    return state.groups.find(g => g.id === groupId);
  }

  /** 获取组件所属的组合 */
  function getComponentGroup(componentId: string): ComponentGroup | undefined {
    const component = getComponent(componentId);
    if (!component?.groupId) return undefined;
    return getGroup(component.groupId);
  }

  // ==================== 锁定与隐藏 ====================

  /** 锁定组件 */
  function lockComponent(id: string): void {
    const component = getComponent(id);
    if (component) {
      component.locked = true;
      notifyChange();
    }
  }

  /** 解锁组件 */
  function unlockComponent(id: string): void {
    const component = getComponent(id);
    if (component) {
      component.locked = false;
      notifyChange();
    }
  }

  /** 隐藏组件 */
  function hideComponent(id: string): void {
    const component = getComponent(id);
    if (component) {
      component.hidden = true;
      state.selectedIds = state.selectedIds.filter(sid => sid !== id);
      notifyChange();
    }
  }

  /** 显示组件 */
  function showComponent(id: string): void {
    const component = getComponent(id);
    if (component) {
      component.hidden = false;
      notifyChange();
    }
  }

  // ==================== 剪贴板操作 ====================

  /** 复制选中的组件 */
  function copySelected(): void {
    if (state.selectedIds.length === 0) return;
    state.clipboard = state.selectedIds
      .map(id => getComponent(id))
      .filter(Boolean)
      .map(c => deepClone(c!));
    state.clipboardAction = 'copy';
  }

  /** 剪切选中的组件 */
  function cutSelected(): void {
    if (state.selectedIds.length === 0) return;
    state.clipboard = state.selectedIds
      .map(id => getComponent(id))
      .filter(Boolean)
      .map(c => deepClone(c!));
    state.clipboardAction = 'cut';
    removeComponents(state.selectedIds);
  }

  /** 粘贴组件 */
  function paste(offset: Position = { x: 20, y: 20 }): FreeLayoutComponent[] {
    if (state.clipboard.length === 0) return [];

    const newComponents: FreeLayoutComponent[] = [];
    const newIds: string[] = [];

    state.clipboard.forEach(source => {
      state.maxZIndex++;
      const newComponent: FreeLayoutComponent = {
        ...deepClone(source),
        id: generateId(),
        position: {
          x: source.position.x + offset.x,
          y: source.position.y + offset.y,
        },
        zIndex: state.maxZIndex,
        groupId: undefined,
      };
      state.components.push(newComponent);
      newComponents.push(newComponent);
      newIds.push(newComponent.id);
    });

    // 选中粘贴的组件
    state.selectedIds = newIds;

    // 如果是剪切操作，清空剪贴板
    if (state.clipboardAction === 'cut') {
      state.clipboard = [];
      state.clipboardAction = null;
    }

    notifyChange();
    return newComponents;
  }

  // ==================== 布局转换 ====================

  /** 栅格布局转自由布局 */
  function convertFromGridLayout(
    rows: LayoutRow[],
    options: GridToFreeConvertOptions = {
      baseColumnWidth: 50,
      rowHeight: 150,
      rowGap: 16,
      colGap: 12,
      padding: 16,
    }
  ): void {
    const { baseColumnWidth, rowHeight, rowGap, colGap, padding } = options;
    const newComponents: FreeLayoutComponent[] = [];
    let currentY = padding;

    rows.forEach((row) => {
      let currentX = padding;
      
      row.cols.forEach((col) => {
        if (col.component) {
          state.maxZIndex++;
          const width = col.span * baseColumnWidth - colGap;
          
          newComponents.push({
            id: col.id || generateId(),
            type: col.component,
            position: { x: currentX, y: currentY },
            size: { width, height: rowHeight },
            zIndex: state.maxZIndex,
            locked: false,
            hidden: false,
            props: col.props || {},
          });
        }
        currentX += col.span * baseColumnWidth;
      });
      
      currentY += rowHeight + rowGap;
    });

    state.components = newComponents;
    state.mode = 'free';
    notifyChange();
  }

  /** 自由布局转栅格布局 */
  function convertToGridLayout(
    options: FreeToGridConvertOptions = {
      columns: 24,
      containerWidth: 1200,
      rowThreshold: 50,
    }
  ): LayoutRow[] {
    const { columns, containerWidth, rowThreshold } = options;
    const columnWidth = containerWidth / columns;

    // 按 Y 坐标分组到行
    const sortedComponents = [...state.components]
      .filter(c => !c.hidden)
      .sort((a, b) => a.position.y - b.position.y);

    const rows: LayoutRow[] = [];
    let currentRow: FreeLayoutComponent[] = [];
    let currentRowY = sortedComponents[0]?.position.y || 0;

    sortedComponents.forEach(comp => {
      if (Math.abs(comp.position.y - currentRowY) > rowThreshold) {
        // 新的一行
        if (currentRow.length > 0) {
          rows.push(createGridRow(currentRow, columnWidth, columns));
        }
        currentRow = [comp];
        currentRowY = comp.position.y;
      } else {
        currentRow.push(comp);
      }
    });

    // 处理最后一行
    if (currentRow.length > 0) {
      rows.push(createGridRow(currentRow, columnWidth, columns));
    }

    return rows;
  }

  function createGridRow(components: FreeLayoutComponent[], columnWidth: number, totalColumns: number): LayoutRow {
    // 按 X 坐标排序
    const sorted = [...components].sort((a, b) => a.position.x - b.position.x);
    
    const cols: LayoutColumn[] = sorted.map(comp => {
      const span = Math.max(1, Math.min(totalColumns, Math.round(comp.size.width / columnWidth)));
      return {
        id: comp.id,
        span,
        component: comp.type,
        props: comp.props as any,
      };
    });

    return { cols };
  }


  // ==================== 拖拽处理 ====================

  /** 开始拖拽 */
  function startDrag(componentId: string, mousePosition: Position): void {
    const component = getComponent(componentId);
    if (!component || component.locked) return;

    dragState.isDragging = true;
    dragState.componentId = componentId;
    dragState.startPosition = { ...component.position };
    dragState.currentPosition = { ...component.position };
    // 注意：mousePosition 可能是屏幕坐标或画布坐标，取决于调用方
    // 这里不再计算 offset，因为 FreeLayoutItem 已经处理了坐标转换
    dragState.offset = { x: 0, y: 0 };
  }

  /** 更新拖拽位置 */
  function updateDrag(canvasPosition: Position): void {
    if (!dragState.isDragging || !dragState.componentId) return;

    const component = getComponent(dragState.componentId);
    if (!component) return;

    // canvasPosition 已经是画布坐标（由 FreeLayoutItem 转换），直接使用
    const newPosition = {
      x: canvasPosition.x,
      y: canvasPosition.y,
    };

    // 应用吸附
    const snapResult = snapToComponents(dragState.componentId, newPosition, component.size);
    alignmentLines.value = snapResult.guides;

    dragState.currentPosition = {
      x: snapResult.snappedX ? snapResult.x : newPosition.x,
      y: snapResult.snappedY ? snapResult.y : newPosition.y,
    };

    // 如果启用网格吸附且没有组件吸附
    if (config.snapToGrid && !snapResult.snappedX && !snapResult.snappedY) {
      dragState.currentPosition = snapToGrid(dragState.currentPosition);
    }

    component.position = dragState.currentPosition;
  }

  /** 结束拖拽 */
  function endDrag(): void {
    if (dragState.isDragging && dragState.componentId) {
      notifyChange();
    }

    dragState.isDragging = false;
    dragState.componentId = null;
    dragState.startPosition = null;
    dragState.currentPosition = null;
    dragState.offset = null;
    alignmentLines.value = [];
  }

  /** 取消拖拽 */
  function cancelDrag(): void {
    if (dragState.isDragging && dragState.componentId && dragState.startPosition) {
      const component = getComponent(dragState.componentId);
      if (component) {
        component.position = dragState.startPosition;
      }
    }
    endDrag();
  }

  // ==================== 调整大小处理 ====================

  /** 开始调整大小 */
  function startResize(componentId: string, direction: ResizeDirection, mousePosition: Position): void {
    const component = getComponent(componentId);
    if (!component || component.locked) return;

    resizeState.isResizing = true;
    resizeState.componentId = componentId;
    resizeState.direction = direction;
    resizeState.startSize = { ...component.size };
    resizeState.startPosition = { ...component.position };
    resizeState.startMousePosition = { ...mousePosition };
  }

  /** 更新调整大小 */
  function updateResize(mousePosition: Position): void {
    if (!resizeState.isResizing || !resizeState.componentId || !resizeState.direction) return;
    if (!resizeState.startSize || !resizeState.startPosition || !resizeState.startMousePosition) return;

    const component = getComponent(resizeState.componentId);
    if (!component) return;

    const deltaX = mousePosition.x - resizeState.startMousePosition.x;
    const deltaY = mousePosition.y - resizeState.startMousePosition.y;

    let newWidth = resizeState.startSize.width;
    let newHeight = resizeState.startSize.height;
    let newX = resizeState.startPosition.x;
    let newY = resizeState.startPosition.y;

    const direction = resizeState.direction;

    // 处理水平方向
    if (direction.includes('e')) {
      newWidth = resizeState.startSize.width + deltaX;
    } else if (direction.includes('w')) {
      newWidth = resizeState.startSize.width - deltaX;
      newX = resizeState.startPosition.x + deltaX;
    }

    // 处理垂直方向
    if (direction.includes('s')) {
      newHeight = resizeState.startSize.height + deltaY;
    } else if (direction.includes('n')) {
      newHeight = resizeState.startSize.height - deltaY;
      newY = resizeState.startPosition.y + deltaY;
    }

    // 应用最小尺寸限制
    if (newWidth < config.minComponentWidth) {
      if (direction.includes('w')) {
        newX = resizeState.startPosition.x + resizeState.startSize.width - config.minComponentWidth;
      }
      newWidth = config.minComponentWidth;
    }
    if (newHeight < config.minComponentHeight) {
      if (direction.includes('n')) {
        newY = resizeState.startPosition.y + resizeState.startSize.height - config.minComponentHeight;
      }
      newHeight = config.minComponentHeight;
    }

    // 应用网格吸附
    if (config.snapToGrid) {
      newWidth = Math.round(newWidth / config.gridSize) * config.gridSize;
      newHeight = Math.round(newHeight / config.gridSize) * config.gridSize;
      newX = Math.round(newX / config.gridSize) * config.gridSize;
      newY = Math.round(newY / config.gridSize) * config.gridSize;
    }

    component.size = { width: newWidth, height: newHeight };
    component.position = { x: newX, y: newY };
  }

  /** 结束调整大小 */
  function endResize(): void {
    if (resizeState.isResizing && resizeState.componentId) {
      notifyChange();
    }

    resizeState.isResizing = false;
    resizeState.componentId = null;
    resizeState.direction = null;
    resizeState.startSize = null;
    resizeState.startPosition = null;
    resizeState.startMousePosition = null;
  }

  // ==================== 工具方法 ====================

  /** 通知状态变化 */
  function notifyChange(): void {
    if (options.onChange) {
      options.onChange(toRaw(state.components));
    }
  }

  /** 清空所有组件 */
  function clearAll(): void {
    state.components = [];
    state.groups = [];
    state.selectedIds = [];
    state.maxZIndex = 0;
    notifyChange();
  }

  /** 加载组件 */
  function loadComponents(components: FreeLayoutComponent[]): void {
    state.components = deepClone(components);
    state.maxZIndex = Math.max(0, ...components.map(c => c.zIndex));
    state.selectedIds = [];
  }

  /** 获取所有组件 */
  function getAllComponents(): FreeLayoutComponent[] {
    return toRaw(state.components);
  }

  /** 更新配置 */
  function updateConfig(newConfig: Partial<FreeLayoutConfig>): void {
    Object.assign(config, newConfig);
    state.gridSize = config.gridSize;
    state.snapToGrid = config.snapToGrid;
    state.snapToComponent = config.snapToComponent;
    state.snapThreshold = config.snapThreshold;
  }

  // 监听状态变化
  watch(
    () => state.components,
    () => {
      if (options.onChange) {
        options.onChange(toRaw(state.components));
      }
    },
    { deep: true }
  );

  return {
    // 状态
    state,
    config,
    dragState,
    resizeState,
    alignmentLines,

    // 计算属性
    isFreeMode,
    selectedComponents,
    hasSelection,
    isMultiSelect,
    visibleComponents,
    sortedComponents,

    // 布局模式
    toggleMode,
    setMode,

    // 组件管理
    addComponent,
    removeComponent,
    removeComponents,
    getComponent,
    updateComponent,
    duplicateComponent,

    // 位置与尺寸
    moveComponent,
    moveComponents,
    resizeComponent,
    snapToGrid,
    snapToComponents,

    // 层级管理
    bringToFront,
    sendToBack,
    bringForward,
    sendBackward,
    changeZIndex,

    // 选择管理
    selectComponent,
    deselectComponent,
    toggleSelection,
    selectAll,
    clearSelection,
    selectByRect,

    // 对齐与分布
    alignComponents,
    distributeComponents,

    // 组合管理
    groupComponents,
    ungroupComponents,
    getGroup,
    getComponentGroup,

    // 锁定与隐藏
    lockComponent,
    unlockComponent,
    hideComponent,
    showComponent,

    // 剪贴板
    copySelected,
    cutSelected,
    paste,

    // 布局转换
    convertFromGridLayout,
    convertToGridLayout,

    // 拖拽处理
    startDrag,
    updateDrag,
    endDrag,
    cancelDrag,

    // 调整大小处理
    startResize,
    updateResize,
    endResize,

    // 工具方法
    clearAll,
    loadComponents,
    getAllComponents,
    updateConfig,
  };
}
