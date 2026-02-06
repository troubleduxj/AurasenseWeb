/**
 * 移动端专属组件
 * 用于页面设计器的移动端适配增强
 */

import BottomNav from './BottomNav.vue'
import PullRefresh from './PullRefresh.vue'
import InfiniteScroll from './InfiniteScroll.vue'
import SwipeCell from './SwipeCell.vue'

// 组件导出
export {
  BottomNav,
  PullRefresh,
  InfiniteScroll,
  SwipeCell
}

// 组件注册信息
export const mobileComponents = [
  {
    type: 'bottom-nav',
    name: '底部导航',
    icon: 'menu',
    category: 'mobile',
    component: BottomNav,
    defaultProps: {
      items: [
        { label: '首页', icon: 'home' },
        { label: '分类', icon: 'grid' },
        { label: '发布', icon: 'add' },
        { label: '消息', icon: 'chat' },
        { label: '我的', icon: 'person' }
      ],
      defaultActive: 0,
      activeColor: '#18a058',
      inactiveColor: '#999',
      backgroundColor: '#fff',
      showLabel: true,
      iconSize: 24,
      fixed: true,
      safeAreaInsetBottom: true
    },
    propConfig: [
      { name: 'items', label: '导航项', type: 'array', itemType: 'object' },
      { name: 'defaultActive', label: '默认选中', type: 'number' },
      { name: 'activeColor', label: '选中颜色', type: 'color' },
      { name: 'inactiveColor', label: '未选中颜色', type: 'color' },
      { name: 'backgroundColor', label: '背景颜色', type: 'color' },
      { name: 'showLabel', label: '显示文字', type: 'boolean' },
      { name: 'iconSize', label: '图标大小', type: 'number' },
      { name: 'fixed', label: '固定底部', type: 'boolean' },
      { name: 'safeAreaInsetBottom', label: '安全区适配', type: 'boolean' }
    ],
    events: ['change', 'click']
  },
  {
    type: 'pull-refresh',
    name: '下拉刷新',
    icon: 'refresh',
    category: 'mobile',
    component: PullRefresh,
    defaultProps: {
      pullingText: '下拉刷新',
      loosingText: '释放刷新',
      loadingText: '加载中...',
      successText: '刷新成功',
      successDuration: 500,
      headHeight: 50,
      threshold: 50,
      disabled: false
    },
    propConfig: [
      { name: 'pullingText', label: '下拉提示', type: 'string' },
      { name: 'loosingText', label: '释放提示', type: 'string' },
      { name: 'loadingText', label: '加载提示', type: 'string' },
      { name: 'successText', label: '成功提示', type: 'string' },
      { name: 'successDuration', label: '成功显示时长', type: 'number' },
      { name: 'headHeight', label: '头部高度', type: 'number' },
      { name: 'threshold', label: '触发阈值', type: 'number' },
      { name: 'disabled', label: '禁用', type: 'boolean' }
    ],
    events: ['refresh']
  },
  {
    type: 'infinite-scroll',
    name: '无限滚动',
    icon: 'list',
    category: 'mobile',
    component: InfiniteScroll,
    defaultProps: {
      loadingText: '加载中...',
      finishedText: '没有更多了',
      errorText: '加载失败，点击重试',
      offset: 100,
      immediateCheck: true,
      disabled: false
    },
    propConfig: [
      { name: 'loadingText', label: '加载提示', type: 'string' },
      { name: 'finishedText', label: '完成提示', type: 'string' },
      { name: 'errorText', label: '错误提示', type: 'string' },
      { name: 'offset', label: '触发距离', type: 'number' },
      { name: 'immediateCheck', label: '立即检查', type: 'boolean' },
      { name: 'disabled', label: '禁用', type: 'boolean' }
    ],
    events: ['load', 'retry']
  },
  {
    type: 'swipe-cell',
    name: '滑动单元格',
    icon: 'swap-horizontal',
    category: 'mobile',
    component: SwipeCell,
    defaultProps: {
      disabled: false,
      leftWidth: 0,
      rightWidth: 80,
      stopPropagation: false
    },
    propConfig: [
      { name: 'disabled', label: '禁用', type: 'boolean' },
      { name: 'leftWidth', label: '左侧宽度', type: 'number' },
      { name: 'rightWidth', label: '右侧宽度', type: 'number' },
      { name: 'stopPropagation', label: '阻止冒泡', type: 'boolean' }
    ],
    events: ['open', 'close', 'click']
  }
]

export default mobileComponents
