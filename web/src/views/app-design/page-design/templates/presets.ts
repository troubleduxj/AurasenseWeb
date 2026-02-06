/**
 * 页面设计器 - 预设模板库
 * 
 * 提供常用的页面布局模板，用于快速搭建页面
 * 
 * @module page-design/templates/presets
 */

import type { ComponentTemplate } from '../types/template';

/**
 * 统计卡片行模板
 * 4列统计卡片，适用于数据概览场景
 */
export const statsRowTemplate: ComponentTemplate = {
  id: 'stats-row',
  name: '统计卡片行',
  category: 'data',
  description: '4列统计卡片，适用于数据概览',
  thumbnail: '/templates/stats-row.png',
  tags: ['统计', '卡片', '数据', '概览'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [
        {
          span: 6,
          component: 'stat-card',
          props: {
            title: '总设备数',
            value: 128,
            label: '总设备数',
            icon: 'ant-design:desktop-outlined',
            iconType: 'success',
            trend: 12,
            trendLabel: '较昨日',
            format: 'number'
          }
        },
        {
          span: 6,
          component: 'stat-card',
          props: {
            title: '在线设备',
            value: 96,
            label: '在线设备',
            icon: 'ant-design:check-circle-outlined',
            iconType: 'info',
            trend: 5,
            trendLabel: '较昨日',
            format: 'number'
          }
        },
        {
          span: 6,
          component: 'stat-card',
          props: {
            title: '告警数量',
            value: 8,
            label: '告警数量',
            icon: 'ant-design:warning-outlined',
            iconType: 'warning',
            trend: -3,
            trendLabel: '较昨日',
            format: 'number'
          }
        },
        {
          span: 6,
          component: 'stat-card',
          props: {
            title: '故障设备',
            value: 2,
            label: '故障设备',
            icon: 'ant-design:close-circle-outlined',
            iconType: 'error',
            trend: 1,
            trendLabel: '较昨日',
            format: 'number'
          }
        }
      ]
    }]
  }
};

/**
 * 筛选区域模板
 * 带查询重置按钮的筛选表单
 */
export const filterSectionTemplate: ComponentTemplate = {
  id: 'filter-section',
  name: '筛选区域',
  category: 'form',
  description: '带查询重置按钮的筛选表单',
  thumbnail: '/templates/filter-section.png',
  tags: ['筛选', '表单', '查询', '搜索'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [{
        span: 24,
        component: 'filter-form',
        props: {
          title: '筛选条件',
          layout: 'inline',
          showLabels: true,
          labelWidth: 80,
          showButtons: true,
          showReset: true,
          queryText: '查询',
          resetText: '重置',
          fields: [
            {
              key: 'keyword',
              label: '关键词',
              type: 'input',
              placeholder: '请输入关键词',
              span: 6
            },
            {
              key: 'status',
              label: '状态',
              type: 'select',
              placeholder: '请选择状态',
              options: [
                { label: '全部', value: '' },
                { label: '启用', value: 'active' },
                { label: '禁用', value: 'inactive' }
              ],
              span: 4
            },
            {
              key: 'type',
              label: '类型',
              type: 'select',
              placeholder: '请选择类型',
              options: [
                { label: '全部', value: '' },
                { label: '类型A', value: 'typeA' },
                { label: '类型B', value: 'typeB' }
              ],
              span: 4
            },
            {
              key: 'dateRange',
              label: '日期范围',
              type: 'daterange',
              placeholder: ['开始日期', '结束日期'],
              span: 6
            }
          ]
        }
      }]
    }]
  }
};

/**
 * 卡片网格模板
 * 响应式卡片网格布局，适用于功能模块入口
 */
export const cardGridTemplate: ComponentTemplate = {
  id: 'card-grid',
  name: '卡片网格',
  category: 'layout',
  description: '响应式卡片网格布局',
  thumbnail: '/templates/card-grid.png',
  tags: ['卡片', '网格', '布局', '模块'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [
        {
          span: 6,
          component: 'module-card',
          props: {
            title: '设备管理',
            description: '管理所有设备信息，包括添加、编辑、删除等操作',
            icon: 'ant-design:desktop-outlined',
            badge: '热门',
            actionText: '进入',
            themeColor: '#667eea',
            themeColorEnd: '#764ba2'
          }
        },
        {
          span: 6,
          component: 'module-card',
          props: {
            title: '数据统计',
            description: '查看设备运行数据统计和分析报表',
            icon: 'ant-design:bar-chart-outlined',
            badge: '',
            actionText: '查看',
            themeColor: '#f093fb',
            themeColorEnd: '#f5576c'
          }
        },
        {
          span: 6,
          component: 'module-card',
          props: {
            title: '告警中心',
            description: '实时监控设备告警信息，及时处理异常',
            icon: 'ant-design:alert-outlined',
            badge: '8',
            actionText: '处理',
            themeColor: '#4facfe',
            themeColorEnd: '#00f2fe'
          }
        },
        {
          span: 6,
          component: 'module-card',
          props: {
            title: '系统设置',
            description: '配置系统参数和用户权限管理',
            icon: 'ant-design:setting-outlined',
            badge: '',
            actionText: '设置',
            themeColor: '#43e97b',
            themeColorEnd: '#38f9d7'
          }
        }
      ]
    }]
  }
};


