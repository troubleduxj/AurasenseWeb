import type { SystemRoleSummary } from "@/api/system/access";
import type { CurrentUser } from "@/api/system/auth";
import type { WorkbenchWidgetArea } from "./types";

export interface WorkbenchTemplatePreferences {
  hiddenWidgetKeys: string[];
  widgetOrder: Partial<Record<WorkbenchWidgetArea, string[]>>;
}

export interface ResolvedWorkbenchTemplate {
  key: string;
  label: string;
  description: string;
  preferences: WorkbenchTemplatePreferences;
}

const superAdminTemplate: ResolvedWorkbenchTemplate = {
  key: "super-admin",
  label: "平台治理布局",
  description: "突出系统治理、平台状态与工作台级快捷入口，适合管理员与平台负责人。",
  preferences: {
    hiddenWidgetKeys: ["home-trend", "home-pie"],
    widgetOrder: {
      overview: ["home-welcome"],
      business: ["home-metrics", "monitor-alarm-trend", "monitor-alarm-distribution"],
      shortcuts: [
        "monitor-quick-actions",
        "workbench-recent-visits",
        "workbench-favorites",
      ],
      tasks: [
        "monitor-alarm-summary",
        "monitor-device-status",
        "system-notification-summary",
        "system-governance-summary",
      ],
      insights: [
        "platform-system-monitor",
        "platform-plugin-status",
      ],
    },
  },
};

const opsTemplate: ResolvedWorkbenchTemplate = {
  key: "operations",
  label: "监控运维布局",
  description: "优先展示告警、设备状态和监测快捷入口，适合运维与值守角色。",
  preferences: {
    hiddenWidgetKeys: ["home-trend", "home-pie"],
    widgetOrder: {
      overview: ["home-welcome"],
      business: ["home-metrics", "monitor-alarm-trend", "monitor-alarm-distribution"],
      shortcuts: [
        "monitor-quick-actions",
        "workbench-recent-visits",
        "workbench-favorites",
      ],
      tasks: [
        "monitor-alarm-summary",
        "monitor-device-status",
        "system-notification-summary",
        "system-governance-summary",
      ],
      insights: [
        "platform-system-monitor",
        "platform-plugin-status",
      ],
    },
  },
};

const analystTemplate: ResolvedWorkbenchTemplate = {
  key: "analyst",
  label: "分析协同布局",
  description: "保留趋势与分布视图，兼顾最近访问、通知和平台摘要。",
  preferences: {
    hiddenWidgetKeys: ["home-trend", "home-pie"],
    widgetOrder: {
      overview: ["home-welcome"],
      business: ["home-metrics", "monitor-alarm-trend", "monitor-alarm-distribution"],
      shortcuts: [
        "workbench-recent-visits",
        "workbench-favorites",
        "monitor-quick-actions",
      ],
      tasks: [
        "monitor-alarm-summary",
        "monitor-device-status",
        "system-notification-summary",
        "system-governance-summary",
      ],
      insights: [
        "platform-system-monitor",
        "platform-plugin-status",
      ],
    },
  },
};

const standardTemplate: ResolvedWorkbenchTemplate = {
  key: "standard",
  label: "通用工作台布局",
  description: "优先展示最近访问、收藏和消息提醒，适合普通业务用户。",
  preferences: {
    hiddenWidgetKeys: [
      "home-trend",
      "home-pie",
      "platform-system-monitor",
      "platform-plugin-status",
      "system-governance-summary",
    ],
    widgetOrder: {
      overview: ["home-welcome"],
      business: ["home-metrics", "monitor-alarm-trend", "monitor-alarm-distribution"],
      shortcuts: [
        "workbench-recent-visits",
        "workbench-favorites",
        "monitor-quick-actions",
      ],
      tasks: [
        "monitor-alarm-summary",
        "monitor-device-status",
        "system-notification-summary",
        "system-governance-summary",
      ],
      insights: [
        "platform-system-monitor",
        "platform-plugin-status",
      ],
    },
  },
};

function hasRole(roles: SystemRoleSummary[], matcher: (value: string) => boolean) {
  return roles.some((role) => matcher(role.code) || matcher(role.name));
}

export function resolveWorkbenchTemplate(
  currentUser: CurrentUser | null,
  roles: SystemRoleSummary[],
): ResolvedWorkbenchTemplate {
  if (currentUser?.is_superuser) {
    return superAdminTemplate;
  }

  if (
    hasRole(roles, (value) => /ops|operation|monitor|alarm|运维|监控|值守/i.test(value))
  ) {
    return opsTemplate;
  }

  if (
    hasRole(roles, (value) => /analysis|report|data|audit|分析|报表|审计/i.test(value))
  ) {
    return analystTemplate;
  }

  return standardTemplate;
}
