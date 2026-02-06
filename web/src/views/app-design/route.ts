import type { RouteRecordRaw } from 'vue-router'

const Layout = () => import('@/layout/index.vue')

const route: RouteRecordRaw = {
  name: 'AppDesign',
  path: '/app-design',
  component: Layout,
  redirect: '/app-design/page-manage',
  meta: {
    title: '应用设计',
    icon: 'mdi:application-edit-outline',
    order: 2,
  },
  children: [
    {
      name: 'PageManage',
      path: '/app-design/page-manage',
      component: () => import('./page-manage/index.vue'),
      meta: {
        title: '页面管理',
        icon: 'material-symbols:dashboard-customize',
        keepAlive: true,
      },
    },
    {
      name: 'PageDesign',
      path: '/app-design/page-design',
      component: () => import('./page-design/index.vue'),
      meta: {
        title: '页面设计',
        icon: 'mdi:monitor-dashboard',
        keepAlive: false,
      },
    },
    {
      name: 'PageDesigner',
      path: '/app-design/page-design/design/:pageCode',
      component: () => import('./page-design/PageDesigner.vue'),
      meta: {
        title: '页面设计器',
        icon: 'material-symbols:design-services',
        keepAlive: false,
        isHidden: true,
        activeMenu: '/app-design/page-manage'
      },
    },
    {
      name: 'PagePreview',
      path: '/app-design/page-design/preview/:pageCode',
      component: () => import('./page-design/PageRenderer.vue'),
      meta: {
        title: '页面预览',
        icon: 'material-symbols:preview',
        keepAlive: false,
        isHidden: true,
        activeMenu: '/app-design/page-manage'
      },
    },
  ],
}

/**
 * 动态页面渲染器路由
 * 用于渲染通过页面设计器发布的动态页面
 * 菜单配置时使用: component: "DynamicPageRenderer?pageId={page_id}"
 */
export const DynamicPageRenderer = () => import('./page-design/DynamicPageRenderer.vue')

export default route
