import { deleteJson, getJson, postJson, putJson } from "@/api/http";

export interface SystemRoleOption {
  id: string;
  code: string;
  name: string;
}

export interface SystemUser {
  id: string;
  username: string;
  display_name: string;
  email: string | null;
  is_active: boolean;
  is_superuser: boolean;
  role_ids: string[];
  roles: SystemRoleOption[];
}

export interface SystemUserCreatePayload {
  username: string;
  display_name: string;
  email: string | null;
  password: string;
  is_active: boolean;
  is_superuser: boolean;
  role_ids: string[];
}

export interface SystemUserUpdatePayload {
  display_name?: string;
  email?: string | null;
  password?: string | null;
  is_active?: boolean;
  is_superuser?: boolean;
  role_ids?: string[];
}

export interface SystemRole {
  id: string;
  code: string;
  name: string;
  description: string | null;
  enabled: boolean;
  is_system: boolean;
  menu_ids: string[];
}

export interface SystemRoleCreatePayload {
  code: string;
  name: string;
  description: string | null;
  enabled: boolean;
  is_system: boolean;
  menu_ids: string[];
}

export interface SystemRoleUpdatePayload {
  name?: string;
  description?: string | null;
  enabled?: boolean;
  is_system?: boolean;
  menu_ids?: string[];
}

export interface SystemMenu {
  id: string;
  parent_id: string | null;
  parent_title: string | null;
  code: string;
  title: string;
  description: string | null;
  path: string | null;
  route_name: string | null;
  component: string | null;
  redirect: string | null;
  icon: string | null;
  permission_code: string | null;
  menu_type: string;
  sort: number;
  is_visible: boolean;
  is_enabled: boolean;
}

export interface SystemMenuCreatePayload {
  parent_id: string | null;
  code: string;
  title: string;
  description: string | null;
  path: string | null;
  route_name: string | null;
  component: string | null;
  redirect: string | null;
  icon: string | null;
  permission_code: string | null;
  menu_type: string;
  sort: number;
  is_visible: boolean;
  is_enabled: boolean;
}

export interface SystemMenuUpdatePayload {
  parent_id?: string | null;
  title?: string;
  description?: string | null;
  path?: string | null;
  route_name?: string | null;
  component?: string | null;
  redirect?: string | null;
  icon?: string | null;
  permission_code?: string | null;
  menu_type?: string;
  sort?: number;
  is_visible?: boolean;
  is_enabled?: boolean;
}

export function fetchSystemUsers(): Promise<SystemUser[]> {
  return getJson<SystemUser[]>("/api/v1/system/users");
}

export function createSystemUser(payload: SystemUserCreatePayload): Promise<SystemUser> {
  return postJson<SystemUser, SystemUserCreatePayload>("/api/v1/system/users", payload);
}

export function updateSystemUser(userId: string, payload: SystemUserUpdatePayload): Promise<SystemUser> {
  return putJson<SystemUser, SystemUserUpdatePayload>(`/api/v1/system/users/${userId}`, payload);
}

export function deleteSystemUser(userId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/users/${userId}`);
}

export function fetchSystemRoles(): Promise<SystemRole[]> {
  return getJson<SystemRole[]>("/api/v1/system/roles");
}

export function createSystemRole(payload: SystemRoleCreatePayload): Promise<SystemRole> {
  return postJson<SystemRole, SystemRoleCreatePayload>("/api/v1/system/roles", payload);
}

export function updateSystemRole(roleId: string, payload: SystemRoleUpdatePayload): Promise<SystemRole> {
  return putJson<SystemRole, SystemRoleUpdatePayload>(`/api/v1/system/roles/${roleId}`, payload);
}

export function deleteSystemRole(roleId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/roles/${roleId}`);
}

export function fetchSystemMenus(): Promise<SystemMenu[]> {
  return getJson<SystemMenu[]>("/api/v1/system/menus");
}

export function createSystemMenu(payload: SystemMenuCreatePayload): Promise<SystemMenu> {
  return postJson<SystemMenu, SystemMenuCreatePayload>("/api/v1/system/menus", payload);
}

export function updateSystemMenu(menuId: string, payload: SystemMenuUpdatePayload): Promise<SystemMenu> {
  return putJson<SystemMenu, SystemMenuUpdatePayload>(`/api/v1/system/menus/${menuId}`, payload);
}

export function deleteSystemMenu(menuId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/menus/${menuId}`);
}
