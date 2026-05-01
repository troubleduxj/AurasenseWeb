/**
 * useTheme – Vue Composable
 *
 * 提供响应式的主题状态管理，支持：
 * - 预设切换
 * - 模式切换（light/dark/auto）
 * - 系统暗色模式监听
 * - localStorage 持久化
 * - 双变体主题（同一预设支持 light/dark 独立覆盖）
 * - 品牌参数（色相/饱和度）动态覆盖
 * - 受控预览与提交
 */

import { computed, ref, watch, type Ref, type ComputedRef } from "vue";
import type { ThemePresetName, ThemeMode, UserThemePreference, DensityMode } from "./types";
import { applyPreview, applyTheme, createCustomPreset, removePreview } from "./themeEngine";
import { getPreset, normalizePresetName } from "./presets/index";

const STORAGE_KEY = "monitor-platform-theme-preference";

export interface UseThemeOptions {
  initialMode?: ThemeMode;
  initialPreset?: ThemePresetName;
  initialDensity?: DensityMode;
  initialCustomHue?: number;
  initialCustomSaturation?: number;
  allowUserOverride?: boolean;
  /** 是否跳过 immediate apply（由外部控制首次应用时机） */
  deferApply?: boolean;
}

export interface UseThemeReturn {
  /** 当前模式 */
  mode: Ref<ThemeMode>;
  /** 当前预设名 */
  preset: Ref<ThemePresetName>;
  /** 密度模式 */
  density: Ref<DensityMode>;
  /** 自定义主色色相 */
  customHue: Ref<number | null>;
  /** 自定义主色饱和度 */
  customSaturation: Ref<number | null>;
  /** 是否允许用户覆盖平台主题 */
  allowUserOverride: Ref<boolean>;
  /** 是否为暗色（解析 auto 后的实际状态） */
  isDark: ComputedRef<boolean>;
  /** 设置模式 */
  setMode: (mode: ThemeMode) => void;
  /** 设置预设 */
  setPreset: (name: ThemePresetName) => void;
  /** 设置密度 */
  setDensity: (density: DensityMode) => void;
  /** 设置品牌参数 */
  setBrand: (brand: { hue?: number | null; saturation?: number | null }) => void;
  /** 设置用户覆盖权限 */
  setAllowUserOverride: (allowed: boolean) => void;
  /** 同时设置模式、预设和密度 */
  setPreference: (pref: Partial<UserThemePreference>) => void;
  /** 从 localStorage 恢复 */
  restorePreference: () => void;
  /** 预览主题 */
  previewTheme: (pref?: Partial<UserThemePreference>) => void;
  /** 清除预览 */
  clearPreview: () => void;
  /** 提交并应用主题 */
  commitTheme: (pref?: Partial<UserThemePreference>) => void;
  /** 显式初始化（应用当前主题并持久化） */
  initialize: () => void;
}

/** 读取系统暗色模式偏好 */
function getSystemDark(): boolean {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") return false;
  return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

/** 保存到 localStorage */
function savePreference(pref: UserThemePreference): void {
  if (typeof localStorage === "undefined") return;
  localStorage.setItem(STORAGE_KEY, JSON.stringify(pref));
}

/** 从 localStorage 读取 */
function loadPreference(): UserThemePreference | null {
  if (typeof localStorage === "undefined") return null;
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as UserThemePreference;
  } catch {
    return null;
  }
}

function getPresetDefaults(name: ThemePresetName): { hue: number; saturation: number } {
  const preset = getPreset(normalizePresetName(String(name)));

  return {
    hue: preset?.light.baseHue ?? 215,
    saturation: preset?.light.saturationScale ?? 0.85,
  };
}

