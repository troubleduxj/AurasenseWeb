import { ref, type Ref } from "vue";

import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceRegistry } from "@/features/admin/useAdminResourceRegistry";

export interface AdminResourceMetadataTarget {
  model: string;
  target: Ref<AdminResourceMeta | null>;
}

export interface AdminResourceMetadataMessages {
  missing: string;
  loadError: string;
}

export function useAdminResourceMetadata() {
  const registry = useAdminResourceRegistry();
  const errorMessage = ref("");

  function assignTargets(targets: AdminResourceMetadataTarget[]): boolean {
    targets.forEach(({ model, target }) => {
      target.value = registry.findByModel(model) ?? null;
    });

    return targets.every(({ target }) => target.value !== null);
  }

  async function loadResources(
    targets: AdminResourceMetadataTarget[],
    messages: AdminResourceMetadataMessages,
  ): Promise<void> {
    errorMessage.value = "";

    try {
      await registry.ensureLoaded();
      let allTargetsFound = assignTargets(targets);

      if (!allTargetsFound && registry.loaded.value) {
        await registry.ensureLoaded(true);
        allTargetsFound = assignTargets(targets);
      }

      if (!allTargetsFound) {
        errorMessage.value = messages.missing;
      }
    } catch {
      targets.forEach(({ target }) => {
        target.value = null;
      });
      errorMessage.value = messages.loadError;
    }
  }

  return {
    errorMessage,
    loadResources,
  };
}
