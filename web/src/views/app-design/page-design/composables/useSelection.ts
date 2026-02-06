/**
 * 页面设计器 - 多选管理
 * 支持 Ctrl+点击多选、Shift+点击范围选择、框选功能
 */

import { ref, computed, reactive } from 'vue';

// 选中项的位置信息
export interface SelectionItem {
  rowIndex: number;
  colIndex: number;
  col: any; // 列对象引用
}

// 框选区域
export interface SelectionBox {
  startX: number;
  startY: number;
  endX: number;
  endY: number;
  isSelecting: boolean;
}

/**
 * 多选管理 composable
 */
export function useSelection(layout: { rows: any[] }) {
  // 选中的项目列表
  const selectedItems = ref<SelectionItem[]>([]);
  
  // 最后一次点击的项目（用于 Shift 范围选择）
  const lastClickedItem = ref<SelectionItem | null>(null);
  
  // 框选状态
  const selectionBox = reactive<SelectionBox>({
    startX: 0,
    startY: 0,
    endX: 0,
    endY: 0,
    isSelecting: false
  });

  // 是否有选中项
  const hasSelection = computed(() => selectedItems.value.length > 0);
  
  // 是否多选模式
  const isMultiSelect = computed(() => selectedItems.value.length > 1);
  
  // 选中项数量
  const selectionCount = computed(() => selectedItems.value.length);

  /**
   * 检查项目是否被选中
   */
  const isSelected = (rowIndex: number, colIndex: number): boolean => {
    return selectedItems.value.some(
      item => item.rowIndex === rowIndex && item.colIndex === colIndex
    );
  };

  /**
   * 检查列对象是否被选中
   */
  const isColSelected = (col: any): boolean => {
    return selectedItems.value.some(item => item.col === col);
  };

  /**
   * 获取项目的选中索引
   */
  const getSelectionIndex = (rowIndex: number, colIndex: number): number => {
    return selectedItems.value.findIndex(
      item => item.rowIndex === rowIndex && item.colIndex === colIndex
    );
  };

  /**
   * 单选（清除其他选中，只选中当前项）
   */
  const selectSingle = (rowIndex: number, colIndex: number, col: any) => {
    selectedItems.value = [{ rowIndex, colIndex, col }];
    lastClickedItem.value = { rowIndex, colIndex, col };
  };

  /**
   * 切换选中状态（Ctrl+点击）
   */
  const toggleSelection = (rowIndex: number, colIndex: number, col: any) => {
    const index = getSelectionIndex(rowIndex, colIndex);
    
    if (index === -1) {
      // 添加到选中列表
      selectedItems.value.push({ rowIndex, colIndex, col });
    } else {
      // 从选中列表移除
      selectedItems.value.splice(index, 1);
    }
    
    lastClickedItem.value = { rowIndex, colIndex, col };
  };

  /**
   * 范围选择（Shift+点击）
   */
  const selectRange = (rowIndex: number, colIndex: number, col: any) => {
    if (!lastClickedItem.value) {
      // 没有上次点击的项，直接单选
      selectSingle(rowIndex, colIndex, col);
      return;
    }

    const startRow = Math.min(lastClickedItem.value.rowIndex, rowIndex);
    const endRow = Math.max(lastClickedItem.value.rowIndex, rowIndex);
    const startCol = Math.min(lastClickedItem.value.colIndex, colIndex);
    const endCol = Math.max(lastClickedItem.value.colIndex, colIndex);

    // 清除当前选中
    selectedItems.value = [];

    // 选中范围内的所有项
    for (let r = startRow; r <= endRow; r++) {
      if (r >= 0 && r < layout.rows.length) {
        const row = layout.rows[r];
        for (let c = startCol; c <= endCol; c++) {
          if (c >= 0 && c < row.cols.length) {
            selectedItems.value.push({
              rowIndex: r,
              colIndex: c,
              col: row.cols[c]
            });
          }
        }
      }
    }
  };

  /**
   * 处理点击事件（根据修饰键决定选择模式）
   */
  const handleClick = (
    rowIndex: number, 
    colIndex: number, 
    col: any, 
    event: MouseEvent
  ) => {
    if (event.ctrlKey || event.metaKey) {
      // Ctrl+点击：切换选中
      toggleSelection(rowIndex, colIndex, col);
    } else if (event.shiftKey) {
      // Shift+点击：范围选择
      selectRange(rowIndex, colIndex, col);
    } else {
      // 普通点击：单选
      selectSingle(rowIndex, colIndex, col);
    }
  };

  /**
   * 全选
   */
  const selectAll = () => {
    selectedItems.value = [];
    layout.rows.forEach((row, rowIndex) => {
      row.cols.forEach((col: any, colIndex: number) => {
        selectedItems.value.push({ rowIndex, colIndex, col });
      });
    });
  };

  /**
   * 清除所有选中
   */
  const clearSelection = () => {
    selectedItems.value = [];
    lastClickedItem.value = null;
  };

  /**
   * 添加到选中
   */
  const addToSelection = (rowIndex: number, colIndex: number, col: any) => {
    if (!isSelected(rowIndex, colIndex)) {
      selectedItems.value.push({ rowIndex, colIndex, col });
    }
  };

  /**
   * 从选中移除
   */
  const removeFromSelection = (rowIndex: number, colIndex: number) => {
    const index = getSelectionIndex(rowIndex, colIndex);
    if (index !== -1) {
      selectedItems.value.splice(index, 1);
    }
  };

  // ==================== 框选功能 ====================

  /**
   * 开始框选
   */
  const startBoxSelection = (x: number, y: number) => {
    selectionBox.startX = x;
    selectionBox.startY = y;
    selectionBox.endX = x;
    selectionBox.endY = y;
    selectionBox.isSelecting = true;
  };

  /**
   * 更新框选区域
   */
  const updateBoxSelection = (x: number, y: number) => {
    if (!selectionBox.isSelecting) return;
    selectionBox.endX = x;
    selectionBox.endY = y;
  };

  /**
   * 结束框选
   */
  const endBoxSelection = (
    getElementsInRect: (rect: { left: number; top: number; right: number; bottom: number }) => SelectionItem[]
  ) => {
    if (!selectionBox.isSelecting) return;

    const rect = {
      left: Math.min(selectionBox.startX, selectionBox.endX),
      top: Math.min(selectionBox.startY, selectionBox.endY),
      right: Math.max(selectionBox.startX, selectionBox.endX),
      bottom: Math.max(selectionBox.startY, selectionBox.endY)
    };

    // 获取框选区域内的元素
    const itemsInRect = getElementsInRect(rect);
    
    // 添加到选中列表
    itemsInRect.forEach(item => {
      if (!isSelected(item.rowIndex, item.colIndex)) {
        selectedItems.value.push(item);
      }
    });

    // 重置框选状态
    selectionBox.isSelecting = false;
  };

  /**
   * 取消框选
   */
  const cancelBoxSelection = () => {
    selectionBox.isSelecting = false;
  };

  /**
   * 获取框选区域的样式
   */
  const getBoxSelectionStyle = computed(() => {
    if (!selectionBox.isSelecting) return { display: 'none' };

    const left = Math.min(selectionBox.startX, selectionBox.endX);
    const top = Math.min(selectionBox.startY, selectionBox.endY);
    const width = Math.abs(selectionBox.endX - selectionBox.startX);
    const height = Math.abs(selectionBox.endY - selectionBox.startY);

    return {
      display: 'block',
      position: 'fixed' as const,
      left: `${left}px`,
      top: `${top}px`,
      width: `${width}px`,
      height: `${height}px`,
      border: '1px dashed #3b82f6',
      backgroundColor: 'rgba(59, 130, 246, 0.1)',
      pointerEvents: 'none' as const,
      zIndex: 9999
    };
  });

  // ==================== 批量操作 ====================

  /**
   * 获取所有选中的列对象
   */
  const getSelectedCols = (): any[] => {
    return selectedItems.value.map(item => item.col);
  };

  /**
   * 获取所有选中项的组件信息
   */
  const getSelectedComponents = () => {
    return selectedItems.value
      .filter(item => item.col?.component)
      .map(item => ({
        rowIndex: item.rowIndex,
        colIndex: item.colIndex,
        component: item.col.component,
        props: item.col.props
      }));
  };

  /**
   * 批量删除选中的组件
   */
  const deleteSelected = () => {
    selectedItems.value.forEach(item => {
      if (item.col) {
        item.col.component = null;
        item.col.props = {};
      }
    });
    clearSelection();
  };

  /**
   * 批量修改选中组件的属性
   */
  const updateSelectedProps = (propKey: string, propValue: any) => {
    selectedItems.value.forEach(item => {
      if (item.col?.component) {
        if (!item.col.props) item.col.props = {};
        item.col.props[propKey] = propValue;
      }
    });
  };

  /**
   * 批量修改选中组件的多个属性
   */
  const updateSelectedMultipleProps = (props: Record<string, any>) => {
    selectedItems.value.forEach(item => {
      if (item.col?.component) {
        if (!item.col.props) item.col.props = {};
        Object.assign(item.col.props, props);
      }
    });
  };

  return {
    // 状态
    selectedItems,
    lastClickedItem,
    selectionBox,
    hasSelection,
    isMultiSelect,
    selectionCount,
    
    // 选择操作
    isSelected,
    isColSelected,
    getSelectionIndex,
    selectSingle,
    toggleSelection,
    selectRange,
    handleClick,
    selectAll,
    clearSelection,
    addToSelection,
    removeFromSelection,
    
    // 框选操作
    startBoxSelection,
    updateBoxSelection,
    endBoxSelection,
    cancelBoxSelection,
    getBoxSelectionStyle,
    
    // 批量操作
    getSelectedCols,
    getSelectedComponents,
    deleteSelected,
    updateSelectedProps,
    updateSelectedMultipleProps
  };
}