/** 初始化 composable */
export function useTheme(options?: UseThemeOptions): UseThemeReturn {
  const stored = !options?.deferApply ? loadPreference() : null;

  const initialPreset = options?.initialPreset ?? stored?.preset ?? "industrial-blue";
  const presetDefaults = getPresetDefaults(initialPreset);

  const mode = ref<ThemeMode>(
    options?.initialMode ?? stored?.mode ?? "auto",
  );
  const preset = ref<ThemePresetName>(
    normalizePresetName(String(initialPreset)),
  );
  const density = ref<DensityMode>(
    options?.initialDensity ?? stored?.density ?? "default",
  );
  const customHue = ref<number | null>(
    options?.initialCustomHue ?? stored?.customHue ?? null,
  );
  const customSaturation = ref<number | null>(
    options?.initialCustomSaturation ?? stored?.customSaturation ?? null,
  );
  const allowUserOverride = ref<boolean>(options?.allowUserOverride ?? true);
  const previewActive = ref(false);
  const previewPreference = ref<Partial<UserThemePreference> | null>(null);

  /** 解析 auto 后的实际暗色状态 */
  const isDark = computed<boolean>(() => {
    if (mode.value === "dark") return true;
    if (mode.value === "light") return false;
    return getSystemDark();
  });

  const effectiveBrand = computed(() => {
    const defaults = getPresetDefaults(preset.value);

    return {
      hue: customHue.value ?? defaults.hue,
      saturation: customSaturation.value ?? defaults.saturation,
    };
  });

  const activePreset = computed(() => {
    const presetDef = getPreset(preset.value);
    if (!presetDef) return null;

    return createCustomPreset(presetDef, {
      baseHue: effectiveBrand.value.hue,
      saturationScale: effectiveBrand.value.saturation,
      name: presetDef.name,
    });
  });

  function buildStoredPreference(): UserThemePreference {
    return {
      mode: mode.value,
      preset: preset.value,
      density: density.value,
      customHue: customHue.value ?? undefined,
      customSaturation: customSaturation.value ?? undefined,
    };
  }

  /** 应用主题 */
  function applyCurrentTheme() {
    if (activePreset.value) {
      // 双变体 + 密度：同一预设根据 isDark 和 density 传入不同覆盖
      applyTheme(activePreset.value, isDark.value, density.value);
    }
  }

  function clearPreview() {
    if (!previewActive.value) return;
    removePreview();
    previewPreference.value = null;
    previewActive.value = false;
  }

  function setMode(next: ThemeMode) {
    mode.value = next;
  }

  function setPreset(next: ThemePresetName) {
    preset.value = normalizePresetName(String(next));
  }

  function setDensity(next: DensityMode) {
    density.value = next;
  }

  function setBrand(brand: { hue?: number | null; saturation?: number | null }) {
    if (brand.hue !== undefined) {
      customHue.value = brand.hue;
    }
    if (brand.saturation !== undefined) {
      customSaturation.value = brand.saturation;
    }
  }

  function setAllowUserOverride(allowed: boolean) {
    allowUserOverride.value = allowed;
  }

  function setPreference(pref: Partial<UserThemePreference>) {
    if (pref.mode !== undefined) mode.value = pref.mode;
    if (pref.preset !== undefined) preset.value = normalizePresetName(String(pref.preset));
    if (pref.density !== undefined) density.value = pref.density;
    if (pref.customHue !== undefined) customHue.value = pref.customHue ?? null;
    if (pref.customSaturation !== undefined) customSaturation.value = pref.customSaturation ?? null;
  }

  function restorePreference() {
    if (!allowUserOverride.value) {
      return;
    }

    const stored = loadPreference();
    if (stored) {
      mode.value = stored.mode;
      preset.value = normalizePresetName(String(stored.preset));
      if (stored.density) density.value = stored.density;
      if (stored.customHue !== undefined) customHue.value = stored.customHue ?? null;
      if (stored.customSaturation !== undefined) customSaturation.value = stored.customSaturation ?? null;
    }
  }

  function previewTheme(pref?: Partial<UserThemePreference>) {
    if (pref) {
      previewPreference.value = pref;
    }

    const basePresetName = previewPreference.value?.preset ?? preset.value;
    const normalizedPresetName = normalizePresetName(String(basePresetName));
    const basePreset = getPreset(normalizedPresetName);
    if (!basePreset) return;

    const defaults = getPresetDefaults(normalizedPresetName);
    const previewPreset = createCustomPreset(basePreset, {
      baseHue: previewPreference.value?.customHue ?? customHue.value ?? defaults.hue,
      saturationScale: previewPreference.value?.customSaturation ?? customSaturation.value ?? defaults.saturation,
      name: basePreset.name,
    });
    const previewMode = previewPreference.value?.mode ?? mode.value;
    const previewDensity = previewPreference.value?.density ?? density.value;
    const previewIsDark =
      previewMode === "dark" || (previewMode === "auto" && getSystemDark());

    applyPreview(previewPreset, previewIsDark, previewDensity);
    previewActive.value = true;
  }

  function commitTheme(pref?: Partial<UserThemePreference>) {
    clearPreview();
    if (pref) {
      setPreference(pref);
    }
    applyCurrentTheme();

    if (allowUserOverride.value) {
      savePreference(buildStoredPreference());
    }
  }

  /** 显式初始化（应用当前主题并持久化） */
  function initialize() {
    applyCurrentTheme();
    if (allowUserOverride.value) {
      savePreference(buildStoredPreference());
    }
  }

  // 监听变化，自动应用 + 持久化（去掉 immediate，由外部显式控制首次应用）
  watch(
    [mode, preset, density, customHue, customSaturation],
    () => {
      applyCurrentTheme();
      if (!previewActive.value && allowUserOverride.value) {
        savePreference(buildStoredPreference());
      }
    },
    // 注意：不设置 immediate
  );

  // 监听系统暗色模式变化（仅在 auto 模式下生效）
  if (typeof window !== "undefined" && typeof window.matchMedia === "function") {
    const mediaQuery = window.matchMedia("(prefers-color-scheme: dark)");
    mediaQuery.addEventListener("change", () => {
      if (mode.value === "auto") {
        applyCurrentTheme();
      }
    });
  }

  return {
    mode,
    preset,
    density,
    customHue,
    customSaturation,
    allowUserOverride,
    isDark,
    setMode,
    setPreset,
    setDensity,
    setBrand,
    setAllowUserOverride,
    setPreference,
    restorePreference,
    previewTheme,
    clearPreview,
    commitTheme,
    initialize,
  };
}
