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
  summary: SystemSessionSummary;
}

export interface SystemSessionQuery {
  status?: string;
  user_id?: string;
  keyword?: string;
  limit?: number;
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

export function fetchSystemSessions(query: SystemSessionQuery = {}): Promise<SystemSessionListResponse> {
  return getJson<SystemSessionListResponse>(
    `/api/v1/system/sessions${buildQuery({
      status: query.status ?? "",
      user_id: query.user_id ?? "",
      keyword: query.keyword ?? "",
      limit: query.limit == null ? "" : String(query.limit),
    })}`,
  );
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
