/**
 * 表单设计器类型定义
 * 用于页面设计器的表单设计功能
 */

/** 表单 Schema */
export interface FormSchema {
  /** Schema ID */
  id: string;
  /** 表单名称 */
  name: string;
  /** 表单布局 */
  layout: FormLayout;
  /** 标签宽度 */
  labelWidth: number;
  /** 标签位置 */
  labelPlacement: 'left' | 'top';
  /** 表单字段 */
  fields: FormField[];
  /** 验证规则 */
  rules: FormRules;
  /** 表单动作 */
  actions: FormAction[];
  /** 是否显示必填星号 */
  showRequireMark: boolean;
  /** 栅格列数 */
  cols: number;
  /** 列间距 */
  xGap: number;
  /** 行间距 */
  yGap: number;
}

/** 表单布局类型 */
export type FormLayout = 'horizontal' | 'vertical' | 'inline';

/** 表单字段 */
export interface FormField {
  /** 字段ID */
  id: string;
  /** 字段名称（表单数据key） */
  name: string;
  /** 字段标签 */
  label: string;
  /** 字段类型 */
  type: FormFieldType;
  /** 默认值 */
  defaultValue?: any;
  /** 占位符 */
  placeholder?: string;
  /** 是否必填 */
  required?: boolean;
  /** 是否禁用 */
  disabled?: boolean;
  /** 是否隐藏 */
  hidden?: boolean;
  /** 是否只读 */
  readonly?: boolean;
  /** 栅格占比 */
  span?: number;
  /** 字段属性 */
  props?: Record<string, any>;
  /** 验证规则 */
  rules?: FieldRule[];
  /** 联动配置 */
  linkages?: FieldLinkage[];
  /** 数据源配置（用于select等） */
  dataSource?: FieldDataSource;
  /** 帮助文本 */
  helpText?: string;
  /** 前缀 */
  prefix?: string;
  /** 后缀 */
  suffix?: string;
  /** 排序顺序 */
  order: number;
}

/** 表单字段类型 */
export type FormFieldType =
  // 基础输入
  | 'input'           // 单行文本
  | 'textarea'        // 多行文本
  | 'number'          // 数字输入
  | 'password'        // 密码输入
  // 选择类
  | 'select'          // 下拉选择
  | 'radio'           // 单选框
  | 'checkbox'        // 复选框
  | 'switch'          // 开关
  // 日期时间
  | 'date'            // 日期选择
  | 'datetime'        // 日期时间选择
  | 'daterange'       // 日期范围
  | 'time'            // 时间选择
  | 'timerange'       // 时间范围
  // 高级选择
  | 'cascader'        // 级联选择
  | 'tree-select'     // 树形选择
  | 'transfer'        // 穿梭框
  // 上传
  | 'upload'          // 文件上传
  | 'image-upload'    // 图片上传
  // 特殊
  | 'rich-text'       // 富文本
  | 'code-editor'     // 代码编辑器
  | 'color-picker'    // 颜色选择
  | 'rate'            // 评分
  | 'slider'          // 滑块
  | 'auto-complete'   // 自动完成
  // 布局
  | 'divider'         // 分割线
  | 'title'           // 标题
  | 'custom';         // 自定义组件

/** 字段验证规则 */
export interface FieldRule {
  /** 规则类型 */
  type?: 'string' | 'number' | 'boolean' | 'array' | 'object' | 'email' | 'url' | 'regexp';
  /** 是否必填 */
  required?: boolean;
  /** 错误消息 */
  message?: string;
  /** 触发方式 */
  trigger?: 'blur' | 'change' | 'input' | ('blur' | 'change' | 'input')[];
  /** 最小长度 */
  min?: number;
  /** 最大长度 */
  max?: number;
  /** 正则表达式 */
  pattern?: string;
  /** 自定义验证器 */
  validator?: string; // 函数字符串，运行时解析
  /** 异步验证器 */
  asyncValidator?: string; // 函数字符串，运行时解析
}

/** 字段联动配置 */
export interface FieldLinkage {
  /** 联动ID */
  id: string;
  /** 触发字段 */
  triggerField: string;
  /** 触发条件 */
  condition: LinkageCondition;
  /** 联动动作 */
  action: LinkageAction;
  /** 动作值 */
  value?: any;
  /** 是否启用 */
  enabled: boolean;
}

/** 联动条件 */
export interface LinkageCondition {
  /** 条件类型 */
  type: 'equals' | 'notEquals' | 'contains' | 'notContains' | 'gt' | 'gte' | 'lt' | 'lte' | 'empty' | 'notEmpty' | 'expression';
  /** 比较值 */
  value?: any;
  /** 表达式（type为expression时使用） */
  expression?: string;
}

