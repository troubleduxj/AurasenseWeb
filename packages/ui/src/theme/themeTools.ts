import type { DensityMode, ThemeMode, ThemePreset, ThemePresetName, ThemeTokens } from "./types";
import { createCustomPreset, exportThemeConfig, generateTokens, importThemeConfig } from "./themeEngine";
import { getPreset, normalizePresetName } from "./presets";

export interface ThemeDraft {
  preset: ThemePresetName;
  mode: ThemeMode;
  density?: DensityMode;
  customHue?: number | null;
  customSaturation?: number | null;
}

export interface ImportedThemeDraft {
  preset: ThemePresetName;
  mode?: ThemeMode;
  customHue: number;
  customSaturation: number;
}

const DEFAULT_PRESET_NAME = "industrial-blue";
const DEFAULT_DENSITY: DensityMode = "default";

export function resolveThemePreset(
  presetName: ThemePresetName,
  options?: {
    customHue?: number | null;
    customSaturation?: number | null;
    resolvedName?: ThemePresetName;
    fallbackPresetName?: ThemePresetName;
  },
): ThemePreset {
  const normalizedPresetName = normalizePresetName(String(presetName));
  const fallbackPresetName = options?.fallbackPresetName ?? DEFAULT_PRESET_NAME;
  const basePreset = getPreset(normalizedPresetName) ?? getPreset(fallbackPresetName);

  if (!basePreset) {
    throw new Error(`Theme preset '${String(presetName)}' is not registered`);
  }

  return createCustomPreset(basePreset, {
    baseHue: options?.customHue ?? basePreset.light.baseHue,
    saturationScale: options?.customSaturation ?? basePreset.light.saturationScale,
    name: options?.resolvedName ?? normalizedPresetName,
  });
}

export function resolveThemeTokens(
  draft: ThemeDraft,
  options?: {
    systemIsDark?: boolean;
  },
): ThemeTokens {
  const preset = resolveThemePreset(draft.preset, {
    customHue: draft.customHue,
    customSaturation: draft.customSaturation,
  });
  const isDark = draft.mode === "dark" || (draft.mode === "auto" && (options?.systemIsDark ?? false));

  return generateTokens(preset, isDark, draft.density ?? DEFAULT_DENSITY);
}

export function exportThemeDraft(draft: ThemeDraft): string {
  const preset = resolveThemePreset(draft.preset, {
    customHue: draft.customHue,
    customSaturation: draft.customSaturation,
    resolvedName: draft.preset,
  });

  return exportThemeConfig(preset, draft.mode);
}

export function importThemeDraft(json: string): ImportedThemeDraft {
  const { preset, mode } = importThemeConfig(json);

  return {
    preset: preset.name,
    mode: mode as ThemeMode | undefined,
    customHue: preset.light.baseHue,
    customSaturation: preset.light.saturationScale,
  };
}
