<template>
  <div v-if="shouldWaitForPlatformSettings" class="app-boot-shell" aria-hidden="true" />
  <ThemeProvider
    v-else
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
import { computed, watch } from "vue";

import { ThemeProvider } from "@monitor-platform/ui";
import { useAuthStore } from "@/store/auth";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";

const authStore = useAuthStore();
const platformSettingsStore = usePlatformSettingsStore();

watch(
  () => authStore.token,
  (token) => {
    if (token) {
      void platformSettingsStore.ensureLoaded();
    }
  },
  { immediate: true },
);

const themeConfig = computed(() => platformSettingsStore.theme);
const shouldWaitForPlatformSettings = computed(
  () => Boolean(authStore.token) && !platformSettingsStore.loaded,
);
</script>

<style scoped>
.app-boot-shell {
  min-height: 100vh;
  background:
    radial-gradient(circle at top, rgba(37, 99, 235, 0.08), transparent 34%),
    #f3f6fb;
}
</style>
