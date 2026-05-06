import { getJson, postJson, putJson } from "@/api/http";

export interface SystemConfigEntry {
  id: string;
  key: string;
  name: string;
  category: string;
  value: string;
  value_type: string;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_system: boolean;
  is_secret: boolean;
  created_at: string;
  updated_at: string;
}

export interface SystemConfigCreatePayload {
  key: string;
  name: string;
  category: string;
  value: string;
  value_type: string;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_system: boolean;
  is_secret: boolean;
}

export interface SystemConfigUpdatePayload {
  name?: string;
  category?: string;
  value?: string;
  value_type?: string;
  description?: string | null;
  sort?: number;
  enabled?: boolean;
  is_system?: boolean;
  is_secret?: boolean;
}

export interface SystemConfigQuery {
  category?: string;
  enabled?: boolean | null;
  keyword?: string;
}

export interface SystemAuditLog {
  id: string;
  actor_user_id: string | null;
  actor_username: string | null;
  module: string;
  action: string;
  target_type: string | null;
  target_id: string | null;
  target_name: string | null;
  status: string;
  ip_address: string | null;
  user_agent: string | null;
  session_id: string | null;
  message: string | null;
  detail: Record<string, unknown>;
  before_value: Record<string, unknown> | null;
  after_value: Record<string, unknown> | null;
  diff: Record<string, { old: unknown; new: unknown }> | null;
  created_at: string;
  updated_at: string;
}

export interface SystemAuditLogListResponse {
  items: SystemAuditLog[];
  total: number;
  page: number;
  page_size: number;
}

export interface SystemAuditLogQuery {
  module?: string;
  action?: string;
  status?: string;
  actor?: string;
  target_type?: string;
  target_id?: string;
  keyword?: string;
  page?: number;
  page_size?: number;
}

function buildQuery(params: Record<string, string>): string {
  const search = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== "") {
      search.set(key, value);
    }
  });

  const query = search.toString();
  return query ? `?${query}` : "";
}

export function fetchSystemConfigs(query: SystemConfigQuery = {}): Promise<SystemConfigEntry[]> {
  return getJson<SystemConfigEntry[]>(
    `/api/v1/system/configs${buildQuery({
      category: query.category ?? "",
      enabled: query.enabled == null ? "" : String(query.enabled),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function createSystemConfig(payload: SystemConfigCreatePayload): Promise<SystemConfigEntry> {
  return postJson<SystemConfigEntry, SystemConfigCreatePayload>("/api/v1/system/configs", payload);
}

export function updateSystemConfig(configId: string, payload: SystemConfigUpdatePayload): Promise<SystemConfigEntry> {
  return putJson<SystemConfigEntry, SystemConfigUpdatePayload>(`/api/v1/system/configs/${configId}`, payload);
}

function normalizeAuditLogListResponse(
  payload: SystemAuditLog[] | SystemAuditLogListResponse,
  fallbackPage: number,
  fallbackPageSize: number,
): SystemAuditLogListResponse {
  if (Array.isArray(payload)) {
    return {
      items: payload,
      total: payload.length,
      page: fallbackPage,
      page_size: fallbackPageSize,
    };
  }

  return {
    items: Array.isArray(payload.items) ? payload.items : [],
    total: typeof payload.total === "number" ? payload.total : Array.isArray(payload.items) ? payload.items.length : 0,
    page: typeof payload.page === "number" ? payload.page : fallbackPage,
    page_size: typeof payload.page_size === "number" ? payload.page_size : fallbackPageSize,
  };
}

export async function fetchSystemAuditLogs(query: SystemAuditLogQuery = {}): Promise<SystemAuditLogListResponse> {
  const response = await getJson<SystemAuditLog[] | SystemAuditLogListResponse>(
    `/api/v1/system/audit-logs${buildQuery({
      module: query.module ?? "",
      action: query.action ?? "",
      status: query.status ?? "",
      actor: query.actor ?? "",
      target_type: query.target_type ?? "",
      target_id: query.target_id ?? "",
      keyword: query.keyword ?? "",
      page: query.page == null ? "" : String(query.page),
      page_size: query.page_size == null ? "" : String(query.page_size),
    })}`,
  );

  return normalizeAuditLogListResponse(response, query.page ?? 1, query.page_size ?? 20);
}
