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

import { fetchPublicBranding } from "@/api/system/public";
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

const localeOptions: Array<{ value: AppLocale; label: string }> = [
  { value: "zh-CN", label: "ZH" },
  { value: "en-US", label: "EN" },
];

const form = reactive({
  username: "admin",
  password: "Admin123!",
});

const submitting = ref(false);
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

onMounted(() => {
  void loadPublicBranding();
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
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(380px, 460px);
  gap: 28px;
  min-height: 100vh;
  padding: 42px;
  background:
    radial-gradient(circle at 16% 12%, rgba(72, 139, 208, 0.22), transparent 30%),
    radial-gradient(circle at 84% 86%, rgba(23, 50, 75, 0.16), transparent 28%),
    linear-gradient(135deg, #e8eff7 0%, #f6f9fc 54%, #dfe8f1 100%);
}

.login-brand-panel,
.login-card {
  border: 1px solid rgba(255, 255, 255, 0.72);
  border-radius: 30px;
  box-shadow: 0 26px 70px rgba(11, 33, 52, 0.12);
}

.login-brand-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  overflow: hidden;
  min-height: 620px;
  padding: 42px;
  color: #eef6ff;
  background:
    linear-gradient(135deg, rgba(23, 50, 75, 0.12) 0 25%, transparent 25% 50%, rgba(255, 255, 255, 0.05) 50% 75%, transparent 75%),
    radial-gradient(circle at 78% 18%, rgba(102, 178, 245, 0.34), transparent 25%),
    linear-gradient(145deg, #17324b 0%, #0e2235 74%);
  background-size: 32px 32px, auto, auto;
}

.login-brand-panel::before {
  position: absolute;
  inset: 38px;
  content: "";
  border: 1px solid rgba(236, 243, 250, 0.12);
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
  background: linear-gradient(160deg, #3c84cf 0%, #20496f 100%);
  box-shadow: 0 18px 40px rgba(3, 16, 28, 0.18);
  font-size: 25px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

.login-eyebrow,
.login-card-kicker {
  margin: 0 0 14px;
  color: #7eb7ef;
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
  color: rgba(238, 246, 255, 0.78);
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
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(8px);
}

.signal-card span {
  color: rgba(238, 246, 255, 0.58);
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
    radial-gradient(circle at top right, rgba(63, 129, 194, 0.12), transparent 34%),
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

.login-dev-hint {
  display: flex;
  justify-content: space-between;
  gap: 14px;
  align-items: center;
  margin-top: 18px;
  padding: 14px 16px;
  border: 1px solid rgba(47, 108, 174, 0.14);
  border-radius: 16px;
  background: rgba(47, 108, 174, 0.07);
  color: var(--color-text-muted);
  font-size: 13px;
}

.login-dev-hint strong {
  color: var(--color-primary-strong);
  font-family: Consolas, "Courier New", monospace;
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

