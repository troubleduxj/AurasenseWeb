import { getJson } from "@/api/http";

export interface PublicBranding {
  system_title: string;
  system_subtitle?: string | null;
  logo_text?: string | null;
}

export function fetchPublicBranding(): Promise<PublicBranding> {
  return getJson<PublicBranding>("/api/v1/system/configs/public/branding");
}
