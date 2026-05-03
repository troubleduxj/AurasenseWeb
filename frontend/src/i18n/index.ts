import { createI18n } from "vue-i18n";

import enUS from "./messages/en-US";
import zhCN from "./messages/zh-CN";

export const LOCALE_STORAGE_KEY = "monitor-locale";
export const SUPPORTED_LOCALES = ["zh-CN", "en-US"] as const;

export type AppLocale = (typeof SUPPORTED_LOCALES)[number];

export interface LocaleMessageTree {
  [key: string]: string | number | boolean | LocaleMessageTree;
}

export type FeatureLocaleModuleMap = Record<string, { default?: LocaleMessageTree }>;

const baseMessages: Record<AppLocale, LocaleMessageTree> = {
  "zh-CN": zhCN,
  "en-US": enUS,
};

const featureLocaleModules = import.meta.glob<{ default: LocaleMessageTree }>(
  "../features/**/locales/*.ts",
  { eager: true },
);

function isPlainObject(value: unknown): value is LocaleMessageTree {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

export function mergeLocaleTree(
  base: LocaleMessageTree,
  extension: LocaleMessageTree,
): LocaleMessageTree {
  const result: LocaleMessageTree = { ...base };

  for (const [key, value] of Object.entries(extension)) {
    const existing = result[key];
    if (isPlainObject(existing) && isPlainObject(value)) {
      result[key] = mergeLocaleTree(existing, value);
      continue;
    }
    result[key] = value;
  }

  return result;
}

export function buildMessagesFromModules(
  localeModules: FeatureLocaleModuleMap,
  base: Record<AppLocale, LocaleMessageTree> = baseMessages,
): Record<AppLocale, LocaleMessageTree> {
  const merged = {
    "zh-CN": { ...base["zh-CN"] },
    "en-US": { ...base["en-US"] },
  } satisfies Record<AppLocale, LocaleMessageTree>;

  for (const [modulePath, moduleValue] of Object.entries(localeModules)) {
    const match = modulePath.match(/\/locales\/(zh-CN|en-US)\.ts$/);
    const locale = match?.[1] as AppLocale | undefined;
    const payload = moduleValue?.default;

    if (!locale || !isPlainObject(payload)) {
      continue;
    }

    merged[locale] = mergeLocaleTree(merged[locale], payload);
  }

  return merged;
}

const messages = buildMessagesFromModules(featureLocaleModules);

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
} as any);

export function setLocale(locale: AppLocale) {
  (i18n.global.locale as unknown as { value: AppLocale }).value = locale;
  if (typeof window !== "undefined") {
    window.localStorage.setItem(LOCALE_STORAGE_KEY, locale);
    document.documentElement.lang = locale;
  }
}

export function syncDocumentLocale() {
  if (typeof document !== "undefined") {
    document.documentElement.lang = (
      i18n.global.locale as unknown as { value: AppLocale }
    ).value;
  }
}

export default i18n;
