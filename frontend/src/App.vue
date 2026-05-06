<template>
  <div v-if="shouldWaitForPlatformSettings" class="app-boot-shell" aria-hidden="true" />
  <ThemeProvider
    v-else
    :initial-mode="resolvedTheme.mode"
    :initial-preset="resolvedTheme.preset"
    :initial-custom-hue="resolvedTheme.brand.hue"
    :initial-custom-saturation="resolvedTheme.brand.saturation"
    :allow-user-override="resolvedTheme.allow_user_override"
  >
    <router-view />
  </ThemeProvider>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";

import { ThemeProvider } from "@monitor-platform/ui";
import { fetchPublicTheme, type PublicTheme } from "@/api/system/public";
import { useAuthStore } from "@/store/auth";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";

const authStore = useAuthStore();
const platformSettingsStore = usePlatformSettingsStore();
const publicTheme = ref<PublicTheme | null>(null);

watch(
  () => authStore.token,
  (token) => {
    if (token) {
      void platformSettingsStore.ensureLoaded();
      return;
    }

    void loadPublicTheme();
  },
  { immediate: true },
);

const themeConfig = computed(() => platformSettingsStore.theme);
const resolvedTheme = computed(() => {
  if (authStore.token) {
    return themeConfig.value;
  }

  return publicTheme.value ?? themeConfig.value;
});
const shouldWaitForPlatformSettings = computed(
  () => Boolean(authStore.token) && !platformSettingsStore.loaded,
);

async function loadPublicTheme() {
  try {
    publicTheme.value = await fetchPublicTheme();
  } catch {
    publicTheme.value = null;
  }
}

onMounted(() => {
  if (!authStore.token) {
    void loadPublicTheme();
  }
});
</script>

<style scoped>
.app-boot-shell {
  min-height: 100vh;
  background:
    radial-gradient(circle at top, rgba(37, 99, 235, 0.08), transparent 34%),
    #f3f6fb;
}
</style>
