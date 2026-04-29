/**
 * 主题引擎 – 运行时 CSS 变量生成与注入
 *
 * 负责将 ThemePreset 转换为完整的 CSS Token 集合，并注入到 DOM 中。
 * 支持动态切换、预览生成、元素级作用域。
 */

import type { ThemePreset, ThemeTokens } from "./types";
import { generatePalette, paletteToCssVars } from "./tokens/colors";
import { defaultSpacingTokens, spacingTokensToCssVars } from "./tokens/spacing";

const THEME_STYLE_ID = "theme-runtime-vars";
const PREVIEW_STYLE_ID = "theme-preview-vars";

/**
 * 根据预设生成完整的 Token 映射。
 *
 * 生成顺序：
 * 1. 基础色板 (generatePalette)
 * 2. 间距/圆角/动效 (spacing tokens)
 * 3. 预设覆盖层 (preset.overrides)
 */
export function generateTokens(preset: ThemePreset): ThemeTokens {
  const palette = generatePalette({
    baseHue: preset.baseHue,
    saturationScale: preset.saturationScale,
    isDark: preset.isDark,
  });

  const colorVars = paletteToCssVars(palette);
  const spacingVars = spacingTokensToCssVars(defaultSpacingTokens);

  const tokens: ThemeTokens = {
    ...colorVars,
    ...spacingVars,
  };

  if (preset.overrides) {
    for (const [key, value] of Object.entries(preset.overrides)) {
      if (value !== undefined) {
        tokens[key] = value;
      }
    }
  }

  return tokens;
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
export function applyTheme(preset: ThemePreset, target?: HTMLElement): void {
  const tokens = generateTokens(preset);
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
export function generatePreviewCss(preset: ThemePreset, selector = `:root[data-theme="${preset.name}"]`): string {
  const tokens = generateTokens(preset);
  return formatCssRule(tokens, selector);
}

/**
 * 在目标元素上生成预览效果（注入临时 style 标签）。
 *
 * 调用 `removePreview()` 清除。
 */
export function applyPreview(preset: ThemePreset, target?: HTMLElement): void {
  const tokens = generateTokens(preset);
  const scope = target ?? document.documentElement;

  // 先保存原始值
  const original = new Map<string, string>();
  for (const key of Object.keys(tokens)) {
    const val = scope.style.getPropertyValue(key);
    if (val) original.set(key, val);
  }
  (scope as any).__themePreviewOriginal = original;

  // 写入预览值
  for (const [key, value] of Object.entries(tokens)) {
    scope.style.setProperty(key, value);
  }
}

/**
 * 移除预览效果，恢复到原始值。
 */
export function removePreview(target?: HTMLElement): void {
  const scope = target ?? document.documentElement;
  const original: Map<string, string> | undefined = (scope as any).__themePreviewOriginal;

  if (!original) return;

  for (const [key, oldVal] of original) {
    scope.style.setProperty(key, oldVal);
  }

  // 清理新增的变量
  const currentTokens = generateTokens({
    name: "",
    baseHue: 0,
    saturationScale: 1,
    isDark: false,
  });
  for (const key of Object.keys(currentTokens)) {
    if (!original.has(key)) {
      scope.style.removeProperty(key);
    }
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
  return {
    ...basePreset,
    name: options.name ?? `${basePreset.name}-custom`,
    baseHue: options.baseHue ?? basePreset.baseHue,
    saturationScale: options.saturationScale ?? basePreset.saturationScale,
  };
}

/**
 * 生成预览 Token（不依赖完整预设，用于实时滑块预览）。
 *
 * 只生成颜色相关 Token，不覆盖布局/组件 Token，性能更高。
 */
export function generateColorTokensOnly(preset: ThemePreset): Record<string, string> {
  const palette = generatePalette({
    baseHue: preset.baseHue,
    saturationScale: preset.saturationScale,
    isDark: preset.isDark,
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
  const exportable: Record<string, unknown> = {
    version: 1,
    exportedAt: new Date().toISOString(),
    preset: {
      name: preset.name,
      baseHue: preset.baseHue,
      saturationScale: preset.saturationScale,
      isDark: preset.isDark,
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
  const baseHue = Number(presetData.baseHue ?? 215);
  const saturationScale = Number(presetData.saturationScale ?? 0.85);
  const isDark = Boolean(presetData.isDark ?? false);

  if (baseHue < 0 || baseHue > 360) {
    throw new Error("Invalid theme config: baseHue must be 0–360");
  }
  if (saturationScale < 0 || saturationScale > 1) {
    throw new Error("Invalid theme config: saturationScale must be 0–1");
  }

  const preset: ThemePreset = {
    name,
    baseHue,
    saturationScale,
    isDark,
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
