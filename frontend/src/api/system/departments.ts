import { deleteJson, getJson, postJson, putJson } from "@/api/http";

export interface SystemDepartment {
  id: string;
  parent_id: string | null;
  parent_name: string | null;
  code: string;
  name: string;
  leader: string | null;
  contact_phone: string | null;
  description: string | null;
  sort: number;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface SystemDepartmentTreeNode {
  id: string;
  parent_id: string | null;
  code: string;
  name: string;
  leader: string | null;
  contact_phone: string | null;
  description: string | null;
  sort: number;
  enabled: boolean;
  children: SystemDepartmentTreeNode[];
}

export interface SystemDepartmentCreatePayload {
  parent_id: string | null;
  code: string;
  name: string;
  leader: string | null;
  contact_phone: string | null;
  description: string | null;
  sort: number;
  enabled: boolean;
}

export interface SystemDepartmentUpdatePayload {
  parent_id?: string | null;
  name?: string;
  leader?: string | null;
  contact_phone?: string | null;
  description?: string | null;
  sort?: number;
  enabled?: boolean;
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

export function fetchSystemDepartments(query: { enabled?: boolean | null; keyword?: string } = {}): Promise<SystemDepartment[]> {
  return getJson<SystemDepartment[]>(
    `/api/v1/system/departments${buildQuery({
      enabled: query.enabled == null ? "" : String(query.enabled),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function fetchSystemDepartmentTree(query: { enabled?: boolean | null; keyword?: string } = {}): Promise<SystemDepartmentTreeNode[]> {
  return getJson<SystemDepartmentTreeNode[]>(
    `/api/v1/system/departments/tree${buildQuery({
      enabled: query.enabled == null ? "" : String(query.enabled),
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function createSystemDepartment(payload: SystemDepartmentCreatePayload): Promise<SystemDepartment> {
  return postJson<SystemDepartment, SystemDepartmentCreatePayload>("/api/v1/system/departments", payload);
}

export function updateSystemDepartment(departmentId: string, payload: SystemDepartmentUpdatePayload): Promise<SystemDepartment> {
  return putJson<SystemDepartment, SystemDepartmentUpdatePayload>(`/api/v1/system/departments/${departmentId}`, payload);
}

export function deleteSystemDepartment(departmentId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/departments/${departmentId}`);
}
