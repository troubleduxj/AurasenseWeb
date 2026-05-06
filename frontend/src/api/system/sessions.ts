import { getJson, postJson } from "@/api/http";

export interface SystemSession {
  id: string;
  user_id: string;
  username: string;
  display_name: string;
  session_key: string;
  token_jti: string;
  status: string;
  ip_address: string | null;
  user_agent: string | null;
  is_current: boolean;
  is_expired: boolean;
  created_at: string;
  last_seen_at: string;
  expires_at: string;
  logged_out_at: string | null;
  revoked_at: string | null;
  revoke_reason: string | null;
}

export interface SystemSessionSummary {
  total: number;
  active: number;
  revoked: number;
  closed: number;
  expired: number;
}

export interface SystemSessionListResponse {
  items: SystemSession[];
  total: number;
  page: number;
  page_size: number;
  summary: SystemSessionSummary;
}

export interface SystemSessionQuery {
  status?: string;
  user_id?: string;
  session_id?: string;
  keyword?: string;
  current_only?: boolean;
  page?: number;
  page_size?: number;
}

export interface RevokeSystemSessionPayload {
  reason?: string | null;
}

export interface BulkRevokeSystemSessionsPayload {
  session_ids: string[];
  reason?: string | null;
}

export interface BulkRevokeSystemSessionsResponse {
  revoked_count: number;
  skipped_count: number;
  skipped_ids: string[];
  items: SystemSession[];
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

function buildSessionSummary(items: SystemSession[]): SystemSessionSummary {
  return {
    total: items.length,
    active: items.filter((item) => item.status === "active" && !item.is_expired).length,
    revoked: items.filter((item) => item.status === "revoked").length,
    closed: items.filter((item) => item.status === "closed").length,
    expired: items.filter((item) => item.is_expired).length,
  };
}

function normalizeSessionListResponse(
  payload: SystemSession[] | SystemSessionListResponse,
  fallbackPage: number,
  fallbackPageSize: number,
): SystemSessionListResponse {
  if (Array.isArray(payload)) {
    return {
      items: payload,
      total: payload.length,
      page: fallbackPage,
      page_size: fallbackPageSize,
      summary: buildSessionSummary(payload),
    };
  }

  const items = Array.isArray(payload.items) ? payload.items : [];
  return {
    items,
    total: typeof payload.total === "number" ? payload.total : items.length,
    page: typeof payload.page === "number" ? payload.page : fallbackPage,
    page_size: typeof payload.page_size === "number" ? payload.page_size : fallbackPageSize,
    summary: payload.summary ?? buildSessionSummary(items),
  };
}

export async function fetchSystemSessions(query: SystemSessionQuery = {}): Promise<SystemSessionListResponse> {
  const response = await getJson<SystemSession[] | SystemSessionListResponse>(
    `/api/v1/system/sessions${buildQuery({
      status: query.status ?? "",
      user_id: query.user_id ?? "",
      session_id: query.session_id ?? "",
      keyword: query.keyword ?? "",
      current_only: query.current_only ? "true" : "",
      page: query.page == null ? "" : String(query.page),
      page_size: query.page_size == null ? "" : String(query.page_size),
    })}`,
  );

  return normalizeSessionListResponse(response, query.page ?? 1, query.page_size ?? 20);
}

export function revokeSystemSession(
  sessionId: string,
  payload: RevokeSystemSessionPayload,
): Promise<SystemSession> {
  return postJson<SystemSession, RevokeSystemSessionPayload>(`/api/v1/system/sessions/${sessionId}/revoke`, payload);
}

export function bulkRevokeSystemSessions(
  payload: BulkRevokeSystemSessionsPayload,
): Promise<BulkRevokeSystemSessionsResponse> {
  return postJson<BulkRevokeSystemSessionsResponse, BulkRevokeSystemSessionsPayload>(
    "/api/v1/system/sessions/bulk-revoke",
    payload,
  );
}
