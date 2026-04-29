import type { AlarmStatus, TelemetryQuality, TelemetryValue } from "@/types/monitor";

export type StatusTone = "alarm" | "online" | "offline" | "warning" | "maintenance";

const dateTimeFormatter = new Intl.DateTimeFormat("zh-CN", {
  dateStyle: "medium",
  timeStyle: "short",
});

export function formatDateTime(value: string | Date): string {
  return dateTimeFormatter.format(typeof value === "string" ? new Date(value) : value);
}

export function alarmStatusToTone(status: AlarmStatus): Exclude<StatusTone, "maintenance"> {
  if (status === "active") {
    return "alarm";
  }

  if (status === "acknowledged") {
    return "warning";
  }

  if (status === "resolved") {
    return "online";
  }

  return "offline";
}

export function telemetryQualityToTone(quality: TelemetryQuality): Exclude<StatusTone, "maintenance"> {
  if (quality === "alarm") {
    return "alarm";
  }

  if (quality === "warning") {
    return "warning";
  }

  if (quality === "stale") {
    return "offline";
  }

  return "online";
}

export function telemetryQualityLabel(quality: TelemetryQuality): string {
  if (quality === "alarm") {
    return "告警激活";
  }

  if (quality === "warning") {
    return "需要关注";
  }

  if (quality === "stale") {
    return "信号陈旧";
  }

  return "状态稳定";
}

export function formatTelemetryValue(value: TelemetryValue): string {
  return typeof value === "number" ? `${value}` : String(value);
}
