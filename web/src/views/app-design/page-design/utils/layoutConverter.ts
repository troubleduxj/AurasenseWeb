/**
 * 布局转换工具
 * 
 * 提供栅格布局与自由布局之间的双向转换功能
 * 
 * @module page-design/utils/layoutConverter
 */

import type {
  LayoutMode,
  Position,
  Size,
  FreeLayoutComponent,
  ComponentGroup,
  GridToFreeConvertOptions,
  FreeToGridConvertOptions,
  PageLayoutConfig,
  LayoutConvertResult,
} from '../types/free-layout';
import type { LayoutRow, LayoutColumn, LayoutSettings } from '../types/template';

// 生成唯一 ID
function generateId(): string {
  return `comp_${Date.now()}_${Math.random().toString(36).substring(2, 11)}`;
}

// 深拷贝
function deepClone<T>(obj: T): T {
  return JSON.parse(JSON.stringify(obj));
}

/**
 * 默认栅格转自由布局选项
 */
export const DEFAULT_GRID_TO_FREE_OPTIONS: GridToFreeConvertOptions = {
  baseColumnWidth: 50,
  rowHeight: 150,
  rowGap: 16,
  colGap: 12,
  padding: 16,
};

/**
 * 默认自由转栅格布局选项
 */
export const DEFAULT_FREE_TO_GRID_OPTIONS: FreeToGridConvertOptions = {
  columns: 24,
  containerWidth: 1200,
  rowThreshold: 50,
};

/**
 * 栅格布局转自由布局
 * 
 * 将栅格布局的行列结构转换为自由布局的绝对定位组件
 * 
 * @param rows - 栅格布局的行配置
 * @param options - 转换选项
 * @returns 转换结果
 */
export function convertGridToFree(
  rows: LayoutRow[],
  options: Partial<GridToFreeConvertOptions> = {}
): LayoutConvertResult {
  const opts = { ...DEFAULT_GRID_TO_FREE_OPTIONS, ...options };
  const { baseColumnWidth, rowHeight, rowGap, colGap, padding } = opts;
  
  const warnings: string[] = [];
  const components: FreeLayoutComponent[] = [];
  const groups: ComponentGroup[] = [];
  
  let currentY = padding;
  let maxZIndex = 0;

  try {
    rows.forEach((row, rowIndex) => {
      let currentX = padding;
      const rowComponents: FreeLayoutComponent[] = [];
      
      row.cols.forEach((col, colIndex) => {
        const width = col.span * baseColumnWidth - colGap;
        
        if (col.component) {
          maxZIndex++;
          const component: FreeLayoutComponent = {
            id: col.id || generateId(),
            type: col.component,
            position: { x: currentX, y: currentY },
            size: { width, height: rowHeight },
            zIndex: maxZIndex,
            locked: false,
            hidden: false,
            props: col.props ? deepClone(col.props) : {},
            name: col.props?.title as string || `${col.component}_${rowIndex}_${colIndex}`,
          };
          components.push(component);
          rowComponents.push(component);
        } else {
          // 空列，记录警告
          warnings.push(`行 ${rowIndex + 1} 列 ${colIndex + 1} 为空，已跳过`);
        }
        
        currentX += col.span * baseColumnWidth;
      });
      
      // 如果一行有多个组件，可以考虑自动创建组合
      // 这里暂时不自动创建组合，让用户手动操作
      
      currentY += rowHeight + rowGap;
    });

    // 计算画布尺寸
    const canvasWidth = Math.max(
      1200,
      ...components.map(c => c.position.x + c.size.width + padding)
    );
    const canvasHeight = Math.max(
      800,
      currentY + padding
    );

    const result: PageLayoutConfig = {
      mode: 'free',
      freeConfig: {
        components,
        groups,
        canvasSize: { width: canvasWidth, height: canvasHeight },
        gridSize: 10,
        showGrid: true,
        snapToGrid: true,
        snapToComponent: true,
        backgroundColor: '#ffffff',
      },
    };

    return {
      success: true,
      data: result,
      warnings: warnings.length > 0 ? warnings : undefined,
    };
  } catch (error) {
    return {
      success: false,
      error: `转换失败: ${error instanceof Error ? error.message : '未知错误'}`,
    };
  }
}

/**
 * 自由布局转栅格布局
 * 
 * 将自由布局的绝对定位组件转换为栅格布局的行列结构
 * 注意：此转换可能会丢失精确的位置信息
 * 
 * @param components - 自由布局组件列表
 * @param options - 转换选项
 * @returns 转换结果
 */
