/**
 * 业务组件导出
 * 用于页面设计器的业务组件集合
 */

export { default as StatCard } from './StatCard.vue';
export { default as WelcomeCard } from './WelcomeCard.vue';
export { default as ModuleCard } from './ModuleCard.vue';
export { default as FilterForm } from './FilterForm.vue';

// 组件注册信息（用于UI组件表）
export const businessComponents = [
  {
    component_code: 'stat-card',
    component_name: '统计卡片',
    component_type: 'business',
    description: '用于展示统计数据的卡片组件，支持数值格式化、趋势显示和图标配置',
    vue_component: 'views/app-design/page-design/components/business/StatCard.vue',
    icon: 'StatsChartIcon',
    bindable_props: [
      { prop_name: 'value', description: '数值', prop_type: 'number', default_value: 0 },
      { prop_name: 'label', description: '标签', prop_type: 'string', default_value: '统计项' },
      { prop_name: 'icon', description: '图标', prop_type: 'string', default_value: 'ant-design:check-circle-outlined' },
      { prop_name: 'iconType', description: '图标类型', prop_type: 'select', options: ['success', 'warning', 'error', 'info'], default_value: 'success' },
      { prop_name: 'trend', description: '趋势值', prop_type: 'number', default_value: null },
      { prop_name: 'trendLabel', description: '趋势说明', prop_type: 'string', default_value: '较昨日' },
      { prop_name: 'format', description: '格式化', prop_type: 'select', options: ['number', 'percent', 'currency'], default_value: 'number' },
      { prop_name: 'bordered', description: '显示边框', prop_type: 'boolean', default_value: false },
      { prop_name: 'currencySymbol', description: '货币符号', prop_type: 'string', default_value: '¥' },
      { prop_name: 'decimals', description: '小数位数', prop_type: 'number', default_value: 0 }
    ],
    default_config: {
      value: 0,
      label: '统计项',
      icon: 'ant-design:check-circle-outlined',
      iconType: 'success',
      format: 'number'
    },
    is_system: true,
    is_active: true
  },
  {
    component_code: 'welcome-card',
    component_name: '欢迎卡片',
    component_type: 'business',
    description: '用于展示用户欢迎信息的卡片组件，支持渐变背景、用户信息绑定和快捷操作按钮',
    vue_component: 'views/app-design/page-design/components/business/WelcomeCard.vue',
    icon: 'PersonIcon',
    bindable_props: [
      { prop_name: 'userName', description: '用户名', prop_type: 'string', default_value: '用户' },
      { prop_name: 'avatar', description: '头像URL', prop_type: 'string', default_value: '' },
      { prop_name: 'greeting', description: '问候语（支持{name}占位符）', prop_type: 'string', default_value: '' },
      { prop_name: 'subtitle', description: '副标题', prop_type: 'string', default_value: '欢迎回来，祝您工作愉快！' },
      { prop_name: 'showStatus', description: '显示状态指示器', prop_type: 'boolean', default_value: true },
      { prop_name: 'status', description: '状态', prop_type: 'select', options: ['online', 'offline', 'busy', 'away'], default_value: 'online' },
      { prop_name: 'gradientStart', description: '渐变起始色', prop_type: 'color', default_value: '#667eea' },
      { prop_name: 'gradientEnd', description: '渐变结束色', prop_type: 'color', default_value: '#764ba2' },
      { prop_name: 'gradientAngle', description: '渐变角度', prop_type: 'number', default_value: 135 },
      { prop_name: 'showActions', description: '显示快捷操作', prop_type: 'boolean', default_value: true },
      { prop_name: 'actions', description: '快捷操作按钮', prop_type: 'array', default_value: [] }
    ],
    default_config: {
      userName: '用户',
      subtitle: '欢迎回来，祝您工作愉快！',
      showStatus: true,
      status: 'online',
      gradientStart: '#667eea',
      gradientEnd: '#764ba2',
      gradientAngle: 135,
      showActions: false,
      actions: []
    },
    is_system: true,
    is_active: true
  },
  {
    component_code: 'module-card',
    component_name: '功能模块卡片',
    component_type: 'business',
    description: '用于展示功能模块入口的卡片组件，支持图标、徽章、悬浮效果和点击跳转',
    vue_component: 'views/app-design/page-design/components/business/ModuleCard.vue',
    icon: 'AppsIcon',
    bindable_props: [
      { prop_name: 'title', description: '标题', prop_type: 'string', default_value: '功能模块' },
      { prop_name: 'description', description: '描述', prop_type: 'string', default_value: '模块描述信息' },
      { prop_name: 'icon', description: '图标', prop_type: 'string', default_value: 'ant-design:appstore-outlined' },
      { prop_name: 'badge', description: '徽章文本', prop_type: 'string', default_value: '' },
      { prop_name: 'actionText', description: '操作按钮文本', prop_type: 'string', default_value: '进入' },
      { prop_name: 'link', description: '跳转链接', prop_type: 'string', default_value: '' },
      { prop_name: 'themeColor', description: '主题色', prop_type: 'color', default_value: '#667eea' },
      { prop_name: 'themeColorEnd', description: '主题色结束色', prop_type: 'color', default_value: '#764ba2' }
    ],
    default_config: {
      title: '功能模块',
      description: '模块描述信息',
      icon: 'ant-design:appstore-outlined',
      badge: '',
      actionText: '进入',
      link: '',
      themeColor: '#667eea',
      themeColorEnd: '#764ba2'
    },
    is_system: true,
    is_active: true
  },
  {
    component_code: 'filter-form',
    component_name: '筛选表单',
    component_type: 'business',
    description: '用于数据筛选的表单组件，支持多种字段类型（输入框、选择器、日期等）和查询/重置按钮',
    vue_component: 'views/app-design/page-design/components/business/FilterForm.vue',
    icon: 'FilterIcon',
    bindable_props: [
      { prop_name: 'fields', description: '字段配置数组', prop_type: 'array', default_value: [] },
      { prop_name: 'modelValue', description: '表单数据', prop_type: 'object', default_value: {} },
      { prop_name: 'layout', description: '布局方式', prop_type: 'select', options: ['inline', 'vertical'], default_value: 'inline' },
      { prop_name: 'showLabels', description: '显示标签', prop_type: 'boolean', default_value: true },
      { prop_name: 'labelWidth', description: '标签宽度', prop_type: 'number', default_value: 70 },
      { prop_name: 'controlWidth', description: '控件宽度', prop_type: 'string', default_value: '180px' },
      { prop_name: 'fieldGap', description: '字段间距', prop_type: 'number', default_value: 16 },
      { prop_name: 'bordered', description: '显示边框', prop_type: 'boolean', default_value: false },
      { prop_name: 'showButtons', description: '显示按钮', prop_type: 'boolean', default_value: true },
      { prop_name: 'showReset', description: '显示重置按钮', prop_type: 'boolean', default_value: true },
      { prop_name: 'queryText', description: '查询按钮文本', prop_type: 'string', default_value: '查询' },
      { prop_name: 'resetText', description: '重置按钮文本', prop_type: 'string', default_value: '重置' },
      { prop_name: 'queryButtonType', description: '查询按钮类型', prop_type: 'select', options: ['default', 'primary', 'info', 'success', 'warning', 'error'], default_value: 'primary' },
      { prop_name: 'buttonSize', description: '按钮大小', prop_type: 'select', options: ['tiny', 'small', 'medium', 'large'], default_value: 'medium' },
      { prop_name: 'queryIcon', description: '查询图标', prop_type: 'string', default_value: 'material-symbols:search' },
      { prop_name: 'resetIcon', description: '重置图标', prop_type: 'string', default_value: 'material-symbols:refresh' },
      { prop_name: 'buttonPosition', description: '按钮位置', prop_type: 'select', options: ['right', 'bottom'], default_value: 'right' }
    ],
    default_config: {
      fields: [
        { key: 'keyword', label: '关键词', type: 'input', placeholder: '请输入关键词' },
        { key: 'status', label: '状态', type: 'select', options: [{ label: '全部', value: '' }, { label: '启用', value: 'active' }, { label: '禁用', value: 'inactive' }] },
        { key: 'date', label: '日期', type: 'date' }
      ],
      layout: 'inline',
      showLabels: true,
      labelWidth: 70,
      controlWidth: '180px',
      bordered: false,
      showButtons: true,
      showReset: true,
      queryText: '查询',
      resetText: '重置',
      queryButtonType: 'primary',
      buttonSize: 'medium',
      buttonPosition: 'right'
    },
    is_system: true,
    is_active: true
  }
];
