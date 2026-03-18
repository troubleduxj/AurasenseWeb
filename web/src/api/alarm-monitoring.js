/**
 * 报警监控 API
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

export const alarmMonitoringApi = {
  // 获取系统整体状态
  getSystemStatus: () => requestV2.get("/alarm-monitoring/status"),

  // 获取报警引擎状态
  getEngineStatus: () => requestV2.get("/alarm-monitoring/engine/status"),

  // 获取调度器状态
  getSchedulerStatus: () => requestV2.get("/alarm-monitoring/scheduler/status"),

  // 刷新规则缓存
  refreshRules: () => requestV2.post("/alarm-monitoring/engine/refresh"),

  // 获取报警统计
  getStatistics: (days = 7) =>
    requestV2.get("/alarm-monitoring/statistics", { params: { days } }),

  // 健康检查
  healthCheck: () => requestV2.get("/alarm-monitoring/health"),
};

export default alarmMonitoringApi;

