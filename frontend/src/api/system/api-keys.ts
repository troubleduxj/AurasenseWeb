import { getJson, postJson, deleteJson } from "@/api/http";

export interface ApiKeyEntry {
  id: string;
  name: string;
  key_prefix: string;
  scopes: string[];
  rate_limit: string | null;
  expires_at: string | null;
  last_used_at: string | null;
  active: boolean;
  created_at: string;
}

export interface ApiKeyCreatePayload {
  name: string;
  scopes?: string[];
  rate_limit?: string | null;
  expires_at?: string | null;
}

export interface ApiKeyCreateResponse extends ApiKeyEntry {
  raw_key: string;
}

export interface ApiKeyQuery {
  active?: boolean | null;
  keyword?: string;
}

function buildQuery(params: Record<string, string>): string {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== "") search.set(key, value);
  });
  const query = search.toString();
  return query ? `?${query}` : "";
}

export function fetchApiKeys(query: ApiKeyQuery = {}): Promise<ApiKeyEntry[]> {
  return getJson<ApiKeyEntry[]>(
    `/api/v1/system/api-keys${buildQuery({
      active: query.active == null ? "" : String(query.active),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function createApiKey(payload: ApiKeyCreatePayload): Promise<ApiKeyCreateResponse> {
  return postJson<ApiKeyCreateResponse, ApiKeyCreatePayload>("/api/v1/system/api-keys", payload);
}

export function revokeApiKey(keyId: string): Promise<void> {
  return postJson<void, object>(`/api/v1/system/api-keys/${keyId}/revoke`, {});
}

export function deleteApiKey(keyId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/api-keys/${keyId}`);
}
