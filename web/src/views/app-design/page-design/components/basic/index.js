/**
 * 基础组件导出
 * 用于页面设计器的基础组件集合
 */

export { default as ViewToggle } from './ViewToggle.vue';
export { default as StatusIndicator } from './StatusIndicator.vue';

// 组件注册信息（用于UI组件表）
export const basicComponents = [
  {
    component_code: 'view-toggle',
    component_name: '视图切换器',
    component_type: 'basic',
    description: '用于切换不同视图模式的组件，支持卡片/表格/列表视图切换，可配置图标和标签',
    vue_component: 'views/app-design/page-design/components/basic/ViewToggle.vue',
    icon: 'ViewListIcon',
    bindable_props: [
      { prop_name: 'modelValue', description: '当前视图模式', prop_type: 'string', default_value: 'card' },
      { prop_name: 'options', description: '视图选项配置', prop_type: 'array', default_value: [] },
      { prop_name: 'preset', description: '预设视图类型', prop_type: 'select', options: ['', 'card-table', 'card-list', 'card-table-list'], default_value: 'card-table' },
      { prop_name: 'size', description: '组件尺寸', prop_type: 'select', options: ['tiny', 'small', 'medium', 'large'], default_value: 'small' },
      { prop_name: 'showLabel', description: '显示标签文字', prop_type: 'boolean', default_value: true },
      { prop_name: 'iconSize', description: '图标尺寸', prop_type: 'number', default_value: 16 },
      { prop_name: 'disabled', description: '是否禁用', prop_type: 'boolean', default_value: false },
      { prop_name: 'align', description: '对齐方式', prop_type: 'select', options: ['left', 'center', 'right'], default_value: 'left' },
      { prop_name: 'compact', description: '紧凑模式', prop_type: 'boolean', default_value: false },
      { prop_name: 'activeType', description: '激活按钮类型', prop_type: 'select', options: ['default', 'primary', 'info', 'success', 'warning', 'error'], default_value: 'primary' },
      { prop_name: 'title', description: '标题', prop_type: 'string', default_value: '' },
      { prop_name: 'showTitle', description: '显示标题', prop_type: 'boolean', default_value: false },
      { prop_name: 'bordered', description: '显示边框', prop_type: 'boolean', default_value: true },
      { prop_name: 'borderRadius', description: '圆角大小', prop_type: 'number', default_value: 6 }
    ],
    default_config: {
      modelValue: 'card',
      preset: 'card-table',
      size: 'small',
      showLabel: true,
      iconSize: 16,
      disabled: false,
      align: 'left',
      compact: false,
      activeType: 'primary',
      bordered: true,
      borderRadius: 6
    },
    is_system: true,
    is_active: true
  },
  {
    component_code: 'status-indicator',
    component_name: '状态指示器',
    component_type: 'basic',
    description: '用于显示连接状态、在线状态等各种状态信息的组件，支持动画效果和多种状态类型',
    vue_component: 'views/app-design/page-design/components/basic/StatusIndicator.vue',
    icon: 'StatusIcon',
    bindable_props: [
      { prop_name: 'status', description: '状态值', prop_type: 'select', options: ['online', 'offline', 'connecting', 'warning', 'error', 'idle', 'busy'], default_value: 'offline' },
      { prop_name: 'label', description: '自定义标签', prop_type: 'string', default_value: '' },
      { prop_name: 'showLabel', description: '显示标签', prop_type: 'boolean', default_value: true },
      { prop_name: 'showInfo', description: '显示附加信息', prop_type: 'boolean', default_value: false },
      { prop_name: 'info', description: '附加信息文本', prop_type: 'string', default_value: '' },
      { prop_name: 'animated', description: '启用动画效果', prop_type: 'boolean', default_value: true },
      { prop_name: 'size', description: '组件尺寸', prop_type: 'select', options: ['small', 'medium', 'large'], default_value: 'medium' },
      { prop_name: 'direction', description: '布局方向', prop_type: 'select', options: ['horizontal', 'vertical'], default_value: 'horizontal' },
      { prop_name: 'align', description: '对齐方式', prop_type: 'select', options: ['left', 'center', 'right'], default_value: 'left' },
      { prop_name: 'compact', description: '紧凑模式', prop_type: 'boolean', default_value: false }
    ],
    default_config: {
      status: 'offline',
      label: '',
      showLabel: true,
      showInfo: false,
      info: '',
      animated: true,
      size: 'medium',
      direction: 'horizontal',
      align: 'left',
      compact: false
    },
    is_system: true,
    is_active: true
  }
];
