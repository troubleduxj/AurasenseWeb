export const permissionPrimaryActions = ["view", "create", "update"];

const moduleLabelMap: Record<string, string> = {
  monitor: "监测业务",
  system: "系统设置",
};

const resourceLabelMap: Record<string, string> = {
  dashboard: "监测看板",
  realtime: "实时监测",
  history: "历史监测",
  device: "设备管理",
  list: "设备台账",
  type: "设备类型",
  field: "监测字段",
  datasource: "数据源",
  alarm: "告警管理",
  monitoring: "告警监控",
  rules: "告警规则",
  records: "告警记录",
  statistics: "统计分析",
  user: "用户管理",
  role: "角色管理",
  menu: "菜单管理",
  department: "部门管理",
  dept: "部门管理",
  permission: "权限管理",
  dictionary: "字典管理",
  dict: "字典管理",
  "audit-log": "审计日志",
  session: "会话管理",
  config: "系统配置",
};

const actionLabelMap: Record<string, string> = {
  view: "查看",
  create: "新增",
  update: "编辑",
  delete: "删除",
  export: "导出",
  import: "导入",
  revoke: "下线",
  assign: "分配",
  refresh: "刷新",
};

const menuTypeLabelMap: Record<string, string> = {
  directory: "目录",
  page: "页面",
  menu: "菜单",
  button: "按钮",
};

export function formatPermissionFallbackLabel(value: string): string {
  return value
    .split(/[._:-]+/)
    .filter(Boolean)
    .map((segment) => segment.charAt(0).toUpperCase() + segment.slice(1))
    .join(" / ");
}

export function labelPermissionModule(moduleKey: string): string {
  if (!moduleKey) {
    return "-";
  }

  return moduleLabelMap[moduleKey] ?? formatPermissionFallbackLabel(moduleKey);
}

export function labelPermissionResource(resourceKey: string): string {
  if (!resourceKey) {
    return "-";
  }

  const segments = resourceKey.split(":").filter(Boolean);
  const leaf = segments[segments.length - 1] ?? resourceKey;
  return resourceLabelMap[leaf] ?? formatPermissionFallbackLabel(leaf);
}

export function labelPermissionAction(action: string): string {
  if (!action) {
    return "-";
  }

  return actionLabelMap[action] ?? formatPermissionFallbackLabel(action);
}

export function labelPermissionMenuType(menuType: string): string {
  if (!menuType) {
    return "-";
  }

  return menuTypeLabelMap[menuType] ?? formatPermissionFallbackLabel(menuType);
}

export function orderPermissionAction(action: string): number {
  const actionOrder = ["view", "create", "update", "delete", "export", "import", "assign", "refresh", "revoke"];
  const index = actionOrder.indexOf(action);
  return index >= 0 ? index : 99;
}
