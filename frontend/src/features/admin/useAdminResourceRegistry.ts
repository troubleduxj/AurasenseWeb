import { computed, ref } from "vue";

import { fetchAdminResourceRegistry } from "@/api/admin/resources";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";

const registry = ref<AdminResourceMeta[]>([]);
const loaded = ref(false);
const loading = ref(false);
const errorMessage = ref("");

export function useAdminResourceRegistry() {
  async function ensureLoaded(force = false): Promise<AdminResourceMeta[]> {
    if (loaded.value && !force) {
      return registry.value;
    }

    loading.value = true;
    errorMessage.value = "";
    try {
      registry.value = await fetchAdminResourceRegistry();
      loaded.value = true;
      return registry.value;
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : "加载资源注册表失败。";
      throw error;
    } finally {
      loading.value = false;
    }
  }

  function findByModel(model: string): AdminResourceMeta | undefined {
    return registry.value.find((resource) => resource.model === model);
  }

  function findByName(name: string): AdminResourceMeta | undefined {
    return registry.value.find((resource) => resource.name === name);
  }

  return {
    registry: computed(() => registry.value),
    loaded: computed(() => loaded.value),
    loading: computed(() => loading.value),
    errorMessage: computed(() => errorMessage.value),
    ensureLoaded,
    findByModel,
    findByName,
  };
}
