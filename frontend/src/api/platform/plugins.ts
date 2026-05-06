import { getJson, postJson } from "@/api/http";

export interface PluginInfo {
  name: string;
  version: string;
  description: string;
  dependencies: string[];
  migration_branch: string | null;
  enabled: boolean;
  migration_version: string | null;
}

export interface PluginActionResponse {
  name: string;
  enabled?: boolean;
  note?: string;
  result?: string;
  error?: string;
}

export function fetchPlugins(): Promise<PluginInfo[]> {
  return getJson<PluginInfo[]>("/api/v1/system/plugins");
}

export function enablePlugin(pluginName: string): Promise<PluginActionResponse> {
  return postJson<PluginActionResponse, Record<string, never>>(
    `/api/v1/system/plugins/${encodeURIComponent(pluginName)}/enable`,
    {},
  );
}

export function disablePlugin(pluginName: string): Promise<PluginActionResponse> {
  return postJson<PluginActionResponse, Record<string, never>>(
    `/api/v1/system/plugins/${encodeURIComponent(pluginName)}/disable`,
    {},
  );
}

export function migratePlugin(pluginName: string): Promise<PluginActionResponse> {
  return postJson<PluginActionResponse, Record<string, never>>(
    `/api/v1/system/plugins/${encodeURIComponent(pluginName)}/migrate`,
    {},
  );
}
