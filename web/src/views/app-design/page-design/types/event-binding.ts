/**
 * 事件绑定类型定义
 * 用于页面设计器的事件与逻辑编排功能
 */

/** 事件绑定 */
export interface EventBinding {
  /** 绑定ID */
  id: string;
  /** 组件ID */
  componentId: string;
  /** 事件名称 */
  eventName: string;
  /** 动作列表 */
  actions: EventAction[];
  /** 是否启用 */
  enabled: boolean;
  /** 描述 */
  description?: string;
}

/** 事件动作 */
export interface EventAction {
  /** 动作ID */
  id: string;
  /** 动作类型 */
  type: ActionType;
  /** 动作配置 */
  config: ActionConfig;
  /** 执行顺序 */
  order: number;
  /** 是否启用 */
  enabled: boolean;
  /** 动作名称 */
  name?: string;
}

/** 动作类型 */
export type ActionType = 
  | 'api'           // API 调用
  | 'navigate'      // 页面跳转
  | 'modal'         // 弹窗
  | 'message'       // 消息提示
  | 'setVariable'   // 设置变量
  | 'logic'         // 逻辑流程
  | 'code'          // 自定义代码
  | 'refresh'       // 刷新数据
  | 'emit';         // 触发事件

/** 动作配置联合类型 */
export type ActionConfig = 
  | ApiActionConfig
  | NavigateActionConfig
  | ModalActionConfig
  | MessageActionConfig
  | SetVariableActionConfig
  | LogicActionConfig
  | CodeActionConfig
  | RefreshActionConfig
  | EmitActionConfig;

/** API 调用配置 */
export interface ApiActionConfig {
  type: 'api';
  /** 请求方法 */
  method: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
  /** 请求 URL */
  url: string;
  /** URL 参数 */
  params?: Record<string, any>;
  /** 请求体 */
  body?: Record<string, any>;
  /** 请求头 */
  headers?: Record<string, string>;
  /** 成功后执行的动作 */
  onSuccess?: EventAction[];
  /** 失败后执行的动作 */
  onError?: EventAction[];
  /** 结果存储变量 */
  resultVariable?: string;
}

/** 页面跳转配置 */
export interface NavigateActionConfig {
  type: 'navigate';
  /** 跳转类型 */
  navigateType: 'push' | 'replace' | 'back' | 'external';
  /** 目标路径 */
  path?: string;
  /** 路由参数 */
  params?: Record<string, any>;
  /** 查询参数 */
  query?: Record<string, any>;
  /** 外部链接 */
  url?: string;
  /** 是否新窗口打开 */
  newWindow?: boolean;
}

/** 弹窗配置 */
export interface ModalActionConfig {
  type: 'modal';
  /** 弹窗类型 */
  modalType: 'dialog' | 'drawer' | 'confirm';
  /** 标题 */
  title?: string;
  /** 内容 */
  content?: string;
  /** 组件名称（用于渲染自定义组件） */
  component?: string;
  /** 组件属性 */
  componentProps?: Record<string, any>;
  /** 宽度 */
  width?: string | number;
  /** 确认按钮文字 */
  confirmText?: string;
  /** 取消按钮文字 */
  cancelText?: string;
  /** 确认后执行的动作 */
  onConfirm?: EventAction[];
  /** 取消后执行的动作 */
  onCancel?: EventAction[];
}

/** 消息提示配置 */
export interface MessageActionConfig {
  type: 'message';
  /** 消息类型 */
  messageType: 'success' | 'error' | 'warning' | 'info' | 'loading';
  /** 消息内容 */
  content: string;
  /** 持续时间（毫秒） */
  duration?: number;
  /** 是否可关闭 */
  closable?: boolean;
}

/** 设置变量配置 */
export interface SetVariableActionConfig {
  type: 'setVariable';
  /** 变量名 */
  variableName: string;
  /** 变量作用域 */
  scope: 'page' | 'global';
  /** 变量值（支持表达式） */
  value: any;
  /** 值类型 */
  valueType: 'static' | 'expression' | 'fromEvent';
}

/** 逻辑流程配置 */
export interface LogicActionConfig {
  type: 'logic';
  /** 流程ID */
  flowId: string;
  /** 流程名称 */
  flowName?: string;
  /** 输入参数 */
  inputs?: Record<string, any>;
  /** 是否等待完成 */
  await?: boolean;
}

/** 自定义代码配置 */
export interface CodeActionConfig {
  type: 'code';
  /** JavaScript 代码 */
  code: string;
  /** 是否异步 */
  async?: boolean;
}

/** 刷新数据配置 */
export interface RefreshActionConfig {
  type: 'refresh';
  /** 刷新目标 */
  target: 'component' | 'page' | 'dataView';
  /** 目标组件ID */
  componentId?: string;
  /** DataView 编码 */
  dataViewCode?: string;
}

/** 触发事件配置 */
export interface EmitActionConfig {
  type: 'emit';
  /** 事件名称 */
  eventName: string;
  /** 目标组件ID（空表示广播） */
  targetComponentId?: string;
  /** 事件数据 */
  payload?: Record<string, any>;
}

