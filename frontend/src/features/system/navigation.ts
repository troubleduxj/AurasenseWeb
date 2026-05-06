import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export interface SystemPageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  navIcon: string;
  component: NonNullable<RouteRecordRaw["component"]>;
}

export const systemPageDefinitions: SystemPageDefinition[] = [
  {
    path: "dept",
    name: "SystemDepartment",
    titleKey: "system.pages.department.title",
    navTitleKey: "system.pages.department.title",
    navDescriptionKey: "system.pages.department.description",
    pageCode: "SD",
    permissionCode: "system:department:view",
    navIcon: "department",
    component: () => import("@/views/system/dept/index.vue"),
  },
  {
    path: "user",
    name: "SystemUser",
    titleKey: "system.pages.user.title",
    navTitleKey: "system.pages.user.title",
    navDescriptionKey: "system.pages.user.description",
    pageCode: "SU",
    permissionCode: "system:user:view",
    navIcon: "user",
    component: () => import("@/views/system/user/index.vue"),
  },
  {
    path: "role",
    name: "SystemRole",
    titleKey: "system.pages.role.title",
    navTitleKey: "system.pages.role.title",
    navDescriptionKey: "system.pages.role.description",
    pageCode: "SR",
    permissionCode: "system:role:view",
    navIcon: "role",
    component: () => import("@/views/system/role/index.vue"),
  },
  {
    path: "permission",
    name: "SystemPermission",
    titleKey: "system.pages.permission.title",
    navTitleKey: "system.pages.permission.title",
    navDescriptionKey: "system.pages.permission.description",
    pageCode: "SP",
    permissionCode: "system:permission:view",
    navIcon: "permission",
    component: () => import("@/views/system/permission/index.vue"),
  },
  {
    path: "menu",
    name: "SystemMenu",
    titleKey: "system.pages.menu.title",
    navTitleKey: "system.pages.menu.title",
    navDescriptionKey: "system.pages.menu.description",
    pageCode: "SM",
    permissionCode: "system:menu:view",
    navIcon: "menu",
    component: () => import("@/views/system/menu/index.vue"),
  },
  {
    path: "dict",
    name: "SystemDictionary",
    titleKey: "system.pages.dict.title",
    navTitleKey: "system.pages.dict.title",
    navDescriptionKey: "system.pages.dict.description",
    pageCode: "DI",
    permissionCode: "system:dictionary:view",
    navIcon: "dict",
    component: () => import("@/views/system/dict/index.vue"),
  },
  {
    path: "session",
    name: "SystemSession",
    titleKey: "system.pages.session.title",
    navTitleKey: "system.pages.session.title",
    navDescriptionKey: "system.pages.session.description",
    pageCode: "SS",
    permissionCode: "system:session:view",
    navIcon: "session",
    component: () => import("@/views/system/session/index.vue"),
  },
  {
    path: "audit-log",
    name: "SystemAuditLog",
    titleKey: "system.pages.auditLog.title",
    navTitleKey: "system.pages.auditLog.title",
    navDescriptionKey: "system.pages.auditLog.description",
    pageCode: "AL",
    permissionCode: "system:audit-log:view",
    navIcon: "audit",
    component: () => import("@/views/system/audit-log/index.vue"),
  },
  {
    path: "task",
    name: "SystemTask",
    titleKey: "system.pages.task.title",
    navTitleKey: "system.pages.task.title",
    navDescriptionKey: "system.pages.task.description",
    pageCode: "TK",
    permissionCode: "system:task:view",
    navIcon: "task",
    component: () => import("@/views/system/task/index.vue"),
  },
  {
    path: "import-batches",
    name: "SystemImportBatches",
    titleKey: "system.pages.importBatches.title",
    navTitleKey: "system.pages.importBatches.title",
    navDescriptionKey: "system.pages.importBatches.description",
    pageCode: "IB",
    permissionCode: "system:import-batch:view",
    navIcon: "task",
    component: () => import("@/views/system/import-batches/index.vue"),
  },
  {
    path: "api-key",
    name: "SystemApiKey",
    titleKey: "system.pages.apiKey.title",
    navTitleKey: "system.pages.apiKey.title",
    navDescriptionKey: "system.pages.apiKey.description",
    pageCode: "AK",
    permissionCode: "system:api-key:view",
    navIcon: "key",
    component: () => import("@/views/system/api-key/index.vue"),
  },
  {
    path: "scheduled-job",
    name: "SystemScheduledJob",
    titleKey: "system.pages.scheduledJob.title",
    navTitleKey: "system.pages.scheduledJob.title",
    navDescriptionKey: "system.pages.scheduledJob.description",
    pageCode: "SJ",
    permissionCode: "system:scheduled-job:view",
    navIcon: "clock",
    component: () => import("@/views/system/scheduled-job/index.vue"),
  },
  {
    path: "notification",
    name: "SystemNotification",
    titleKey: "system.pages.notification.title",
    navTitleKey: "system.pages.notification.title",
    navDescriptionKey: "system.pages.notification.description",
    pageCode: "NT",
    permissionCode: "system:notification:view",
    navIcon: "bell",
    component: () => import("@/views/system/notification/index.vue"),
  },
  {
    path: "workflow",
    name: "SystemWorkflow",
    titleKey: "system.pages.workflow.title",
    navTitleKey: "system.pages.workflow.title",
    navDescriptionKey: "system.pages.workflow.description",
    pageCode: "WF",
    permissionCode: "system:workflow:view",
    navIcon: "workflow",
    component: () => import("@/views/system/workflow/index.vue"),
  },
];

/** 组件映射表，用于后端驱动路由注册时匹配组件。 */
export const componentMap: Record<string, unknown> = Object.fromEntries(
  systemPageDefinitions.map((item) => [item.name, item.component]),
);

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "system",
  rootPath: "/system",
  pages: systemPageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: "system.section.title",
    sectionDescriptionKey: "system.section.description",
    sectionPath: "/system/user",
    navIcon: item.navIcon,
  })),
};
