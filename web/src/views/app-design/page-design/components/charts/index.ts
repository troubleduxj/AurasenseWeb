/**
 * 图表组件库
 * 提供各类数据可视化组件
 */

// 基础图表
export { default as LineChart } from './LineChart.vue';
export { default as BarChart } from './BarChart.vue';
export { default as PieChart } from './PieChart.vue';

// 仪表盘和进度
export { default as GaugeChart } from './GaugeChart.vue';
export { default as ProgressBar } from './ProgressBar.vue';

// 数字展示
export { default as NumberFlip } from './NumberFlip.vue';

// 图表组件注册信息
export const chartComponents = [
  {
    component_code: 'LineChart',
    component_name: '折线图 (Line Chart)',
    icon: 'ChartIcon',
    description: '趋势分析，支持多系列、面积图',
    category: 'chart',
    bindable_props: [
      { prop_name: 'data', prop_type: 'array', description: '图表数据' },
      { prop_name: 'dataSource', prop_type: 'string', description: 'DataView ID' },
      { prop_name: 'xField', prop_type: 'string', description: 'X轴字段' },
      { prop_name: 'yField', prop_type: 'string', description: 'Y轴字段' },
      { prop_name: 'title', prop_type: 'string', description: '图表标题' },
      { prop_name: 'smooth', prop_type: 'boolean', description: '平滑曲线' },
      { prop_name: 'areaStyle', prop_type: 'boolean', description: '面积图模式' }
    ]
  },
  {
    component_code: 'BarChart',
    component_name: '柱状图 (Bar Chart)',
    icon: 'ChartIcon',
    description: '数据对比，支持堆叠、分组',
    category: 'chart',
    bindable_props: [
      { prop_name: 'data', prop_type: 'array', description: '图表数据' },
      { prop_name: 'dataSource', prop_type: 'string', description: 'DataView ID' },
      { prop_name: 'xField', prop_type: 'string', description: 'X轴字段' },
      { prop_name: 'yField', prop_type: 'string', description: 'Y轴字段' },
      { prop_name: 'title', prop_type: 'string', description: '图表标题' },
      { prop_name: 'direction', prop_type: 'string', description: '方向 (vertical/horizontal)' },
      { prop_name: 'stacked', prop_type: 'boolean', description: '堆叠模式' }
    ]
  },
  {
    component_code: 'PieChart',
    component_name: '饼图 (Pie Chart)',
    icon: 'PieChartIcon',
    description: '占比分析，支持环形图、玫瑰图',
    category: 'chart',
    bindable_props: [
      { prop_name: 'data', prop_type: 'array', description: '图表数据' },
      { prop_name: 'dataSource', prop_type: 'string', description: 'DataView ID' },
      { prop_name: 'nameField', prop_type: 'string', description: '名称字段' },
      { prop_name: 'valueField', prop_type: 'string', description: '值字段' },
      { prop_name: 'title', prop_type: 'string', description: '图表标题' },
      { prop_name: 'chartType', prop_type: 'string', description: '类型 (pie/doughnut/rose)' },
      { prop_name: 'innerRadius', prop_type: 'string', description: '内半径' }
    ]
  },
  {
    component_code: 'GaugeChart',
    component_name: '仪表盘 (Gauge)',
    icon: 'SpeedometerIcon',
    description: '指标展示，支持刻度、颜色分段',
    category: 'chart',
    bindable_props: [
      { prop_name: 'value', prop_type: 'number', description: '当前值' },
      { prop_name: 'dataSource', prop_type: 'string', description: 'DataView ID' },
      { prop_name: 'min', prop_type: 'number', description: '最小值' },
      { prop_name: 'max', prop_type: 'number', description: '最大值' },
      { prop_name: 'title', prop_type: 'string', description: '标题' },
      { prop_name: 'unit', prop_type: 'string', description: '单位' }
    ]
  },
  {
    component_code: 'ProgressBar',
    component_name: '进度条 (Progress)',
    icon: 'StatsChartIcon',
    description: '进度展示，支持线性、环形',
    category: 'chart',
    bindable_props: [
      { prop_name: 'value', prop_type: 'number', description: '当前值' },
      { prop_name: 'max', prop_type: 'number', description: '最大值' },
      { prop_name: 'type', prop_type: 'string', description: '类型 (line/circle/dashboard)' },
      { prop_name: 'title', prop_type: 'string', description: '标题' },
      { prop_name: 'color', prop_type: 'string', description: '颜色' }
    ]
  },
  {
    component_code: 'NumberFlip',
    component_name: '数字翻牌器 (Number Flip)',
    icon: 'StatsChartIcon',
    description: '数字动画展示，支持千分位',
    category: 'chart',
    bindable_props: [
      { prop_name: 'value', prop_type: 'number', description: '数值' },
      { prop_name: 'decimals', prop_type: 'number', description: '小数位数' },
      { prop_name: 'prefix', prop_type: 'string', description: '前缀' },
      { prop_name: 'suffix', prop_type: 'string', description: '后缀' },
      { prop_name: 'thousandsSeparator', prop_type: 'boolean', description: '千分位分隔' }
    ]
  }
];

export default {
  LineChart: () => import('./LineChart.vue'),
  BarChart: () => import('./BarChart.vue'),
  PieChart: () => import('./PieChart.vue'),
  GaugeChart: () => import('./GaugeChart.vue'),
  ProgressBar: () => import('./ProgressBar.vue'),
  NumberFlip: () => import('./NumberFlip.vue')
};
