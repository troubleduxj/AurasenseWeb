<template>
  <main class="login-callback-shell">
    <section class="login-callback-card">
      <p class="login-callback-kicker">{{ t("login.callback.kicker") }}</p>
      <h1>{{ t("login.callback.title") }}</h1>
      <p>{{ message }}</p>
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";

import { resolveFirstAccessiblePath } from "@/features/system/access";
import { useAuthStore } from "@/store/auth";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const { t } = useI18n();

const message = computed(() => {
  if (typeof route.query.error === "string" && route.query.error) {
    return route.query.error;
  }
  return t("login.callback.loading");
});

function resolveRedirect(): string {
  const redirect = route.query.redirect;
  return typeof redirect === "string" && redirect.startsWith("/") ? redirect : resolveFirstAccessiblePath();
}

onMounted(async () => {
  const accessToken = route.query.access_token;
  if (typeof accessToken !== "string" || !accessToken) {
    await router.replace({
      path: "/login",
      query: typeof route.query.error === "string" && route.query.error ? { error: route.query.error } : {},
    });
    return;
  }

  try {
    await authStore.completeLogin(accessToken);
    await router.replace(resolveRedirect());
  } catch (error) {
    await router.replace({
      path: "/login",
      query: {
        error: error instanceof Error ? error.message : t("login.callback.failed"),
      },
    });
  }
});
</script>

<style scoped>
.login-callback-shell {
  display: grid;
  place-items: center;
  min-height: 100vh;
  padding: 24px;
  background:
    radial-gradient(circle at top, color-mix(in srgb, var(--color-action-primary-soft) 72%, white) 0%, transparent 28%),
    linear-gradient(180deg, color-mix(in srgb, var(--color-bg-page, #e6edf5) 84%, white) 0%, white 100%);
}

.login-callback-card {
  width: min(420px, 100%);
  padding: 32px;
  border: 1px solid color-mix(in srgb, var(--color-border-default) 82%, white);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 22px 48px rgba(11, 33, 52, 0.12);
}

.login-callback-kicker {
  margin: 0 0 10px;
  color: var(--color-action-primary);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.login-callback-card h1 {
  margin: 0;
  font-size: 28px;
}

.login-callback-card p {
  margin: 12px 0 0;
  color: var(--color-text-muted);
  line-height: 1.7;
}
</style>
