import type { RouteRecordRaw } from "vue-router";

export interface OrderManagementPageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  component: NonNullable<RouteRecordRaw["component"]>;
}

export const order_managementPageDefinitions: OrderManagementPageDefinition[] = [
  {
    path: "list",
    name: "OrderManagementList",
    titleKey: "order_management.pages.list.title",
    navTitleKey: "order_management.pages.list.title",
    navDescriptionKey: "order_management.pages.list.description",
    pageCode: "PL",
    permissionCode: "order_management:list:view",
    component: () => import("@/views/order-management/index.vue"),
  },
];