/**
 * 表格+分页模板
 * 数据表格布局，带筛选和分页功能
 */
export const tableWithPaginationTemplate: ComponentTemplate = {
  id: 'table-pagination',
  name: '表格+分页',
  category: 'data',
  description: '数据表格布局，带筛选和分页功能',
  thumbnail: '/templates/table-pagination.png',
  tags: ['表格', '分页', '数据', '列表'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [
      // 筛选区域
      {
        cols: [{
          span: 24,
          component: 'filter-form',
          props: {
            title: '数据筛选',
            layout: 'inline',
            showLabels: true,
            labelWidth: 70,
            showButtons: true,
            showReset: true,
            fields: [
              {
                key: 'name',
                label: '名称',
                type: 'input',
                placeholder: '请输入名称'
              },
              {
                key: 'status',
                label: '状态',
                type: 'select',
                placeholder: '请选择',
                options: [
                  { label: '全部', value: '' },
                  { label: '正常', value: 'normal' },
                  { label: '异常', value: 'abnormal' }
                ]
              }
            ]
          }
        }]
      },
      // 数据表格区域
      {
        cols: [{
          span: 24,
          component: 'data-table',
          props: {
            title: '数据列表',
            bordered: true,
            striped: true,
            pagination: true,
            pageSize: 10,
            columns: [
              { title: '序号', key: 'index', width: 60 },
              { title: '名称', key: 'name' },
              { title: '状态', key: 'status' },
              { title: '创建时间', key: 'createdAt' },
              { title: '操作', key: 'actions', width: 150 }
            ]
          }
        }]
      }
    ]
  }
};

/**
 * 欢迎区域模板
 * 工作台欢迎卡片，带用户信息和快捷操作
 */
export const welcomeSectionTemplate: ComponentTemplate = {
  id: 'welcome-section',
  name: '欢迎区域',
  category: 'layout',
  description: '工作台欢迎卡片，带用户信息和快捷操作',
  thumbnail: '/templates/welcome-section.png',
  tags: ['欢迎', '工作台', '用户', '快捷操作'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [{
        span: 24,
        component: 'welcome-card',
        props: {
          title: '欢迎回来',
          subtitle: '今天是个好日子，祝您工作顺利！',
          showUserInfo: true,
          showDateTime: true,
          gradientStart: '#667eea',
          gradientEnd: '#764ba2',
          quickActions: [
            { label: '新建任务', icon: 'ant-design:plus-outlined', action: 'create' },
            { label: '查看报表', icon: 'ant-design:file-text-outlined', action: 'report' },
            { label: '系统设置', icon: 'ant-design:setting-outlined', action: 'settings' }
          ]
        }
      }]
    }]
  }
};

/**
 * 双列统计模板
 * 2列统计卡片，适用于简洁的数据展示
 */
export const twoColumnStatsTemplate: ComponentTemplate = {
  id: 'two-column-stats',
  name: '双列统计',
  category: 'data',
  description: '2列统计卡片，适用于简洁的数据展示',
  thumbnail: '/templates/two-column-stats.png',
  tags: ['统计', '卡片', '双列'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [
        {
          span: 12,
          component: 'stat-card',
          props: {
            title: '今日访问',
            value: 1234,
            label: '今日访问量',
            icon: 'ant-design:eye-outlined',
            iconType: 'info',
            trend: 15,
            trendLabel: '较昨日',
            format: 'number'
          }
        },
        {
          span: 12,
          component: 'stat-card',
          props: {
            title: '活跃用户',
            value: 89,
            label: '活跃用户数',
            icon: 'ant-design:user-outlined',
            iconType: 'success',
            trend: 8,
            trendLabel: '较昨日',
            format: 'number'
          }
        }
      ]
    }]
  }
};

/**
 * 三列统计模板
 * 3列统计卡片，适用于中等数据展示
 */
export const threeColumnStatsTemplate: ComponentTemplate = {
  id: 'three-column-stats',
  name: '三列统计',
  category: 'data',
  description: '3列统计卡片，适用于中等数据展示',
  thumbnail: '/templates/three-column-stats.png',
  tags: ['统计', '卡片', '三列'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [
        {
          span: 8,
          component: 'stat-card',
          props: {
            title: '总收入',
            value: 52680,
            label: '本月总收入',
            icon: 'ant-design:dollar-outlined',
            iconType: 'success',
            trend: 23,
            trendLabel: '较上月',
            format: 'currency'
          }
        },
        {
          span: 8,
          component: 'stat-card',
          props: {
            title: '订单数',
            value: 386,
            label: '本月订单数',
            icon: 'ant-design:shopping-cart-outlined',
            iconType: 'info',
            trend: 12,
            trendLabel: '较上月',
            format: 'number'
          }
        },
        {
          span: 8,
          component: 'stat-card',
          props: {
            title: '转化率',
            value: 68.5,
            label: '订单转化率',
            icon: 'ant-design:rise-outlined',
            iconType: 'warning',
            trend: -2.3,
            trendLabel: '较上月',
            format: 'percent'
          }
        }
      ]
    }]
  }
};

