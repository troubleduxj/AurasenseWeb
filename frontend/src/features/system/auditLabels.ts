const moduleLabelMap: Record<string, string> = {
  auth: "认证",
  "system.session": "会话管理",
  "system.user": "用户管理",
  "system.role": "角色管理",
  "system.config": "系统配置",
  "system.menu": "菜单管理",
  "system.dept": "部门管理",
  "system.dict": "字典管理",
  "monitor.device": "设备管理",
  "monitor.alarm": "告警管理",
};

const actionLabelMap: Record<string, string> = {
  login: "登录",
  logout: "退出登录",
  revoke: "强制下线",
  view: "查看",
  create: "新增",
  update: "更新",
  delete: "删除",
  export: "导出",
  import: "导入",
  assign: "分配",
  sync: "同步",
  refresh: "刷新",
  reset_password: "重置密码",
};

const targetTypeLabelMap: Record<string, string> = {
  session: "会话",
  user: "用户",
  role: "角色",
  config: "配置项",
  menu: "菜单",
  dept: "部门",
  dict: "字典",
  dict_type: "字典类型",
  dict_data: "字典条目",
  device: "设备",
  datasource: "数据源",
  device_type: "设备类型",
  device_field: "监测字段",
  alarm_rule: "告警规则",
  alarm_record: "告警记录",
};

function formatFallbackLabel(value: string): string {
  return value
    .split(/[._:-]+/)
    .filter(Boolean)
    .map((segment) => segment.charAt(0).toUpperCase() + segment.slice(1))
    .join(" / ");
}

export function labelAuditModule(moduleName: string): string {
  if (!moduleName) {
    return "-";
  }

  return moduleLabelMap[moduleName] ?? formatFallbackLabel(moduleName);
}

export function labelAuditAction(action: string): string {
  if (!action) {
    return "-";
  }

  return actionLabelMap[action] ?? formatFallbackLabel(action);
}

export function labelAuditTargetType(targetType: string | null): string {
  if (!targetType) {
    return "-";
  }

  return targetTypeLabelMap[targetType] ?? formatFallbackLabel(targetType);
}
