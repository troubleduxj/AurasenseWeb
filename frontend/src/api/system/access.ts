import { getJson } from "@/api/http";

export interface SystemRoleSummary {
  id: string;
  code: string;
  name: string;
}

export interface SystemMenuNode {
  id: string;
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
  children: SystemMenuNode[];
}

export interface CurrentUserAccess {
  roles: SystemRoleSummary[];
  permissions: string[];
  menus: SystemMenuNode[];
}

export function fetchCurrentUserAccess(): Promise<CurrentUserAccess> {
  return getJson<CurrentUserAccess>("/api/v1/system/access");
}
