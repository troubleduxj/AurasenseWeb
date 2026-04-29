/**
 * useTheme – Vue Composable
 *
 * 提供响应式的主题状态管理，支持：
 * - 预设切换
 * - 模式切换（light/dark/auto）
 * - 系统暗色模式监听
 * - localStorage 持久化
 */

import { computed, ref, watch, type Ref, type ComputedRef } from "vue";
import type { ThemePresetName, ThemeMode, UserThemePreference } from "./types";
import { applyTheme } from "./themeEngine";
import { getPreset } from "./presets/index";

const STORAGE_KEY = "monitor-platform-theme-preference";

export interface UseThemeReturn {
  /** 当前模式 */
  mode: Ref<ThemeMode>;
  /** 当前预设名 */
  preset: Ref<ThemePresetName>;
  /** 是否为暗色（解析 auto 后的实际状态） */
  isDark: ComputedRef<boolean>;
  /** 设置模式 */
  setMode: (mode: ThemeMode) => void;
  /** 设置预设 */
  setPreset: (name: ThemePresetName) => void;
  /** 同时设置模式和预设 */
  setPreference: (pref: Partial<UserThemePreference>) => void;
  /** 从 localStorage 恢复 */
  restorePreference: () => void;
}

/** 读取系统暗色模式偏好 */
function getSystemDark(): boolean {
  if (typeof window === "undefined") return false;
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

/** 初始化 composable */
export function useTheme(): UseThemeReturn {
  const stored = loadPreference();

  const mode = ref<ThemeMode>(stored?.mode ?? "auto");
  const preset = ref<ThemePresetName>(stored?.preset ?? "industrial-blue");

  /** 解析 auto 后的实际暗色状态 */
  const isDark = computed<boolean>(() => {
    if (mode.value === "dark") return true;
    if (mode.value === "light") return false;
    return getSystemDark();
  });

  /** 当前实际生效的预设（暗色模式下自动切换为 dark 预设） */
  const effectivePreset = computed<ThemePresetName>(() => {
    if (isDark.value && preset.value === "industrial-blue") {
      return "dark";
    }
    return preset.value;
  });

  /** 应用主题 */
  function applyCurrentTheme() {
    const presetDef = getPreset(effectivePreset.value);
    if (presetDef) {
      applyTheme(presetDef);
    }
  }

  function setMode(next: ThemeMode) {
    mode.value = next;
  }

  function setPreset(next: ThemePresetName) {
    preset.value = next;
  }

  function setPreference(pref: Partial<UserThemePreference>) {
    if (pref.mode !== undefined) mode.value = pref.mode;
    if (pref.preset !== undefined) preset.value = pref.preset;
  }

  function restorePreference() {
    const stored = loadPreference();
    if (stored) {
      mode.value = stored.mode;
      preset.value = stored.preset;
    }
  }

  // 监听变化，自动应用 + 持久化
  watch(
    [mode, preset],
    () => {
      applyCurrentTheme();
      savePreference({ mode: mode.value, preset: preset.value });
    },
    { immediate: true },
  );

  // 监听系统暗色模式变化（仅在 auto 模式下生效）
  if (typeof window !== "undefined") {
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
    isDark,
    setMode,
    setPreset,
    setPreference,
    restorePreference,
  };
}
