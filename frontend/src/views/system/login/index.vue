<template>
  <main class="login-shell">
    <section class="login-brand-panel">
      <div class="brand-mark-large">{{ resolvedLogoText }}</div>
      <p class="login-eyebrow">{{ t("login.eyebrow") }}</p>
      <h1>{{ resolvedSystemTitle }}</h1>
      <p class="login-lead">{{ resolvedSystemSubtitle || t("login.lead") }}</p>

      <div class="signal-grid" :aria-label="t('login.title')">
        <div class="signal-card">
          <span>{{ t("login.signals.realtime.label") }}</span>
          <strong>{{ t("login.signals.realtime.value") }}</strong>
        </div>
        <div class="signal-card">
          <span>{{ t("login.signals.alarms.label") }}</span>
          <strong>{{ t("login.signals.alarms.value") }}</strong>
        </div>
        <div class="signal-card">
          <span>{{ t("login.signals.system.label") }}</span>
          <strong>{{ t("login.signals.system.value") }}</strong>
        </div>
      </div>
    </section>

    <section class="login-card" aria-labelledby="login-title">
      <div class="login-card-header">
        <div class="login-card-headline">
          <span class="login-card-kicker">{{ t("login.cardKicker") }}</span>
          <h2 id="login-title">{{ t("login.cardTitle") }}</h2>
          <p>{{ t("login.cardDescription") }}</p>
        </div>

        <div class="locale-switch" :aria-label="t('common.language')">
          <button
            v-for="option in localeOptions"
            :key="option.value"
            class="locale-switch-option"
            :class="{ 'locale-switch-option-active': locale === option.value }"
            type="button"
            @click="handleLocaleChange(option.value)"
          >
            {{ option.label }}
          </button>
        </div>
      </div>

      <form class="login-form" @submit.prevent="handleSubmit">
        <label class="form-field">
          <span class="form-label">{{ t("login.usernameLabel") }}</span>
          <input
            v-model.trim="form.username"
            class="form-input"
            autocomplete="username"
            :placeholder="t('login.usernamePlaceholder')"
            type="text"
          />
        </label>

        <label class="form-field">
          <span class="form-label">{{ t("login.passwordLabel") }}</span>
          <input
            v-model="form.password"
            class="form-input"
            autocomplete="current-password"
            :placeholder="t('login.passwordPlaceholder')"
            type="password"
          />
        </label>

        <div v-if="sessionNotice" class="state-banner state-banner-warning">
          {{ sessionNotice }}
        </div>

        <div v-if="errorMessage" class="state-banner state-banner-error">
          {{ errorMessage }}
        </div>

        <button class="primary-button login-submit" :disabled="submitting" type="submit">
          {{ submitting ? t("login.submitLoading") : t("login.submitIdle") }}
        </button>

        <button
          v-if="ssoProvider?.enabled"
          class="secondary-button login-sso-submit"
          :disabled="submitting || ssoSubmitting"
          type="button"
          @click="handleSsoSubmit"
        >
          {{ ssoSubmitting ? t("login.ssoLoading") : t("login.ssoIdle", { provider: ssoProvider.display_name }) }}
        </button>
      </form>

      <div class="login-dev-hint">
        <span>{{ t("login.devHintLabel") }}</span>
        <strong>admin / Admin123!</strong>
      </div>
    </section>
  </main>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useRoute, useRouter } from "vue-router";

import { fetchPublicBranding, fetchPublicSso, type PublicSsoProvider } from "@/api/system/public";
import { resolveFirstAccessiblePath } from "@/features/system/access";
import { setLocale, type AppLocale } from "@/i18n";
import { useAuthStore } from "@/store/auth";

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const { t, locale } = useI18n();
const publicSystemTitle = ref("");
const publicSystemSubtitle = ref("");
const publicLogoText = ref("");
const ssoProvider = ref<PublicSsoProvider | null>(null);

const localeOptions: Array<{ value: AppLocale; label: string }> = [
  { value: "zh-CN", label: "ZH" },
  { value: "en-US", label: "EN" },
];

const form = reactive({
  username: "admin",
  password: "Admin123!",
});

const submitting = ref(false);
const ssoSubmitting = ref(false);
const errorMessage = ref("");
const sessionNotice = ref(resolveSessionNotice());
const resolvedSystemTitle = computed(() => publicSystemTitle.value || t("brand.appName"));
const resolvedSystemSubtitle = computed(() => publicSystemSubtitle.value || "");
const resolvedLogoText = computed(() => publicLogoText.value || "ASW");

function resolveRedirect(): string {
  const redirect = route.query.redirect;
  return typeof redirect === "string" && redirect.startsWith("/")
    ? redirect
    : resolveFirstAccessiblePath();
}

function resolveSessionNotice(): string {
  if (typeof route.query.error === "string" && route.query.error) {
    return route.query.error;
  }
  if (route.query.reason === "session_revoked") {
    return t("login.reason.sessionRevoked");
  }
  if (route.query.reason === "auth_invalid") {
    return t("login.reason.authInvalid");
  }
  return "";
}

