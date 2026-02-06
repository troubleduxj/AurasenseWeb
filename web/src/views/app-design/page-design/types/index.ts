/**
 * 页面设计器类型定义导出
 * 
 * @module page-design/types
 */

// 模板相关类型
export type {
  TemplateCategory,
  ComponentProps,
  FilterField,
  LayoutColumn,
  LayoutRow,
  LayoutConfig,
  LayoutSettings,
  ComponentTemplate,
  TemplateCreateInput,
  TemplateUpdateInput,
  TemplateFilterParams,
  TemplateDragData,
  TemplateStorage,
} from './template';

// 自由布局相关类型
export type {
  LayoutMode,
  Position,
  Size,
  Bounds,
  ResizeDirection,
  AlignDirection,
  DistributeDirection,
  ZIndexAction,
  FreeLayoutComponent,
  ComponentGroup,
  AlignmentLine,
  SnapResult,
  FreeLayoutState,
  DragState,
  ResizeState,
  BoxSelectionState,
  FreeLayoutConfig,
  FreeLayoutHistoryRecord,
  FreeLayoutActionType,
  GridToFreeConvertOptions,
  FreeToGridConvertOptions,
  PageLayoutConfig,
  LayoutConvertResult,
} from './free-layout';

// 响应式配置相关类型
export type {
  BreakpointKey,
  Breakpoint,
  ResponsiveProps,
  ResponsiveLayout,
  DevicePreset,
  ResponsiveState,
} from './responsive';

export { BREAKPOINTS, DEVICE_PRESETS } from './responsive';