export function convertFreeToGrid(
  components: FreeLayoutComponent[],
  options: Partial<FreeToGridConvertOptions> = {}
): LayoutConvertResult {
  const opts = { ...DEFAULT_FREE_TO_GRID_OPTIONS, ...options };
  const { columns, containerWidth, rowThreshold } = opts;
  const columnWidth = containerWidth / columns;
  
  const warnings: string[] = [];
  const rows: LayoutRow[] = [];

  try {
    // 过滤掉隐藏的组件
    const visibleComponents = components.filter(c => !c.hidden);
    
    if (visibleComponents.length === 0) {
      return {
        success: true,
        data: {
          mode: 'grid',
          gridConfig: { rows: [] },
        },
        warnings: ['没有可见的组件需要转换'],
      };
    }

    // 按 Y 坐标排序
    const sortedComponents = [...visibleComponents].sort(
      (a, b) => a.position.y - b.position.y
    );

    // 按 Y 坐标分组到行
    let currentRow: FreeLayoutComponent[] = [];
    let currentRowY = sortedComponents[0].position.y;

    sortedComponents.forEach(comp => {
      if (Math.abs(comp.position.y - currentRowY) > rowThreshold) {
        // 新的一行
        if (currentRow.length > 0) {
          rows.push(createGridRow(currentRow, columnWidth, columns, warnings));
        }
        currentRow = [comp];
        currentRowY = comp.position.y;
      } else {
        currentRow.push(comp);
      }
    });

    // 处理最后一行
    if (currentRow.length > 0) {
      rows.push(createGridRow(currentRow, columnWidth, columns, warnings));
    }

    // 检查是否有重叠的组件
    const overlappingComponents = findOverlappingComponents(visibleComponents);
    if (overlappingComponents.length > 0) {
      warnings.push(
        `检测到 ${overlappingComponents.length} 对重叠的组件，转换后可能布局异常`
      );
    }

    const result: PageLayoutConfig = {
      mode: 'grid',
      gridConfig: {
        rows,
        settings: {
          rowGap: 16,
          colGap: 12,
          padding: 16,
        },
      },
    };

    return {
      success: true,
      data: result,
      warnings: warnings.length > 0 ? warnings : undefined,
    };
  } catch (error) {
    return {
      success: false,
      error: `转换失败: ${error instanceof Error ? error.message : '未知错误'}`,
    };
  }
}

/**
 * 创建栅格行
 */
function createGridRow(
  components: FreeLayoutComponent[],
  columnWidth: number,
  totalColumns: number,
  warnings: string[]
): LayoutRow {
  // 按 X 坐标排序
  const sorted = [...components].sort((a, b) => a.position.x - b.position.x);
  
  const cols: LayoutColumn[] = [];
  let usedSpan = 0;

  sorted.forEach((comp, index) => {
    // 计算组件应该占用的栅格数
    let span = Math.max(1, Math.min(totalColumns, Math.round(comp.size.width / columnWidth)));
    
    // 确保不超过剩余空间
    if (usedSpan + span > totalColumns) {
      const originalSpan = span;
      span = totalColumns - usedSpan;
      if (span <= 0) {
        warnings.push(
          `组件 "${comp.name || comp.id}" 无法放入当前行，已跳过`
        );
        return;
      }
      warnings.push(
        `组件 "${comp.name || comp.id}" 的宽度从 ${originalSpan} 列调整为 ${span} 列`
      );
    }

    cols.push({
      id: comp.id,
      span,
      component: comp.type,
      props: comp.props as any,
    });

    usedSpan += span;
  });

  // 如果行没有填满，添加空列
  if (usedSpan < totalColumns && cols.length > 0) {
    // 可以选择扩展最后一个组件或保持原样
    // 这里选择保持原样，让用户手动调整
  }

  return { cols };
}

/**
 * 查找重叠的组件
 */
function findOverlappingComponents(
  components: FreeLayoutComponent[]
): Array<[FreeLayoutComponent, FreeLayoutComponent]> {
  const overlapping: Array<[FreeLayoutComponent, FreeLayoutComponent]> = [];

  for (let i = 0; i < components.length; i++) {
    for (let j = i + 1; j < components.length; j++) {
      const a = components[i];
      const b = components[j];

      // 检查是否重叠
      const aRight = a.position.x + a.size.width;
      const aBottom = a.position.y + a.size.height;
      const bRight = b.position.x + b.size.width;
      const bBottom = b.position.y + b.size.height;

      const overlapsX = a.position.x < bRight && aRight > b.position.x;
      const overlapsY = a.position.y < bBottom && aBottom > b.position.y;

      if (overlapsX && overlapsY) {
        overlapping.push([a, b]);
      }
    }
  }

  return overlapping;
}

