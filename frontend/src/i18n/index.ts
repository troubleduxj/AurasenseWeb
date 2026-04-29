import { createI18n } from "vue-i18n";

import enUS from "./messages/en-US";
import zhCN from "./messages/zh-CN";

export const LOCALE_STORAGE_KEY = "monitor-locale";
export const SUPPORTED_LOCALES = ["zh-CN", "en-US"] as const;

export type AppLocale = (typeof SUPPORTED_LOCALES)[number];

const messages = {
  "zh-CN": zhCN,
  "en-US": enUS,
};

function normalizeLocale(locale?: string | null): AppLocale {
  if (!locale) {
    return "zh-CN";
  }

  return locale.toLowerCase().startsWith("zh") ? "zh-CN" : "en-US";
}

export function resolveInitialLocale(): AppLocale {
  if (typeof window === "undefined") {
    return "zh-CN";
  }

  const stored = window.localStorage.getItem(LOCALE_STORAGE_KEY);
  if (stored && SUPPORTED_LOCALES.includes(stored as AppLocale)) {
    return stored as AppLocale;
  }

  return normalizeLocale(window.navigator.language);
}

export const i18n = createI18n({
  legacy: false,
  locale: resolveInitialLocale(),
  fallbackLocale: "zh-CN",
  messages,
});

export function setLocale(locale: AppLocale) {
  i18n.global.locale.value = locale;
  if (typeof window !== "undefined") {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, locale);
    document.documentElement.lang = locale;
  }
}

export function syncDocumentLocale() {
  if (typeof document !== "undefined") {
    document.documentElement.lang = i18n.global.locale.value;
  }
}

export default i18n;
