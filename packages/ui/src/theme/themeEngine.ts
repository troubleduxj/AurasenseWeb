/**
 * 主题引擎 – 运行时 CSS 变量生成与注入
 *
 * 负责将 ThemePreset 转换为完整的 CSS Token 集合，并注入到 DOM 中。
 * 支持动态切换、预览生成、元素级作用域。
 */

import type { ThemePreset, ThemeTokens, ThemeVariant } from "./types";
import { generatePalette, paletteToCssVars } from "./tokens/colors";
import { defaultSpacingTokens, spacingTokensToCssVars } from "./tokens/spacing";
import { defaultComponentTokens, componentTokensToCssVars } from "./tokens/components";
import { generateSemanticTokens } from "./tokens/semantic";

const THEME_STYLE_ID = "theme-runtime-vars";
const PREVIEW_STYLE_ID = "theme-preview-vars";

/** Legacy Token → 语义化 Token 自动 alias 映射 */
const LEGACY_ALIAS_MAP: Record<string, string> = {
  "--primary-color": "--color-action-primary",
  "--primary-color-pressed": "--color-action-primary-strong",
  "--primary-color-soft": "--color-action-primary-soft",
  "--background-color-base": "--color-bg-page",
  "--background-color-elevated": "--color-bg-surface",
  "--background-color-light": "--color-bg-surface-alt",
  "--text-color-primary": "--color-text-primary",
  "--text-color-secondary": "--color-text-secondary",
  "--text-color-inverse": "--color-text-inverse",
  "--border-color-base": "--color-border-default",
  "--border-color-dark": "--color-border-emphasis",
  "--success-color": "--color-status-success",
  "--warning-color": "--color-status-warning",
  "--error-color": "--color-status-danger",
  "--info-color": "--color-status-info",
  // 保留旧短名作为别名（用于 components.css 的平滑过渡）
  "--color-border": "--color-border-default",
  "--color-surface-alt": "--color-bg-surface-alt",
  "--color-text": "--color-text-primary",
  "--color-primary": "--color-action-primary",
  "--color-primary-strong": "--color-action-primary-strong",
  "--color-primary-soft": "--color-action-primary-soft",
  "--color-danger": "--color-status-danger",
  "--color-danger-soft": "--color-status-danger-soft",
  "--color-success": "--color-status-success",
  "--color-success-soft": "--color-status-success-soft",
  "--color-warning": "--color-status-warning",
  "--color-warning-soft": "--color-status-warning-soft",
  "--color-info": "--color-status-info",
  "--color-info-soft": "--color-status-info-soft",
  "--color-danger-strong": "--color-status-danger",
  "--color-bg-hover": "--color-bg-surface-alt",
  "--color-surface-elevated": "--color-bg-surface-alt",
  "--color-bg-danger-soft": "--color-status-danger-soft",
  "--color-text-danger": "--color-status-danger",
};

/** Shadcn 风格 Token → 语义化 Token 自动 alias 映射 */
const SHADCN_ALIAS_MAP: Record<string, string> = {
  "--primary": "--color-action-primary",
  "--card": "--color-bg-surface",
  "--card-foreground": "--color-text-primary",
  "--muted": "--color-bg-surface-alt",
  "--muted-foreground": "--color-text-secondary",
  "--input": "--color-border-default",
  "--destructive": "--color-status-danger",
};

/** 自动为语义化 Token 生成 Legacy 和 Shadcn 别名 */
function applyAliases(tokens: ThemeTokens): ThemeTokens {
  const result = { ...tokens };
  for (const [legacy, canonical] of Object.entries(LEGACY_ALIAS_MAP)) {
    if (result[canonical] !== undefined && result[legacy] === undefined) {
      result[legacy] = result[canonical];
    }
  }
  for (const [shadcn, canonical] of Object.entries(SHADCN_ALIAS_MAP)) {
    if (result[canonical] !== undefined && result[shadcn] === undefined) {
      result[shadcn] = result[canonical];
    }
  }
  return result;
}