/**
 * 验证布局配置
 */
export function validateLayoutConfig(config: PageLayoutConfig): {
  valid: boolean;
  errors: string[];
} {
  const errors: string[] = [];

  if (!config.mode) {
    errors.push('缺少布局模式');
  } else if (!['grid', 'free'].includes(config.mode)) {
    errors.push(`无效的布局模式: ${config.mode}`);
  }

  if (config.mode === 'grid') {
    if (!config.gridConfig) {
      errors.push('栅格布局模式缺少 gridConfig');
    } else if (!Array.isArray(config.gridConfig.rows)) {
      errors.push('gridConfig.rows 必须是数组');
    }
  }

  if (config.mode === 'free') {
    if (!config.freeConfig) {
      errors.push('自由布局模式缺少 freeConfig');
    } else {
      if (!Array.isArray(config.freeConfig.components)) {
        errors.push('freeConfig.components 必须是数组');
      }
      if (!config.freeConfig.canvasSize) {
        errors.push('freeConfig 缺少 canvasSize');
      }
    }
  }

  return {
    valid: errors.length === 0,
    errors,
  };
}

/**
 * 合并布局配置
 * 用于将新的布局配置合并到现有配置中
 */
export function mergeLayoutConfig(
  existing: Partial<PageLayoutConfig>,
  incoming: Partial<PageLayoutConfig>
): PageLayoutConfig {
  const result: PageLayoutConfig = {
    mode: incoming.mode || existing.mode || 'grid',
  };

  if (result.mode === 'grid') {
    result.gridConfig = {
      rows: incoming.gridConfig?.rows || existing.gridConfig?.rows || [],
      settings: {
        ...existing.gridConfig?.settings,
        ...incoming.gridConfig?.settings,
      },
    };
  } else {
    result.freeConfig = {
      components: incoming.freeConfig?.components || existing.freeConfig?.components || [],
      groups: incoming.freeConfig?.groups || existing.freeConfig?.groups || [],
      canvasSize: incoming.freeConfig?.canvasSize || existing.freeConfig?.canvasSize || { width: 1200, height: 800 },
      gridSize: incoming.freeConfig?.gridSize ?? existing.freeConfig?.gridSize ?? 10,
      showGrid: incoming.freeConfig?.showGrid ?? existing.freeConfig?.showGrid ?? true,
      snapToGrid: incoming.freeConfig?.snapToGrid ?? existing.freeConfig?.snapToGrid ?? true,
      snapToComponent: incoming.freeConfig?.snapToComponent ?? existing.freeConfig?.snapToComponent ?? true,
      backgroundColor: incoming.freeConfig?.backgroundColor || existing.freeConfig?.backgroundColor || '#ffffff',
    };
  }

  return result;
}

/**
 * 创建空的布局配置
 */
export function createEmptyLayoutConfig(mode: LayoutMode = 'grid'): PageLayoutConfig {
  if (mode === 'grid') {
    return {
      mode: 'grid',
      gridConfig: {
        rows: [],
        settings: {
          rowGap: 16,
          colGap: 12,
          padding: 16,
        },
      },
    };
  }

  return {
    mode: 'free',
    freeConfig: {
      components: [],
      groups: [],
      canvasSize: { width: 1200, height: 800 },
      gridSize: 10,
      showGrid: true,
      snapToGrid: true,
      snapToComponent: true,
      backgroundColor: '#ffffff',
    },
  };
}

/**
 * 估算转换后的画布尺寸
 */
export function estimateCanvasSize(
  rows: LayoutRow[],
  options: Partial<GridToFreeConvertOptions> = {}
): Size {
  const opts = { ...DEFAULT_GRID_TO_FREE_OPTIONS, ...options };
  const { baseColumnWidth, rowHeight, rowGap, padding } = opts;

  const totalHeight = rows.length * (rowHeight + rowGap) + padding * 2 - rowGap;
  const maxWidth = Math.max(
    1200,
    ...rows.map(row => {
      const totalSpan = row.cols.reduce((sum, col) => sum + col.span, 0);
      return totalSpan * baseColumnWidth + padding * 2;
    })
  );

  return {
    width: maxWidth,
    height: Math.max(800, totalHeight),
  };
}
