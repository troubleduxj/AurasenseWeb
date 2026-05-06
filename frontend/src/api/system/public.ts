import { getJson } from "@/api/http";

export interface PublicBranding {
  system_title: string;
  system_subtitle?: string | null;
  logo_text?: string | null;
}

export function fetchPublicBranding(): Promise<PublicBranding> {
  return getJson<PublicBranding>("/api/v1/system/configs/public/branding");
}

export interface PublicThemeBrand {
  hue: number;
  saturation: number;
}

export interface PublicTheme {
  mode: "light" | "dark" | "auto";
  preset: string;
  brand: PublicThemeBrand;
  allow_user_override: boolean;
}

export function fetchPublicTheme(): Promise<PublicTheme> {
  return getJson<PublicTheme>("/api/v1/system/configs/public/theme");
}

export interface PublicSsoProvider {
  enabled: boolean;
  provider: string;
  display_name: string;
  authorize_path: string;
  start_path: string;
}

export function fetchPublicSso(): Promise<PublicSsoProvider> {
  return getJson<PublicSsoProvider>("/api/v1/system/configs/public/sso");
}
