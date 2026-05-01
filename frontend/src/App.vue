<template>
  <ThemeProvider
    :initial-mode="themeConfig.mode"
    :initial-preset="themeConfig.preset"
    :initial-density="themeConfig.density"
    :initial-custom-hue="themeConfig.brand.hue"
    :initial-custom-saturation="themeConfig.brand.saturation"
    :allow-user-override="themeConfig.allow_user_override"
  >
    <router-view />
  </ThemeProvider>
</template>

<script setup lang="ts">
import { computed } from "vue";

import { ThemeProvider } from "@monitor-platform/ui";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";

const platformSettingsStore = usePlatformSettingsStore();

void platformSettingsStore.ensureLoaded();

const themeConfig = computed(() => platformSettingsStore.theme);
</script>