const SEMANTIC_MIRROR_TOKEN_GROUPS = [
  ["--color-action-success", "--color-status-success"],
  ["--color-action-warning", "--color-status-warning"],
  ["--color-action-danger", "--color-status-danger"],
  ["--color-action-danger-soft", "--color-status-danger-soft"],
  ["--color-action-info", "--color-status-info"],
  ["--color-action-primary-soft", "--color-status-info-soft"],
] as const;

function applySemanticMirrors(tokens: ThemeTokens): ThemeTokens {
  const result = { ...tokens };

  for (const [primaryKey, mirrorKey] of SEMANTIC_MIRROR_TOKEN_GROUPS) {
    if (result[primaryKey] === undefined && result[mirrorKey] !== undefined) {
      result[primaryKey] = result[mirrorKey];
    }
    if (result[mirrorKey] === undefined && result[primaryKey] !== undefined) {
      result[mirrorKey] = result[primaryKey];
    }
  }

  return result;
}

function applySemanticMirrorOverrides(tokens: ThemeTokens, overrides?: Partial<ThemeTokens>): ThemeTokens {
  if (!overrides) return tokens;

  const result = { ...tokens };

  for (const [primaryKey, mirrorKey] of SEMANTIC_MIRROR_TOKEN_GROUPS) {
    const primaryOverride = overrides[primaryKey];
    const mirrorOverride = overrides[mirrorKey];

    if (primaryOverride !== undefined && mirrorOverride === undefined) {
      result[mirrorKey] = primaryOverride;
    }
    if (mirrorOverride !== undefined && primaryOverride === undefined) {
      result[primaryKey] = mirrorOverride;
    }
  }

  return result;
}

/**
 * 根据预设和当前暗色状态生成完整的 Token 映射。
 *
 * 生成顺序：
 * 1. 基础色板 (generatePalette)
 * 2. 语义色自动映射 (generateSemanticTokens)
 * 3. 间距/圆角/动效 (spacing tokens)
 * 4. 组件 Token (component tokens)
 * 5. 主题变体专属覆盖层 (variant.overrides)
 * 7. Legacy + Shadcn 别名 (applyAliases)
 */
export function generateTokens(preset: ThemePreset, isDark: boolean): ThemeTokens {
  const variant = isDark ? preset.dark : preset.light;
  const palette = generatePalette({
    baseHue: variant.baseHue,
    saturationScale: variant.saturationScale,
    isDark,
  });

  const colorVars = paletteToCssVars(palette);
  const semanticVars = generateSemanticTokens(palette, isDark);
  const spacingVars = spacingTokensToCssVars(defaultSpacingTokens);
  const componentVars = componentTokensToCssVars(defaultComponentTokens);

  // 合并优先级：自动语义 < 变体覆盖
  const tokens: ThemeTokens = {
    ...colorVars,
    ...semanticVars,
    ...spacingVars,
    ...componentVars,
  };

  if (variant.overrides) {
    for (const [key, value] of Object.entries(variant.overrides)) {
      if (value !== undefined) tokens[key] = value;
    }
  }

  return applyAliases(applySemanticMirrorOverrides(applySemanticMirrors(tokens), variant.overrides));
}

/**
 * 将 Token 映射格式化为 CSS 规则字符串。
 */
function formatCssRule(tokens: ThemeTokens, selector: string): string {
  const declarations = Object.entries(tokens)
    .map(([key, value]) => `  ${key}: ${value};`)
    .join("\n");

  return `${selector} {\n${declarations}\n}`;
}

/**
 * 应用主题到目标元素（默认 document.documentElement）。
 *
 * 机制：创建/更新 `<style id="theme-runtime-vars">` 标签。
 */
