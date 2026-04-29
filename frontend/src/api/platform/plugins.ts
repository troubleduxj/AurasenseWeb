import { getJson } from "@/api/http";

export interface PluginInfo {
  name: string;
  version: string;
  description: string;
  dependencies: string[];
  migration_branch: string | null;
  enabled: boolean;
  migration_version: string | null;
}

export function fetchPlugins(): Promise<PluginInfo[]> {
  return getJson<PluginInfo[]>("/api/v1/system/plugins");
}
