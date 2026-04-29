import { defineStore } from "pinia";

import { usePlatformSettingsStore } from "@/store/system/platformSettings";

interface BrandingState {
  systemTitle: string;
  loaded: boolean;
  loading: boolean;
}

export const useBrandingStore = defineStore("systemBranding", {
  state: (): BrandingState => ({
    systemTitle: "",
    loaded: false,
    loading: false,
  }),

  actions: {
    async ensureLoaded() {
      if (this.loaded || this.loading) {
        return;
      }

      await this.loadSystemTitle();
    },

    async loadSystemTitle() {
      this.loading = true;

      try {
        const platformSettingsStore = usePlatformSettingsStore();
        await platformSettingsStore.loadSettings();
        this.systemTitle = platformSettingsStore.systemTitle;
        this.loaded = true;
      } catch {
        this.systemTitle = "";
        this.loaded = true;
      } finally {
        this.loading = false;
      }
    },
  },
});
