/**
 * 页面设计器 - 自由布局类型定义
 * 
 * 定义自由布局模式的数据结构，支持组件任意位置放置
 * 
 * @module page-design/types/free-layout
 */

/**
 * 布局模式类型
 * - grid: 栅格布局（默认）
 * - free: 自由布局
 */
export type LayoutMode = 'grid' | 'free';

/**
 * 组件位置信息
 */
export interface Position {
  /** X 坐标 (px) */
  x: number;
  /** Y 坐标 (px) */
  y: number;
}

/**
 * 组件尺寸信息
 */
export interface Size {
  /** 宽度 (px) */
  width: number;
  /** 高度 (px) */
  height: number;
}

/**
 * 组件边界信息
 */
export interface Bounds {
  /** 左边界 */
  left: number;
  /** 上边界 */
  top: number;
  /** 右边界 */
  right: number;
  /** 下边界 */
  bottom: number;
}

/**
 * 调整大小方向
 */
export type ResizeDirection = 
  | 'n' | 's' | 'e' | 'w'      // 四边
  | 'nw' | 'ne' | 'sw' | 'se'; // 四角

/**
 * 对齐方向
 */
export type AlignDirection = 
  | 'left' | 'center' | 'right'   // 水平对齐
  | 'top' | 'middle' | 'bottom';  // 垂直对齐

/**
 * 分布方向
 */
export type DistributeDirection = 'horizontal' | 'vertical';

/**
 * 层级操作类型
 */
export type ZIndexAction = 
  | 'bringToFront'   // 置顶
  | 'sendToBack'     // 置底
  | 'bringForward'   // 上移一层
  | 'sendBackward';  // 下移一层

/**
 * 自由布局组件
 */
export interface FreeLayoutComponent {
  /** 组件唯一标识 */
  id: string;
  /** 组件类型编码 */
  type: string;
  /** 组件位置 */
  position: Position;
  /** 组件尺寸 */
  size: Size;
  /** 层级索引 */
  zIndex: number;
  /** 是否锁定（锁定后不可移动/调整大小） */
  locked: boolean;
  /** 是否隐藏 */
  hidden: boolean;
  /** 组合 ID（属于同一组合的组件共享此 ID） */
  groupId?: string;
  /** 组件属性配置 */
  props: Record<string, unknown>;
  /** 组件样式 */
  style?: Record<string, string | number>;
  /** 组件名称（用于大纲树显示） */
  name?: string;
}

/**
 * 组件组合
 */
export interface ComponentGroup {
  /** 组合唯一标识 */
  id: string;
  /** 组合名称 */
  name: string;
  /** 组合内的组件 ID 列表 */
  componentIds: string[];
  /** 组合是否锁定 */
  locked: boolean;
}

/**
 * 对齐辅助线
 */
export interface AlignmentLine {
  /** 辅助线类型 */
  type: 'horizontal' | 'vertical';
  /** 位置 (px) */
  position: number;
  /** 起始点 */
  start: number;
  /** 结束点 */
  end: number;
  /** 对齐类型 */
  alignType: 'edge' | 'center';
}

/**
 * 吸附结果
 */
export interface SnapResult {
  /** 吸附后的 X 坐标 */
  x: number;
  /** 吸附后的 Y 坐标 */
  y: number;
  /** 水平方向是否吸附 */
  snappedX: boolean;
  /** 垂直方向是否吸附 */
  snappedY: boolean;
  /** 显示的辅助线 */
  guides: AlignmentLine[];
}

/**
 * 自由布局状态
 */
export interface FreeLayoutState {
  /** 当前布局模式 */
  mode: LayoutMode;
  /** 自由布局组件列表 */
  components: FreeLayoutComponent[];
  /** 组件组合列表 */
  groups: ComponentGroup[];
  /** 选中的组件 ID 列表 */
  selectedIds: string[];
  /** 剪贴板中的组件 */
  clipboard: FreeLayoutComponent[];
  /** 剪贴板操作类型 */
  clipboardAction: 'copy' | 'cut' | null;
  /** 当前最大 zIndex */
  maxZIndex: number;
  /** 画布尺寸 */
  canvasSize: Size;
  /** 网格大小（用于吸附） */
  gridSize: number;
  /** 是否启用网格吸附 */
  snapToGrid: boolean;
  /** 是否启用组件吸附 */
  snapToComponent: boolean;
  /** 吸附阈值 (px) */
  snapThreshold: number;
}

/**
 * 拖拽状态
 */