export function applyTheme(preset: ThemePreset, isDark: boolean, target?: HTMLElement): void {
  const tokens = generateTokens(preset, isDark);
  const selector = target
    ? `:where(${target.tagName.toLowerCase()})`
    : `:root[data-theme="${preset.name}"]`;
  const css = formatCssRule(tokens, selector);

  if (target) {
    // 元素级：直接设置 style 属性
    for (const [key, value] of Object.entries(tokens)) {
      target.style.setProperty(key, value);
    }
    return;
  }

  // 全局级：更新 style 标签
  let styleTag = document.getElementById(THEME_STYLE_ID) as HTMLStyleElement | null;
  if (!styleTag) {
    styleTag = document.createElement("style");
    styleTag.id = THEME_STYLE_ID;
    document.head.appendChild(styleTag);
  }
  styleTag.textContent = css;

  // 同步 data-theme 属性，供纯 CSS 回退与选择器匹配使用
  document.documentElement.dataset.theme = preset.name;
}

/**
 * 生成预览用的 CSS 字符串（不写入 DOM）。
 *
 * 用于配置面板中「实时预览」功能。
 */
export function generatePreviewCss(preset: ThemePreset, isDark: boolean, selector = `:root[data-theme="${preset.name}"]`): string {
  const tokens = generateTokens(preset, isDark);
  return formatCssRule(tokens, selector);
}

/**
 * 在目标元素上生成预览效果（注入临时 style 标签）。
 *
 * 调用 `removePreview()` 清除。
 */
export function applyPreview(preset: ThemePreset, isDark: boolean, target?: HTMLElement): void {
  const tokens = generateTokens(preset, isDark);
  const scope = target ?? document.documentElement;
  const rootScope = scope === document.documentElement;

  // 先保存原始值
  const original = new Map<string, string>();
  for (const key of Object.keys(tokens)) {
    const val = scope.style.getPropertyValue(key);
    if (val) original.set(key, val);
  }
  (scope as any).__themePreviewOriginal = original;
  if (rootScope) {
    (scope as any).__themePreviewOriginalTheme = document.documentElement.dataset.theme ?? "";
  }

  // 写入预览值
  for (const [key, value] of Object.entries(tokens)) {
    scope.style.setProperty(key, value);
  }

  if (rootScope) {
    document.documentElement.dataset.theme = preset.name;
  }
}

/**
 * 移除预览效果，恢复到原始值。
 *
 * 修复：直接操作 scope 上当前以 `--` 开头的内联样式属性，
 * 避免用空预设生成 key 列表导致与实际预览 token 不一致。
 */
export function removePreview(target?: HTMLElement): void {
  const scope = target ?? document.documentElement;
  const original: Map<string, string> | undefined = (scope as any).__themePreviewOriginal;
  const rootScope = scope === document.documentElement;

  if (!original) return;

  // 获取当前 scope 上所有以 -- 开头的内联样式属性
  const currentVars: string[] = [];
  const style = scope.style;
  for (let i = 0; i < style.length; i++) {
    const prop = style.item(i);
    if (prop.startsWith("--")) currentVars.push(prop);
  }

  // 恢复原始值
  for (const [key, oldVal] of original) {
    scope.style.setProperty(key, oldVal);
  }

  // 清理本次预览新增的属性
  for (const key of currentVars) {
    if (!original.has(key)) {
      scope.style.removeProperty(key);
    }
  }

  if (rootScope) {
    const originalTheme = (scope as any).__themePreviewOriginalTheme;
    if (typeof originalTheme === "string" && originalTheme) {
      document.documentElement.dataset.theme = originalTheme;
    } else {
      delete document.documentElement.dataset.theme;
    }
    delete (scope as any).__themePreviewOriginalTheme;
  }

  delete (scope as any).__themePreviewOriginal;
}

/**
 * 基于现有预设创建自定义主色变体。
 *
 * 用于「品牌色配置」功能：保持预设结构，只替换色板。
 */
export function createCustomPreset(
  basePreset: ThemePreset,
  options: { baseHue?: number; saturationScale?: number; name?: string },
): ThemePreset {
  const patchVariant = (variant: ThemeVariant): ThemeVariant => ({
    ...variant,
    baseHue: options.baseHue ?? variant.baseHue,
    saturationScale: options.saturationScale ?? variant.saturationScale,
  });

  return {
    ...basePreset,
    name: options.name ?? `${basePreset.name}-custom`,
    light: patchVariant(basePreset.light),
    dark: patchVariant(basePreset.dark),
  };
}