/**
 * 简单筛选模板
 * 简单的搜索筛选，只有关键词和状态
 */
export const simpleFilterTemplate: ComponentTemplate = {
  id: 'simple-filter',
  name: '简单筛选',
  category: 'form',
  description: '简单的搜索筛选，只有关键词和状态',
  thumbnail: '/templates/simple-filter.png',
  tags: ['筛选', '搜索', '简单'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [{
      cols: [{
        span: 24,
        component: 'filter-form',
        props: {
          layout: 'inline',
          showLabels: false,
          showButtons: true,
          showReset: true,
          fields: [
            {
              key: 'keyword',
              label: '',
              type: 'input',
              placeholder: '请输入搜索关键词...',
              width: '300px'
            },
            {
              key: 'status',
              label: '',
              type: 'select',
              placeholder: '状态筛选',
              width: '150px',
              options: [
                { label: '全部状态', value: '' },
                { label: '启用', value: 'enabled' },
                { label: '禁用', value: 'disabled' }
              ]
            }
          ]
        }
      }]
    }]
  }
};

/**
 * 六宫格模块模板
 * 6个功能模块卡片，适用于功能导航
 */
export const sixGridModuleTemplate: ComponentTemplate = {
  id: 'six-grid-module',
  name: '六宫格模块',
  category: 'layout',
  description: '6个功能模块卡片，适用于功能导航',
  thumbnail: '/templates/six-grid-module.png',
  tags: ['模块', '导航', '六宫格'],
  isPreset: true,
  version: '1.0.0',
  config: {
    rows: [
      {
        cols: [
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '用户管理',
              description: '管理系统用户账号和权限',
              icon: 'ant-design:user-outlined',
              actionText: '进入',
              themeColor: '#667eea',
              themeColorEnd: '#764ba2'
            }
          },
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '角色管理',
              description: '配置角色和权限分配',
              icon: 'ant-design:team-outlined',
              actionText: '进入',
              themeColor: '#f093fb',
              themeColorEnd: '#f5576c'
            }
          },
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '菜单管理',
              description: '配置系统菜单和导航',
              icon: 'ant-design:menu-outlined',
              actionText: '进入',
              themeColor: '#4facfe',
              themeColorEnd: '#00f2fe'
            }
          }
        ]
      },
      {
        cols: [
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '日志管理',
              description: '查看系统操作日志',
              icon: 'ant-design:file-text-outlined',
              actionText: '查看',
              themeColor: '#43e97b',
              themeColorEnd: '#38f9d7'
            }
          },
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '系统配置',
              description: '配置系统参数设置',
              icon: 'ant-design:setting-outlined',
              actionText: '设置',
              themeColor: '#fa709a',
              themeColorEnd: '#fee140'
            }
          },
          {
            span: 8,
            component: 'module-card',
            props: {
              title: '数据备份',
              description: '管理数据备份和恢复',
              icon: 'ant-design:cloud-upload-outlined',
              actionText: '管理',
              themeColor: '#a8edea',
              themeColorEnd: '#fed6e3'
            }
          }
        ]
      }
    ]
  }
};

/**
 * 所有预设模板列表
 */
export const presetTemplates: ComponentTemplate[] = [
  // 数据展示类
  statsRowTemplate,
  twoColumnStatsTemplate,
  threeColumnStatsTemplate,
  tableWithPaginationTemplate,
  
  // 表单类
  filterSectionTemplate,
  simpleFilterTemplate,
  
  // 布局类
  cardGridTemplate,
  welcomeSectionTemplate,
  sixGridModuleTemplate,
];

/**
 * 按分类获取模板
 */
export const getTemplatesByCategory = (category: string): ComponentTemplate[] => {
  if (category === 'all') {
    return presetTemplates;
  }
  return presetTemplates.filter(t => t.category === category);
};

/**
 * 根据ID获取模板
 */
export const getTemplateById = (id: string): ComponentTemplate | undefined => {
  return presetTemplates.find(t => t.id === id);
};

/**
 * 搜索模板
 */
export const searchTemplates = (keyword: string): ComponentTemplate[] => {
  if (!keyword) {
    return presetTemplates;
  }
  const lowerKeyword = keyword.toLowerCase();
  return presetTemplates.filter(t => 
    t.name.toLowerCase().includes(lowerKeyword) ||
    t.description.toLowerCase().includes(lowerKeyword) ||
    t.tags.some(tag => tag.toLowerCase().includes(lowerKeyword))
  );
};

/**
 * 获取模板分类列表
 */
export const templateCategories = [
  { label: '全部', value: 'all' },
  { label: '布局', value: 'layout' },
  { label: '表单', value: 'form' },
  { label: '数据', value: 'data' },
  { label: '自定义', value: 'custom' },
];

export default presetTemplates;