function handleLocaleChange(nextLocale: AppLocale) {
  setLocale(nextLocale);
  sessionNotice.value = resolveSessionNotice();
}

async function loadPublicBranding() {
  try {
    const branding = await fetchPublicBranding();
    publicSystemTitle.value = branding.system_title.trim();
    publicSystemSubtitle.value = branding.system_subtitle?.trim() || "";
    publicLogoText.value = branding.logo_text?.trim() || "";
  } catch {
    publicSystemTitle.value = "";
    publicSystemSubtitle.value = "";
    publicLogoText.value = "";
  }
}

async function loadPublicSso() {
  try {
    ssoProvider.value = await fetchPublicSso();
  } catch {
    ssoProvider.value = null;
  }
}

async function handleSubmit() {
  errorMessage.value = "";
  sessionNotice.value = "";

  if (!form.username || !form.password) {
    errorMessage.value = t("login.error.required");
    return;
  }

  submitting.value = true;
  try {
    await authStore.login({
      username: form.username,
      password: form.password,
    });
    await router.replace(resolveRedirect());
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("login.error.fallback");
  } finally {
    submitting.value = false;
  }
}

function handleSsoSubmit() {
  if (!ssoProvider.value?.enabled) {
    return;
  }

  errorMessage.value = "";
  sessionNotice.value = "";
  ssoSubmitting.value = true;
  const search = new URLSearchParams({ redirect: resolveRedirect() });
  window.location.assign(`${ssoProvider.value.start_path}?${search.toString()}`);
}

onMounted(() => {
  void loadPublicBranding();
  void loadPublicSso();
});

watch(
  resolvedSystemTitle,
  (value) => {
    document.title = value;
  },
  { immediate: true },
);
</script>