/**
 * 生成预览 Token（不依赖完整预设，用于实时滑块预览）。
 *
 * 只生成颜色相关 Token，不覆盖布局/组件 Token，性能更高。
 */
export function generateColorTokensOnly(preset: ThemePreset, isDark: boolean): Record<string, string> {
  const variant = isDark ? preset.dark : preset.light;
  const palette = generatePalette({
    baseHue: variant.baseHue,
    saturationScale: variant.saturationScale,
    isDark,
  });
  return paletteToCssVars(palette);
}

/**
 * 导出当前主题配置为 JSON 字符串。
 *
 * 包含：预设定义、自定义色相/饱和度、模式。
 * 不含不可序列化的运行时状态。
 */
export function exportThemeConfig(preset: ThemePreset, mode?: string): string {
  const light = preset.light;
  const dark = preset.dark;
  const exportable: Record<string, unknown> = {
    version: 1,
    exportedAt: new Date().toISOString(),
    preset: {
      name: preset.name,
      light: {
        baseHue: light.baseHue,
        saturationScale: light.saturationScale,
      },
      dark: {
        baseHue: dark.baseHue,
        saturationScale: dark.saturationScale,
      },
      baseHue: light.baseHue,
      saturationScale: light.saturationScale,
      isDark: false,
    },
  };
  if (mode) {
    exportable.mode = mode;
  }
  return JSON.stringify(exportable, null, 2);
}

/**
 * 从 JSON 字符串导入主题配置。
 *
 * 返回解析后的预设对象和模式，若格式不合法则抛出异常。
 */
export function importThemeConfig(json: string): { preset: ThemePreset; mode?: string } {
  let data: Record<string, unknown>;
  try {
    data = JSON.parse(json);
  } catch {
    throw new Error("Invalid JSON format");
  }
  if (!data || typeof data !== "object") {
    throw new Error("Invalid theme config: expected object");
  }
  const presetData = data.preset as Record<string, unknown> | undefined;
  if (!presetData || typeof presetData !== "object") {
    throw new Error("Invalid theme config: missing 'preset'");
  }
  const name = String(presetData.name ?? "imported");
  const lightData = presetData.light as Record<string, unknown> | undefined;
  const darkData = presetData.dark as Record<string, unknown> | undefined;
  const baseHue = Number(presetData.baseHue ?? lightData?.baseHue ?? 215);
  const saturationScale = Number(presetData.saturationScale ?? lightData?.saturationScale ?? 0.85);
  const darkBaseHue = Number(darkData?.baseHue ?? baseHue);
  const darkSaturationScale = Number(darkData?.saturationScale ?? saturationScale);

  if (baseHue < 0 || baseHue > 360) {
    throw new Error("Invalid theme config: baseHue must be 0–360");
  }
  if (saturationScale < 0 || saturationScale > 1) {
    throw new Error("Invalid theme config: saturationScale must be 0–1");
  }
  if (darkBaseHue < 0 || darkBaseHue > 360) {
    throw new Error("Invalid theme config: dark.baseHue must be 0–360");
  }
  if (darkSaturationScale < 0 || darkSaturationScale > 1) {
    throw new Error("Invalid theme config: dark.saturationScale must be 0–1");
  }

  const preset: ThemePreset = {
    name,
    light: {
      baseHue,
      saturationScale,
    },
    dark: {
      baseHue: darkBaseHue,
      saturationScale: darkSaturationScale,
    },
  };

  return {
    preset,
    mode: data.mode ? String(data.mode) : undefined,
  };
}

/**
 * 完全卸载主题引擎注入的样式。
 *
 * 回退到页面原始 CSS（即 legacy-tokens.css）。
 */
export function uninstallTheme(): void {
  const styleTag = document.getElementById(THEME_STYLE_ID);
  if (styleTag) {
    styleTag.remove();
  }
  delete document.documentElement.dataset.theme;
}