export interface DragState {
  /** 是否正在拖拽 */
  isDragging: boolean;
  /** 拖拽的组件 ID */
  componentId: string | null;
  /** 拖拽起始位置 */
  startPosition: Position | null;
  /** 当前拖拽位置 */
  currentPosition: Position | null;
  /** 拖拽偏移量 */
  offset: Position | null;
}

/**
 * 调整大小状态
 */
export interface ResizeState {
  /** 是否正在调整大小 */
  isResizing: boolean;
  /** 调整大小的组件 ID */
  componentId: string | null;
  /** 调整方向 */
  direction: ResizeDirection | null;
  /** 起始尺寸 */
  startSize: Size | null;
  /** 起始位置 */
  startPosition: Position | null;
  /** 鼠标起始位置 */
  startMousePosition: Position | null;
}

/**
 * 框选状态
 */
export interface BoxSelectionState {
  /** 是否正在框选 */
  isSelecting: boolean;
  /** 框选起始点 */
  startPoint: Position | null;
  /** 框选当前点 */
  currentPoint: Position | null;
}

/**
 * 自由布局配置
 */
export interface FreeLayoutConfig {
  /** 画布宽度 */
  canvasWidth: number;
  /** 画布高度 */
  canvasHeight: number;
  /** 网格大小 */
  gridSize: number;
  /** 是否显示网格 */
  showGrid: boolean;
  /** 是否启用网格吸附 */
  snapToGrid: boolean;
  /** 是否启用组件吸附 */
  snapToComponent: boolean;
  /** 吸附阈值 */
  snapThreshold: number;
  /** 最小组件宽度 */
  minComponentWidth: number;
  /** 最小组件高度 */
  minComponentHeight: number;
  /** 背景颜色 */
  backgroundColor: string;
}

/**
 * 自由布局操作历史记录
 */
export interface FreeLayoutHistoryRecord {
  /** 记录 ID */
  id: string;
  /** 操作类型 */
  action: FreeLayoutActionType;
  /** 操作描述 */
  description: string;
  /** 操作前的状态快照 */
  beforeState: FreeLayoutComponent[];
  /** 操作后的状态快照 */
  afterState: FreeLayoutComponent[];
  /** 操作时间 */
  timestamp: number;
}

/**
 * 自由布局操作类型
 */
export type FreeLayoutActionType =
  | 'add'           // 添加组件
  | 'remove'        // 删除组件
  | 'move'          // 移动组件
  | 'resize'        // 调整大小
  | 'zIndex'        // 调整层级
  | 'group'         // 组合
  | 'ungroup'       // 解组
  | 'lock'          // 锁定
  | 'unlock'        // 解锁
  | 'hide'          // 隐藏
  | 'show'          // 显示
  | 'align'         // 对齐
  | 'distribute'    // 分布
  | 'props'         // 修改属性
  | 'style'         // 修改样式
  | 'paste'         // 粘贴
  | 'duplicate';    // 复制

/**
 * 栅格布局转自由布局的转换选项
 */
export interface GridToFreeConvertOptions {
  /** 基础列宽 */
  baseColumnWidth: number;
  /** 行高 */
  rowHeight: number;
  /** 行间距 */
  rowGap: number;
  /** 列间距 */
  colGap: number;
  /** 内边距 */
  padding: number;
}

/**
 * 自由布局转栅格布局的转换选项
 */
export interface FreeToGridConvertOptions {
  /** 栅格列数 */
  columns: number;
  /** 容器宽度 */
  containerWidth: number;
  /** 行高阈值（用于判断是否在同一行） */
  rowThreshold: number;
}

/**
 * 页面配置中的布局模式
 */
export interface PageLayoutConfig {
  /** 布局模式 */
  mode: LayoutMode;
  /** 栅格布局配置（当 mode 为 'grid' 时使用） */
  gridConfig?: {
    rows: import('./template').LayoutRow[];
    settings?: import('./template').LayoutSettings;
  };
  /** 自由布局配置（当 mode 为 'free' 时使用） */
  freeConfig?: {
    components: FreeLayoutComponent[];
    groups: ComponentGroup[];
    canvasSize: Size;
    gridSize: number;
    showGrid: boolean;
    snapToGrid: boolean;
    snapToComponent: boolean;
    backgroundColor: string;
  };
}

/**
 * 布局转换结果
 */
export interface LayoutConvertResult {
  /** 是否成功 */
  success: boolean;
  /** 错误信息 */
  error?: string;
  /** 转换后的数据 */
  data?: PageLayoutConfig;
  /** 转换警告（如有数据丢失） */
  warnings?: string[];
}