/** 联动动作 */
export type LinkageAction =
  | 'show'        // 显示字段
  | 'hide'        // 隐藏字段
  | 'enable'      // 启用字段
  | 'disable'     // 禁用字段
  | 'setValue'    // 设置值
  | 'setOptions'  // 设置选项
  | 'setRequired' // 设置必填
  | 'clearValue'; // 清空值

/** 字段数据源配置 */
export interface FieldDataSource {
  /** 数据源类型 */
  type: 'static' | 'api' | 'dataView' | 'dict';
  /** 静态选项 */
  options?: FieldOption[];
  /** API 配置 */
  api?: {
    url: string;
    method: 'GET' | 'POST';
    params?: Record<string, any>;
    labelField: string;
    valueField: string;
  };
  /** DataView 编码 */
  dataViewCode?: string;
  /** 字典编码 */
  dictCode?: string;
  /** 是否支持搜索 */
  searchable?: boolean;
  /** 是否远程搜索 */
  remote?: boolean;
}

/** 字段选项 */
export interface FieldOption {
  /** 选项标签 */
  label: string;
  /** 选项值 */
  value: any;
  /** 是否禁用 */
  disabled?: boolean;
  /** 子选项（用于级联） */
  children?: FieldOption[];
}

/** 表单验证规则集合 */
export type FormRules = Record<string, FieldRule[]>;

/** 表单动作 */
export interface FormAction {
  /** 动作ID */
  id: string;
  /** 动作类型 */
  type: 'submit' | 'reset' | 'cancel' | 'custom';
  /** 按钮文本 */
  text: string;
  /** 按钮类型 */
  buttonType?: 'default' | 'primary' | 'info' | 'success' | 'warning' | 'error';
  /** 是否显示 */
  visible: boolean;
  /** 是否禁用 */
  disabled?: boolean;
  /** 是否加载中 */
  loading?: boolean;
  /** 自定义处理函数 */
  handler?: string;
  /** 排序顺序 */
  order: number;
}

/** 表单模板 */
export interface FormTemplate {
  /** 模板ID */
  id: string;
  /** 模板名称 */
  name: string;
  /** 模板描述 */
  description?: string;
  /** 模板分类 */
  category: string;
  /** 模板缩略图 */
  thumbnail?: string;
  /** 表单Schema */
  schema: FormSchema;
  /** 是否预设模板 */
  isPreset: boolean;
  /** 创建时间 */
  createdAt?: string;
  /** 更新时间 */
  updatedAt?: string;
}

/** 表单设计器状态 */
export interface FormDesignerState {
  /** 当前Schema */
  schema: FormSchema;
  /** 选中的字段ID */
  selectedFieldId: string | null;
  /** 拖拽中的字段类型 */
  draggingFieldType: FormFieldType | null;
  /** 表单数据 */
  formData: Record<string, any>;
  /** 验证错误 */
  validationErrors: Record<string, string[]>;
  /** 是否预览模式 */
  isPreview: boolean;
  /** 历史记录 */
  history: FormSchema[];
  /** 历史索引 */
  historyIndex: number;
}

/** 字段库分类 */
export interface FieldCategory {
  /** 分类名称 */
  name: string;
  /** 分类标签 */
  label: string;
  /** 分类图标 */
  icon: string;
  /** 字段列表 */
  fields: FieldDefinition[];
}

/** 字段定义 */
export interface FieldDefinition {
  /** 字段类型 */
  type: FormFieldType;
  /** 字段标签 */
  label: string;
  /** 字段图标 */
  icon: string;
  /** 默认属性 */
  defaultProps?: Record<string, any>;
  /** 是否支持验证 */
  validatable?: boolean;
  /** 是否支持数据源 */
  hasDataSource?: boolean;
}

/** 表单上下文 */
export interface FormContext {
  /** 表单数据 */
  formData: Record<string, any>;
  /** 字段状态 */
  fieldStates: Record<string, FieldState>;
  /** 设置字段值 */
  setFieldValue: (name: string, value: any) => void;
  /** 获取字段值 */
  getFieldValue: (name: string) => any;
  /** 验证字段 */
  validateField: (name: string) => Promise<boolean>;
  /** 验证表单 */
  validateForm: () => Promise<boolean>;
  /** 重置表单 */
  resetForm: () => void;
  /** 提交表单 */
  submitForm: () => Promise<void>;
}

/** 字段状态 */
export interface FieldState {
  /** 是否显示 */
  visible: boolean;
  /** 是否禁用 */
  disabled: boolean;
  /** 是否只读 */
  readonly: boolean;
  /** 是否必填 */
  required: boolean;
  /** 验证状态 */
  validationStatus: 'success' | 'error' | 'warning' | 'validating' | null;
  /** 验证消息 */
  validationMessage: string | null;
  /** 选项列表 */
  options?: FieldOption[];
}