<style scoped>
.login-shell {
  --login-brand-panel-text: var(--color-text-inverse, #eef6ff);
  --login-brand-panel-border: rgba(255, 255, 255, 0.72);
  --login-brand-panel-shadow: 0 26px 70px rgba(11, 33, 52, 0.12);
  --login-brand-panel-frame-border: rgba(236, 243, 250, 0.12);
  --login-brand-mark-bg: linear-gradient(160deg, var(--color-action-primary) 0%, var(--color-action-primary-strong) 100%);
  --login-brand-mark-shadow: 0 18px 40px rgba(3, 16, 28, 0.18);
  --login-brand-lead-color: color-mix(in srgb, var(--color-text-inverse, #eef6ff) 78%, transparent);
  --login-brand-signal-bg: rgba(255, 255, 255, 0.06);
  --login-brand-signal-border: rgba(255, 255, 255, 0.12);
  --login-brand-signal-text: rgba(238, 246, 255, 0.58);
  --login-brand-panel-bg:
    linear-gradient(
      135deg,
      rgba(23, 50, 75, 0.12) 0 25%,
      transparent 25% 50%,
      rgba(255, 255, 255, 0.05) 50% 75%,
      transparent 75%
    ),
    radial-gradient(
      circle at 78% 18%,
      color-mix(in srgb, var(--color-action-primary) 44%, white) 0%,
      transparent 25%
    ),
    linear-gradient(
      145deg,
      color-mix(in srgb, var(--color-action-primary-strong) 28%, var(--color-bg-surface-inverse, #0e2235)) 0%,
      var(--color-bg-surface-inverse, #0e2235) 74%
    );
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(380px, 460px);
  gap: 28px;
  min-height: 100vh;
  padding: 42px;
  background:
    radial-gradient(
      circle at 16% 12%,
      color-mix(in srgb, var(--color-action-primary-soft) 88%, white) 0%,
      transparent 30%
    ),
    radial-gradient(circle at 84% 86%, rgba(23, 50, 75, 0.16), transparent 28%),
    linear-gradient(
      135deg,
      color-mix(in srgb, var(--color-bg-page, #e6edf5) 72%, white) 0%,
      color-mix(in srgb, var(--color-bg-page-muted, #f3f6fa) 86%, white) 54%,
      color-mix(in srgb, var(--color-bg-page, #e6edf5) 86%, white) 100%
    );
}

.login-brand-panel,
.login-card {
  border: 1px solid var(--login-brand-panel-border);
  border-radius: 30px;
  box-shadow: var(--login-brand-panel-shadow);
}

.login-brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  overflow: hidden;
  min-height: 620px;
  padding: 42px;
  color: var(--login-brand-panel-text);
  background: var(--login-brand-panel-bg);
  background-size: 32px 32px, auto, auto;
}

.login-brand-panel::before {
  position: absolute;
  inset: 38px;
  content: "";
  border: 1px solid var(--login-brand-panel-frame-border);
  border-radius: 26px;
  pointer-events: none;
}

.brand-mark-large {
  position: absolute;
  top: 42px;
  left: 42px;
  display: grid;
  place-items: center;
  width: 76px;
  height: 76px;
  border-radius: 24px;
  background: var(--login-brand-mark-bg);
  box-shadow: var(--login-brand-mark-shadow);
  font-size: 25px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

.login-eyebrow,
.login-card-kicker {
  margin: 0 0 14px;
  color: color-mix(in srgb, var(--color-action-primary) 52%, white);
  font-size: 12px;
  font-weight: 800;
  letter-spacing: 0.16em;
  text-transform: uppercase;
}

.login-brand-panel h1 {
  max-width: 620px;
  margin: 0;
  font-size: clamp(44px, 6vw, 78px);
  line-height: 0.98;
  letter-spacing: -0.06em;
}

.login-lead {
  max-width: 620px;
  margin: 22px 0 0;
  color: var(--login-brand-lead-color);
  font-size: 16px;
  line-height: 1.8;
}

.signal-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  margin-top: 34px;
}

.signal-card {
  display: grid;
  gap: 6px;
  padding: 18px;
  border: 1px solid var(--login-brand-signal-border);
  border-radius: 20px;
  background: var(--login-brand-signal-bg);
  backdrop-filter: blur(8px);
}

.signal-card span {
  color: var(--login-brand-signal-text);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.signal-card strong {
  font-size: 18px;
}

.login-card {
  align-self: center;
  padding: 34px;
  background:
    radial-gradient(
      circle at top right,
      color-mix(in srgb, var(--color-action-primary-soft) 76%, white) 0%,
      transparent 34%
    ),
    rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(18px);
}

.login-card-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: flex-start;
}

.login-card-headline {
  min-width: 0;
}

.login-card-header h2 {
  margin: 0;
  font-size: 32px;
  letter-spacing: -0.03em;
}

.login-card-header p {
  margin: 10px 0 0;
  color: var(--color-text-muted);
  font-size: 14px;
}

.login-form {
  display: grid;
  gap: 18px;
  margin-top: 30px;
}

.login-submit {
  width: 100%;
  min-height: 44px;
  margin-top: 2px;
}

.login-sso-submit {
  width: 100%;
  min-height: 44px;
}

.login-dev-hint {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: center;
  margin-top: 18px;
  padding: 14px 16px;
  border: 1px solid color-mix(in srgb, var(--color-action-primary) 16%, transparent);
  border-radius: 16px;
  background: color-mix(in srgb, var(--color-action-primary-soft) 52%, white);
  color: var(--color-text-muted);
  font-size: 13px;
}

.login-dev-hint strong {
  color: var(--color-primary-strong);
  font-family: Consolas, "Courier New", monospace;
}

:global(html[data-theme="fresh"] .login-shell) {
  --login-brand-panel-text: #24324d;
  --login-brand-panel-border: rgba(255, 255, 255, 0.82);
  --login-brand-panel-shadow: 0 20px 52px rgba(99, 102, 241, 0.10);
  --login-brand-panel-frame-border: rgba(99, 102, 241, 0.10);
  --login-brand-mark-bg: linear-gradient(160deg, #8b92ff 0%, #6366f1 100%);
  --login-brand-mark-shadow: 0 14px 28px rgba(99, 102, 241, 0.16);
  --login-brand-lead-color: rgba(71, 85, 105, 0.9);
  --login-brand-signal-bg: rgba(255, 255, 255, 0.52);
  --login-brand-signal-border: rgba(129, 140, 248, 0.12);
  --login-brand-signal-text: rgba(99, 102, 241, 0.72);
  --login-brand-panel-bg:
    radial-gradient(circle at 18% 18%, rgba(199, 210, 254, 0.72) 0%, transparent 30%),
    radial-gradient(circle at 84% 18%, rgba(224, 231, 255, 0.92) 0%, transparent 34%),
    linear-gradient(140deg, rgba(255, 255, 255, 0.96) 0%, rgba(243, 246, 255, 0.94) 52%, rgba(237, 242, 255, 0.98) 100%);
}

:global(html[data-theme="fresh"] .login-brand-panel) {
  backdrop-filter: blur(10px);
}

:global(html[data-theme="fresh"] .login-brand-panel::after) {
  position: absolute;
  inset: auto -8% 16% auto;
  width: 42%;
  aspect-ratio: 1;
  content: "";
  border-radius: 50%;
  background: radial-gradient(circle, rgba(129, 140, 248, 0.18) 0%, rgba(129, 140, 248, 0) 72%);
  pointer-events: none;
}

:global(html[data-theme="fresh"] .signal-card strong) {
  color: #334155;
}

@media (max-width: 980px) {
  .login-shell {
    grid-template-columns: 1fr;
    padding: 22px;
  }

  .login-brand-panel {
    min-height: 420px;
  }

  .login-card-header {
    flex-direction: column;
  }
}

@media (max-width: 680px) {
  .login-shell {
    padding: 14px;
  }

  .login-brand-panel,
  .login-card {
    padding: 24px;
    border-radius: 24px;
  }

  .brand-mark-large {
    position: static;
    margin-bottom: 90px;
  }

  .signal-grid {
    grid-template-columns: 1fr;
  }

  .login-dev-hint {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>

