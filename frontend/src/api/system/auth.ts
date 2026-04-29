import { getJson, postJson } from "@/api/http";

export interface CurrentUser {
  id: string;
  username: string;
  display_name: string;
  email: string | null;
  is_active: boolean;
  is_superuser: boolean;
  last_login_at: string | null;
  current_session_id: string | null;
}

export interface LoginPayload {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  expires_in: number;
  user: CurrentUser;
}

export interface LogoutResponse {
  success: boolean;
  session_id: string | null;
}

export function login(payload: LoginPayload): Promise<LoginResponse> {
  return postJson<LoginResponse, LoginPayload>("/api/v1/auth/login", payload);
}

export function fetchCurrentUser(): Promise<CurrentUser> {
  return getJson<CurrentUser>("/api/v1/auth/me");
}

export function logout(): Promise<LogoutResponse> {
  return postJson<LogoutResponse, Record<string, never>>("/api/v1/auth/logout", {});
}
