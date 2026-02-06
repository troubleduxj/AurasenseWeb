/**
 * 页面设计器 - 布局容器组件导出
 * 
 * @module page-design/components/layout
 */

export { default as ResponsiveGrid } from './ResponsiveGrid.vue';
export { default as FlexContainer } from './FlexContainer.vue';
export { default as CardContainer } from './CardContainer.vue';
export { default as FreeCanvas } from './FreeCanvas.vue';
export { default as FreeLayoutItem } from './FreeLayoutItem.vue';

// 布局组件配置（用于组件库注册）
export const layoutComponents = [
  {
    component_code: 'responsive-grid',
    component_name: '响应式栅格',
    category: 'layout',
    icon: 'GridOutline',
    description: '响应式栅格布局容器，支持断点配置',
    props_schema: {
      basic: [
        { key: 'cols', label: '默认列数', type: 'number', default: 4, min: 1, max: 12 },
        { key: 'xGap', label: '列间距', type: 'number', default: 16, min: 0, max: 48 },
        { key: 'yGap', label: '行间距', type: 'number', default: 16, min: 0, max: 48 },
      ],
      responsive: [
        { key: 'responsive.xs', label: 'XS列数(<576px)', type: 'number', default: 1, min: 1, max: 12 },
        { key: 'responsive.sm', label: 'SM列数(≥576px)', type: 'number', default: 2, min: 1, max: 12 },
        { key: 'responsive.md', label: 'MD列数(≥768px)', type: 'number', default: 3, min: 1, max: 12 },
        { key: 'responsive.lg', label: 'LG列数(≥992px)', type: 'number', default: 4, min: 1, max: 12 },
        { key: 'responsive.xl', label: 'XL列数(≥1200px)', type: 'number', default: 4, min: 1, max: 12 },
      ],
      layout: [
        { 
          key: 'align', 
          label: '垂直对齐', 
          type: 'select', 
          default: 'stretch',
          options: [
            { label: '顶部', value: 'start' },
            { label: '居中', value: 'center' },
            { label: '底部', value: 'end' },
            { label: '拉伸', value: 'stretch' },
          ]
        },
        { 
          key: 'justify', 
          label: '水平对齐', 
          type: 'select', 
          default: 'start',
          options: [
            { label: '左对齐', value: 'start' },
            { label: '居中', value: 'center' },
            { label: '右对齐', value: 'end' },
            { label: '两端对齐', value: 'space-between' },
            { label: '均匀分布', value: 'space-around' },
            { label: '等间距', value: 'space-evenly' },
          ]
        },
      ],
    },
    default_props: {
      cols: 4,
      xGap: 16,
      yGap: 16,
      responsive: {
        xs: 1,
        sm: 2,
        md: 3,
        lg: 4,
        xl: 4,
      },
      align: 'stretch',
      justify: 'start',
    },
  },
  {
    component_code: 'flex-container',
    component_name: 'Flex容器',
    category: 'layout',
    icon: 'LayersOutline',
    description: '弹性布局容器，支持方向、对齐、换行配置',
    props_schema: {
      direction: [
        { 
          key: 'direction', 
          label: '排列方向', 
          type: 'select', 
          default: 'row',
          options: [
            { label: '水平', value: 'row' },
            { label: '水平反向', value: 'row-reverse' },
            { label: '垂直', value: 'column' },
            { label: '垂直反向', value: 'column-reverse' },
          ]
        },
        { 
          key: 'wrap', 
          label: '换行方式', 
          type: 'select', 
          default: 'nowrap',
          options: [
            { label: '不换行', value: 'nowrap' },
            { label: '换行', value: 'wrap' },
            { label: '反向换行', value: 'wrap-reverse' },
          ]
        },
      ],
      alignment: [
        { 
          key: 'justify', 
          label: '主轴对齐', 
          type: 'select', 
          default: 'flex-start',
          options: [
            { label: '起点', value: 'flex-start' },
            { label: '终点', value: 'flex-end' },
            { label: '居中', value: 'center' },
            { label: '两端对齐', value: 'space-between' },
            { label: '均匀分布', value: 'space-around' },
            { label: '等间距', value: 'space-evenly' },
          ]
        },
        { 
          key: 'align', 
          label: '交叉轴对齐', 
          type: 'select', 
          default: 'stretch',
          options: [
            { label: '起点', value: 'flex-start' },
            { label: '终点', value: 'flex-end' },
            { label: '居中', value: 'center' },
            { label: '拉伸', value: 'stretch' },
            { label: '基线', value: 'baseline' },
          ]
        },
        { 
          key: 'alignContent', 
          label: '多行对齐', 
          type: 'select', 
          default: 'stretch',
          options: [
            { label: '起点', value: 'flex-start' },
            { label: '终点', value: 'flex-end' },
            { label: '居中', value: 'center' },
            { label: '拉伸', value: 'stretch' },
            { label: '两端对齐', value: 'space-between' },
            { label: '均匀分布', value: 'space-around' },
          ]
        },
      ],
      spacing: [
        { key: 'gap', label: '间距', type: 'number', default: 0, min: 0, max: 48 },
        { key: 'rowGap', label: '行间距', type: 'number', default: null, min: 0, max: 48 },
        { key: 'columnGap', label: '列间距', type: 'number', default: null, min: 0, max: 48 },
        { key: 'padding', label: '内边距', type: 'number', default: 0, min: 0, max: 48 },
      ],
      options: [
        { key: 'inline', label: '内联显示', type: 'switch', default: false },
        { key: 'fillHeight', label: '填充高度', type: 'switch', default: false },
      ],
    },
    default_props: {
      direction: 'row',
      justify: 'flex-start',
      align: 'stretch',
      alignContent: 'stretch',
      wrap: 'nowrap',
      gap: 16,
      rowGap: null,
      columnGap: null,
      padding: 0,
      inline: false,
      fillHeight: false,
    },
  },
  {
    component_code: 'card-container',
    component_name: '卡片容器',
    category: 'layout',
    icon: 'CardOutline',
    description: '卡片布局容器，支持标题、边框、阴影和头部操作区配置',
    props_schema: {
      header: [
        { key: 'title', label: '标题', type: 'string', default: '卡片标题' },
        { key: 'subtitle', label: '副标题', type: 'string', default: '' },
        { key: 'showHeader', label: '显示头部', type: 'switch', default: true },
        { key: 'headerIcon', label: '头部图标', type: 'icon', default: '' },
      ],
      appearance: [
        { key: 'bordered', label: '显示边框', type: 'switch', default: true },
        { key: 'hoverable', label: '悬浮效果', type: 'switch', default: false },
        { 
          key: 'size', 
          label: '尺寸', 
          type: 'select', 
          default: 'medium',
          options: [
            { label: '小', value: 'small' },
            { label: '中', value: 'medium' },
            { label: '大', value: 'large' },
          ]
        },
        { 
          key: 'shadow', 
          label: '阴影', 
          type: 'select', 
          default: 'none',
          options: [
            { label: '无', value: 'none' },
            { label: '小', value: 'small' },
            { label: '中', value: 'medium' },
            { label: '大', value: 'large' },
            { label: '悬浮显示', value: 'hover' },
          ]
        },
        { key: 'borderRadius', label: '圆角', type: 'number', default: 8, min: 0, max: 24 },
        { key: 'backgroundColor', label: '背景色', type: 'color', default: '' },
      ],
      layout: [
        { key: 'contentPadding', label: '内容内边距', type: 'number', default: null, min: 0, max: 48 },
        { key: 'fillHeight', label: '填充高度', type: 'switch', default: false },
        { key: 'segmented', label: '分割区域', type: 'switch', default: false },
      ],
      actions: [
        { 
          key: 'headerActions', 
          label: '头部操作', 
          type: 'array',
          itemSchema: {
            key: { label: '标识', type: 'string' },
            label: { label: '文本', type: 'string' },
            icon: { label: '图标', type: 'icon' },
            type: { 
              label: '类型', 
              type: 'select',
              options: [
                { label: '默认', value: 'default' },
                { label: '主要', value: 'primary' },
                { label: '信息', value: 'info' },
                { label: '成功', value: 'success' },
                { label: '警告', value: 'warning' },
                { label: '错误', value: 'error' },
              ]
            },
            quaternary: { label: '四级按钮', type: 'switch' },
            text: { label: '文字按钮', type: 'switch' },
          },
          default: []
        },
      ],
    },
    default_props: {
      title: '卡片标题',
      subtitle: '',
      showHeader: true,
      headerIcon: '',
      headerActions: [],
      bordered: true,
      hoverable: false,
      size: 'medium',
      shadow: 'none',
      borderRadius: 8,
      contentPadding: null,
      backgroundColor: '',
      segmented: false,
      fillHeight: false,
    },
  },
];

export default {
  ResponsiveGrid,
  FlexContainer,
  CardContainer,
};
