import { ref } from "vue";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceMetadata } from "@/features/admin/useAdminResourceMetadata";

const registryState = {
  resources: [] as AdminResourceMeta[][],
  loaded: ref(true),
  ensureLoaded: vi.fn<(force?: boolean) => Promise<AdminResourceMeta[]>>(),
};

vi.mock("@/features/admin/useAdminResourceRegistry", () => ({
  useAdminResourceRegistry: () => ({
    loaded: registryState.loaded,
    ensureLoaded: registryState.ensureLoaded,
    findByModel: (model: string) => registryState.resources[0]?.find((resource) => resource.model === model),
  }),
}));

function resource(model: string): AdminResourceMeta {
  return {
    name: model,
    model,
    label: model,
    group: "system",
    icon: null,
    path: model,
    base_path: `/api/v1/auto/${model}`,
    description: null,
    fields: [],
    list_fields: [],
    detail_fields: [],
    form_fields: [],
    filter_fields: [],
    search_fields: [],
    sort_fields: [],
    readonly_fields: [],
    permissions: [],
    default_sort: "id",
    page_size: 20,
    page_size_options: [10, 20, 50, 100],
    permission_codes: {},
    capabilities: {
      create: false,
      update: false,
      delete: false,
      detail: true,
      importable: false,
      exportable: false,
      bulk_actions: false,
    },
    actions: [],
    bulk_actions: [],
  };
}

describe("useAdminResourceMetadata", () => {
  beforeEach(() => {
    registryState.resources = [];
    registryState.loaded.value = true;
    registryState.ensureLoaded.mockReset();
    registryState.ensureLoaded.mockImplementation(async (force = false) => {
      if (force && registryState.resources.length > 1) {
        registryState.resources.shift();
      }
      return registryState.resources[0] ?? [];
    });
  });

  it("refreshes the registry once before showing compatibility mode", async () => {
    registryState.resources = [
      [resource("DeviceType")],
      [resource("DeviceType"), resource("SystemUser")],
    ];

    const target = ref<AdminResourceMeta | null>(null);
    const metadata = useAdminResourceMetadata();

    await metadata.loadResources([{ model: "SystemUser", target }], {
      missing: "missing",
      loadError: "load error",
    });

    expect(registryState.ensureLoaded).toHaveBeenCalledTimes(2);
    expect(registryState.ensureLoaded).toHaveBeenLastCalledWith(true);
    expect(target.value?.model).toBe("SystemUser");
    expect(metadata.errorMessage.value).toBe("");
  });
});