/** 字段库配置 */
export const FIELD_CATEGORIES: FieldCategory[] = [
  {
    name: 'basic',
    label: '基础字段',
    icon: 'FormOutlined',
    fields: [
      { type: 'input', label: '单行文本', icon: 'EditOutlined', validatable: true },
      { type: 'textarea', label: '多行文本', icon: 'FileTextOutlined', validatable: true },
      { type: 'number', label: '数字输入', icon: 'NumberOutlined', validatable: true },
      { type: 'password', label: '密码输入', icon: 'LockOutlined', validatable: true },
    ],
  },
  {
    name: 'select',
    label: '选择字段',
    icon: 'CheckSquareOutlined',
    fields: [
      { type: 'select', label: '下拉选择', icon: 'DownOutlined', validatable: true, hasDataSource: true },
      { type: 'radio', label: '单选框', icon: 'CheckCircleOutlined', validatable: true, hasDataSource: true },
      { type: 'checkbox', label: '复选框', icon: 'CheckSquareOutlined', validatable: true, hasDataSource: true },
      { type: 'switch', label: '开关', icon: 'SwapOutlined', validatable: true },
    ],
  },
  {
    name: 'datetime',
    label: '日期时间',
    icon: 'CalendarOutlined',
    fields: [
      { type: 'date', label: '日期选择', icon: 'CalendarOutlined', validatable: true },
      { type: 'datetime', label: '日期时间', icon: 'ClockCircleOutlined', validatable: true },
      { type: 'daterange', label: '日期范围', icon: 'CalendarOutlined', validatable: true },
      { type: 'time', label: '时间选择', icon: 'ClockCircleOutlined', validatable: true },
    ],
  },
  {
    name: 'advanced',
    label: '高级字段',
    icon: 'AppstoreOutlined',
    fields: [
      { type: 'cascader', label: '级联选择', icon: 'ApartmentOutlined', validatable: true, hasDataSource: true },
      { type: 'tree-select', label: '树形选择', icon: 'ClusterOutlined', validatable: true, hasDataSource: true },
      { type: 'upload', label: '文件上传', icon: 'UploadOutlined', validatable: true },
      { type: 'image-upload', label: '图片上传', icon: 'PictureOutlined', validatable: true },
      { type: 'rich-text', label: '富文本', icon: 'FileTextOutlined', validatable: true },
      { type: 'color-picker', label: '颜色选择', icon: 'BgColorsOutlined', validatable: true },
      { type: 'rate', label: '评分', icon: 'StarOutlined', validatable: true },
      { type: 'slider', label: '滑块', icon: 'ControlOutlined', validatable: true },
      { type: 'auto-complete', label: '自动完成', icon: 'SearchOutlined', validatable: true, hasDataSource: true },
    ],
  },
  {
    name: 'layout',
    label: '布局字段',
    icon: 'LayoutOutlined',
    fields: [
      { type: 'divider', label: '分割线', icon: 'LineOutlined', validatable: false },
      { type: 'title', label: '标题', icon: 'FontSizeOutlined', validatable: false },
    ],
  },
];

/** 创建默认表单Schema */
export function createDefaultFormSchema(): FormSchema {
  return {
    id: `form-${Date.now()}`,
    name: '新建表单',
    layout: 'horizontal',
    labelWidth: 100,
    labelPlacement: 'left',
    fields: [],
    rules: {},
    actions: [
      { id: 'submit', type: 'submit', text: '提交', buttonType: 'primary', visible: true, order: 0 },
      { id: 'reset', type: 'reset', text: '重置', buttonType: 'default', visible: true, order: 1 },
    ],
    showRequireMark: true,
    cols: 24,
    xGap: 16,
    yGap: 0,
  };
}

/** 创建默认字段 */
export function createDefaultField(type: FormFieldType): FormField {
  const fieldDef = FIELD_CATEGORIES
    .flatMap(c => c.fields)
    .find(f => f.type === type);

  return {
    id: `field-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
    name: `field_${Date.now()}`,
    label: fieldDef?.label || '新字段',
    type,
    span: 24,
    required: false,
    disabled: false,
    hidden: false,
    readonly: false,
    props: fieldDef?.defaultProps || {},
    rules: [],
    linkages: [],
    order: 0,
  };
}

/** 生成表单验证规则 */
export function generateFormRules(fields: FormField[]): FormRules {
  const rules: FormRules = {};

  for (const field of fields) {
    const fieldRules: FieldRule[] = [];

    // 必填规则
    if (field.required) {
      fieldRules.push({
        required: true,
        message: `${field.label}不能为空`,
        trigger: ['blur', 'change'],
      });
    }

    // 字段自定义规则
    if (field.rules?.length) {
      fieldRules.push(...field.rules);
    }

    if (fieldRules.length > 0) {
      rules[field.name] = fieldRules;
    }
  }

  return rules;
}
