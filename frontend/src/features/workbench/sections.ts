import type { WorkbenchWidgetArea } from "./types";

export interface WorkbenchSectionMeta {
  key: WorkbenchWidgetArea;
  title: string;
  description: string;
  icon: string;
  emptyTitle: string;
  emptyDescription: string;
}

export const workbenchSectionOrder: WorkbenchWidgetArea[] = [
  "overview",
  "business",
  "shortcuts",
  "tasks",
  "insights",
];

export const workbenchSectionMeta: Record<WorkbenchWidgetArea, WorkbenchSectionMeta> = {
  overview: {
    key: "overview",
    title: "欢迎总览",
    description: "登录后的首屏信息，承接身份、主题氛围和平台入口。",
    icon: "carbon:user-multiple",
    emptyTitle: "欢迎区已隐藏",
    emptyDescription: "当前分区的小组件都被隐藏了，可以在布局管理中重新开启。",
  },
  business: {
    key: "business",
    title: "业务概览",
    description: "聚合监测、设备与业务运行摘要，作为工作台主内容区。",
    icon: "carbon:data-vis-4",
    emptyTitle: "业务概览暂未展示",
    emptyDescription: "当前没有可见业务卡片，可能是权限未覆盖或被手动隐藏。",
  },
  shortcuts: {
    key: "shortcuts",
    title: "快捷入口",
    description: "沉淀高频操作入口，减少多级菜单跳转成本。",
    icon: "carbon:launch",
    emptyTitle: "快捷入口为空",
    emptyDescription: "后续可继续接入最近访问、收藏入口或插件自定义快捷动作。",
  },
  tasks: {
    key: "tasks",
    title: "通知与待办",
    description: "面向当前角色的提醒、治理项和待处理事务。",
    icon: "carbon:task",
    emptyTitle: "通知待办区为空",
    emptyDescription: "可以继续接入更多列表型卡片，例如审批、审计和任务结果摘要。",
  },
  insights: {
    key: "insights",
    title: "趋势与洞察",
    description: "用于承载图表、平台健康度、插件状态与趋势分析。",
    icon: "carbon:chart-line",
    emptyTitle: "洞察区暂无卡片",
    emptyDescription: "可继续补充系统监控、趋势图和聚合分析型卡片。",
  },
};
