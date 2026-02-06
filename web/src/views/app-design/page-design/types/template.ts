/**
 * 页面设计器 - 组件模板类型定义
 * 
 * 定义组件模板库的数据结构，用于预设模板和自定义模板的管理
 * 
 * @module page-design/types/template
 */

/**
 * 模板分类类型
 * - layout: 布局模板（栅格、卡片网格等）
 * - form: 表单模板（筛选表单、输入表单等）
 * - data: 数据展示模板（统计卡片、图表等）
 * - custom: 用户自定义模板
 */
export type TemplateCategory = 'layout' | 'form' | 'data' | 'custom';

/**
 * 组件属性配置
 * 用于定义组件的属性值
 */
export interface ComponentProps {
  /** 组件标题 */
  title?: string;
  /** 图标名称 */
  icon?: string;
  /** 图标类型 */
  iconType?: 'success' | 'warning' | 'error' | 'info';
  /** 数值 */
  value?: string | number;
  /** 标签文本 */
  label?: string;
  /** 趋势值 */
  trend?: number;
  /** 趋势说明 */
  trendLabel?: string;
  /** 格式化类型 */
  format?: 'number' | 'percent' | 'currency';
  /** 字段配置（用于表单组件） */
  fields?: FilterField[];
  /** 其他自定义属性 */
  [key: string]: unknown;
}

/**
 * 筛选字段配置
 * 用于 FilterForm 组件的字段定义
 */
export interface FilterField {
  /** 字段键名 */
  key: string;
  /** 字段标签 */
  label: string;
  /** 字段类型 */
  type: 'input' | 'select' | 'date' | 'daterange' | 'number' | 'switch' | 'text' | 'cascader' | 'tree-select' | 'time' | 'datetime' | 'datetimerange' | 'radio' | 'checkbox' | 'textarea';
  /** 占位符文本（字符串或字符串数组，用于日期范围等） */
  placeholder?: string | string[];
  /** 选项列表（用于 select 类型） */
  options?: Array<{ label: string; value: string | number }>;
  /** 默认值 */
  defaultValue?: unknown;
  /** 栅格跨度 */
  span?: number;
  /** 字段宽度 */
  width?: string;
  /** 是否可清除 */
  clearable?: boolean;
  /** 是否禁用 */
  disabled?: boolean;
  /** 是否多选（用于 select 类型） */
  multiple?: boolean;
  /** 最小值（用于 number 类型） */
  min?: number;
  /** 最大值（用于 number 类型） */
  max?: number;
  /** 步长（用于 number 类型） */
  step?: number;
  /** 行数（用于 textarea 类型） */
  rows?: number;
  /** 时间格式（用于 time 类型） */
  format?: string;
  /** 级联选择策略 */
  checkStrategy?: 'all' | 'parent' | 'child';
}

/**
 * 布局列配置
 * 定义栅格布局中每一列的配置
 */
export interface LayoutColumn {
  /** 栅格跨度 (1-24) */
  span: number;
  /** 组件类型编码 */
  component?: string;
  /** 组件属性 */
  props?: ComponentProps;
  /** 列唯一标识（可选，用于拖拽排序） */
  id?: string;
}

/**
 * 布局行配置
 * 定义栅格布局中每一行的配置
 */
export interface LayoutRow {
  /** 行内的列配置 */
  cols: LayoutColumn[];
  /** 行唯一标识（可选，用于拖拽排序） */
  id?: string;
  /** 行间距 */
  gutter?: number;
}

/**
 * 布局配置
 * 页面的完整布局结构
 */
export interface LayoutConfig {
  /** 布局行列表 */
  rows: LayoutRow[];
  /** 布局类型 */
  type?: 'grid' | 'free';
  /** 全局配置 */
  settings?: LayoutSettings;
}

/**
 * 布局全局设置
 */
export interface LayoutSettings {
  /** 行间距 */
  rowGap?: number;
  /** 列间距 */
  colGap?: number;
  /** 内边距 */
  padding?: number | string;
  /** 背景色 */
  backgroundColor?: string;
}

/**
 * 组件模板
 * 预设模板或用户自定义模板的完整定义
 */
export interface ComponentTemplate {
  /** 模板唯一标识 */
  id: string;
  /** 模板名称 */
  name: string;
  /** 模板分类 */
  category: TemplateCategory;
  /** 模板描述 */
  description: string;
  /** 缩略图 URL 或 Base64 */
  thumbnail: string;
  /** 布局配置 */
  config: LayoutConfig;
  /** 标签列表（用于搜索和筛选） */
  tags: string[];
  /** 创建时间（用于自定义模板） */
  createdAt?: string;
  /** 更新时间（用于自定义模板） */
  updatedAt?: string;
  /** 是否为预设模板 */
  isPreset?: boolean;
  /** 模板版本 */
  version?: string;
}

/**
 * 模板创建输入
 * 用于创建新的自定义模板
 */
export interface TemplateCreateInput {
  /** 模板名称 */
  name: string;
  /** 模板分类 */
  category: TemplateCategory;
  /** 模板描述 */
  description: string;
  /** 布局配置 */
  config: LayoutConfig;
  /** 标签列表 */
  tags?: string[];
  /** 缩略图（可选，可自动生成） */
  thumbnail?: string;
}

/**
 * 模板更新输入
 * 用于更新已有的自定义模板
 */
export interface TemplateUpdateInput {
  /** 模板名称 */
  name?: string;
  /** 模板描述 */
  description?: string;
  /** 布局配置 */
  config?: LayoutConfig;
  /** 标签列表 */
  tags?: string[];
  /** 缩略图 */
  thumbnail?: string;
}

/**
 * 模板筛选参数
 * 用于模板列表的筛选和搜索
 */
export interface TemplateFilterParams {
  /** 搜索关键词 */
  keyword?: string;
  /** 分类筛选 */
  category?: TemplateCategory | 'all';
  /** 标签筛选 */
  tags?: string[];
  /** 是否只显示预设模板 */
  presetOnly?: boolean;
  /** 是否只显示自定义模板 */
  customOnly?: boolean;
}

/**
 * 模板拖拽数据
 * 用于模板拖拽到画布时传递的数据
 */
export interface TemplateDragData {
  /** 数据类型标识 */
  type: 'template';
  /** 模板 ID */
  templateId: string;
  /** 模板配置（可选，用于直接应用） */
  config?: LayoutConfig;
}

/**
 * 模板存储接口
 * 定义模板本地存储的数据结构
 */
export interface TemplateStorage {
  /** 自定义模板列表 */
  templates: ComponentTemplate[];
  /** 存储版本（用于迁移） */
  version: string;
  /** 最后更新时间 */
  lastUpdated: string;
}
