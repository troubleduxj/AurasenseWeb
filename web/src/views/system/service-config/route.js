export default {
  path: "/system/service-config",
  name: "服务配置管理",
  component: () => import("@/views/system/service-config/index.vue"),
  meta: {
    title: "服务配置管理",
    icon: "material-symbols:settings-applications",
    order: 50,
    // permission: "system:service-config", // 可根据需要添加权限控制
  },
};