/** 组件可用事件定义 */
export interface ComponentEvent {
  /** 事件名称 */
  name: string;
  /** 事件标签 */
  label: string;
  /** 事件描述 */
  description?: string;
  /** 事件参数 */
  params?: EventParam[];
}

/** 事件参数 */
export interface EventParam {
  /** 参数名 */
  name: string;
  /** 参数类型 */
  type: string;
  /** 参数描述 */
  description?: string;
}

/** 页面变量 */
export interface PageVariable {
  /** 变量名 */
  name: string;
  /** 变量类型 */
  type: 'string' | 'number' | 'boolean' | 'object' | 'array';
  /** 默认值 */
  defaultValue?: any;
  /** 当前值 */
  value?: any;
  /** 描述 */
  description?: string;
}

/** 事件执行上下文 */
export interface EventContext {
  /** 事件数据 */
  event: any;
  /** 触发组件ID */
  componentId: string;
  /** 页面变量 */
  pageVariables: Record<string, any>;
  /** 全局变量 */
  globalVariables: Record<string, any>;
  /** 组件引用 */
  componentRefs: Record<string, any>;
}

/** 动作执行结果 */
export interface ActionResult {
  /** 是否成功 */
  success: boolean;
  /** 返回数据 */
  data?: any;
  /** 错误信息 */
  error?: string;
  /** 是否继续执行后续动作 */
  continue: boolean;
}

/** 组件事件映射表 */
export const COMPONENT_EVENTS: Record<string, ComponentEvent[]> = {
  // 通用事件
  common: [
    { name: 'click', label: '点击', description: '组件被点击时触发' },
    { name: 'dblclick', label: '双击', description: '组件被双击时触发' },
    { name: 'mouseenter', label: '鼠标进入', description: '鼠标进入组件时触发' },
    { name: 'mouseleave', label: '鼠标离开', description: '鼠标离开组件时触发' },
  ],
  // 按钮事件
  button: [
    { name: 'click', label: '点击', description: '按钮被点击时触发' },
  ],
  // 输入框事件
  input: [
    { name: 'change', label: '值变化', description: '输入值变化时触发', params: [{ name: 'value', type: 'string', description: '新值' }] },
    { name: 'focus', label: '获得焦点', description: '输入框获得焦点时触发' },
    { name: 'blur', label: '失去焦点', description: '输入框失去焦点时触发' },
    { name: 'enter', label: '回车', description: '按下回车键时触发' },
  ],
  // 选择器事件
  select: [
    { name: 'change', label: '选择变化', description: '选择项变化时触发', params: [{ name: 'value', type: 'any', description: '选中值' }] },
    { name: 'clear', label: '清空', description: '清空选择时触发' },
  ],
  // 表格事件
  table: [
    { name: 'rowClick', label: '行点击', description: '点击表格行时触发', params: [{ name: 'row', type: 'object', description: '行数据' }] },
    { name: 'rowDblclick', label: '行双击', description: '双击表格行时触发', params: [{ name: 'row', type: 'object', description: '行数据' }] },
    { name: 'selectionChange', label: '选择变化', description: '选择项变化时触发', params: [{ name: 'selection', type: 'array', description: '选中行' }] },
    { name: 'pageChange', label: '分页变化', description: '分页变化时触发', params: [{ name: 'page', type: 'number', description: '页码' }] },
  ],
  // 图表事件
  chart: [
    { name: 'dataClick', label: '数据点击', description: '点击图表数据时触发', params: [{ name: 'data', type: 'object', description: '数据项' }] },
    { name: 'legendClick', label: '图例点击', description: '点击图例时触发', params: [{ name: 'name', type: 'string', description: '图例名称' }] },
  ],
  // 表单事件
  form: [
    { name: 'submit', label: '提交', description: '表单提交时触发', params: [{ name: 'values', type: 'object', description: '表单数据' }] },
    { name: 'reset', label: '重置', description: '表单重置时触发' },
    { name: 'validate', label: '验证', description: '表单验证时触发', params: [{ name: 'valid', type: 'boolean', description: '是否通过' }] },
  ],
};

/** 动作类型配置 */
export const ACTION_TYPES: { type: ActionType; label: string; icon: string; description: string }[] = [
  { type: 'api', label: 'API 调用', icon: 'CloudOutlined', description: '调用后端接口' },
  { type: 'navigate', label: '页面跳转', icon: 'LinkOutlined', description: '跳转到其他页面' },
  { type: 'modal', label: '弹窗', icon: 'ExpandOutlined', description: '打开弹窗或抽屉' },
  { type: 'message', label: '消息提示', icon: 'NotificationOutlined', description: '显示消息提示' },
  { type: 'setVariable', label: '设置变量', icon: 'CodeOutlined', description: '设置页面或全局变量' },
  { type: 'logic', label: '逻辑流程', icon: 'ApartmentOutlined', description: '执行逻辑编排流程' },
  { type: 'code', label: '自定义代码', icon: 'CodeSandboxOutlined', description: '执行自定义 JavaScript 代码' },
  { type: 'refresh', label: '刷新数据', icon: 'ReloadOutlined', description: '刷新组件或数据' },
  { type: 'emit', label: '触发事件', icon: 'ThunderboltOutlined', description: '触发自定义事件' },
];
