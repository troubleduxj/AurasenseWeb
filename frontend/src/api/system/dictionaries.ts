import { deleteJson, getJson, postJson, putJson } from "@/api/http";

export interface SystemDictType {
  id: string;
  code: string;
  name: string;
  category: string;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_system: boolean;
  item_count: number;
  created_at: string;
  updated_at: string;
}

export interface SystemDictData {
  id: string;
  dict_type_id: string;
  dict_type_code: string;
  dict_type_name: string;
  label: string;
  value: string;
  color: string | null;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_default: boolean;
  created_at: string;
  updated_at: string;
}

export interface SystemDictTypeCreatePayload {
  code: string;
  name: string;
  category: string;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_system: boolean;
}

export interface SystemDictTypeUpdatePayload {
  name?: string;
  category?: string;
  description?: string | null;
  sort?: number;
  enabled?: boolean;
  is_system?: boolean;
}

export interface SystemDictDataCreatePayload {
  dict_type_id: string;
  label: string;
  value: string;
  color: string | null;
  description: string | null;
  sort: number;
  enabled: boolean;
  is_default: boolean;
}

export interface SystemDictDataUpdatePayload {
  label?: string;
  value?: string;
  color?: string | null;
  description?: string | null;
  sort?: number;
  enabled?: boolean;
  is_default?: boolean;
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

export function fetchSystemDictTypes(query: { enabled?: boolean | null; keyword?: string } = {}): Promise<SystemDictType[]> {
  return getJson<SystemDictType[]>(
    `/api/v1/system/dicts/types${buildQuery({
      enabled: query.enabled == null ? "" : String(query.enabled),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function createSystemDictType(payload: SystemDictTypeCreatePayload): Promise<SystemDictType> {
  return postJson<SystemDictType, SystemDictTypeCreatePayload>("/api/v1/system/dicts/types", payload);
}

export function updateSystemDictType(dictTypeId: string, payload: SystemDictTypeUpdatePayload): Promise<SystemDictType> {
  return putJson<SystemDictType, SystemDictTypeUpdatePayload>(`/api/v1/system/dicts/types/${dictTypeId}`, payload);
}

export function deleteSystemDictType(dictTypeId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/dicts/types/${dictTypeId}`);
}

export function fetchSystemDictData(
  query: {
    dict_type_id?: string;
    enabled?: boolean | null;
    keyword?: string;
  } = {},
): Promise<SystemDictData[]> {
  return getJson<SystemDictData[]>(
    `/api/v1/system/dicts/data${buildQuery({
      dict_type_id: query.dict_type_id ?? "",
      enabled: query.enabled == null ? "" : String(query.enabled),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function createSystemDictData(payload: SystemDictDataCreatePayload): Promise<SystemDictData> {
  return postJson<SystemDictData, SystemDictDataCreatePayload>("/api/v1/system/dicts/data", payload);
}

export function updateSystemDictData(dictDataId: string, payload: SystemDictDataUpdatePayload): Promise<SystemDictData> {
  return putJson<SystemDictData, SystemDictDataUpdatePayload>(`/api/v1/system/dicts/data/${dictDataId}`, payload);
}

export function deleteSystemDictData(dictDataId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/dicts/data/${dictDataId}`);
}
