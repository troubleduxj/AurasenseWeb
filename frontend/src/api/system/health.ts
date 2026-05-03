import { getJson } from "@/api/http";

export interface HealthReadyResponse {
  status: "ready" | "not_ready";
  database: boolean;
}

export interface HealthLiveResponse {
  status: "alive";
}

export function fetchHealthReady(): Promise<HealthReadyResponse> {
  return getJson<HealthReadyResponse>("/api/v1/health/ready");
}

export function fetchHealthLive(): Promise<HealthLiveResponse> {
  return getJson<HealthLiveResponse>("/api/v1/health/live");
}
