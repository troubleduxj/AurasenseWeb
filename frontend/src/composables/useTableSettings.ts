import { computed } from "vue";
import { useRoute } from "vue-router";

import { usePlatformSettingsStore } from "@/store/system/platformSettings";

export function useTableSettings(pageKey?: string) {
  const route = useRoute();
  const platformSettingsStore = usePlatformSettingsStore();
  void platformSettingsStore.ensureLoaded();

  return computed(() => {
    const resolvedPageKey = pageKey || String(route.meta.pageKey ?? "");
    return platformSettingsStore.resolveTableSettings(resolvedPageKey);
  });
}
