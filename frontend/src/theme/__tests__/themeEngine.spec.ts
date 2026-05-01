/**
 * themeEngine 单元测试
 *
 * 覆盖：generateTokens / applyTheme / generatePreviewCss / applyPreview / removePreview
 *       createCustomPreset / generateColorTokensOnly / exportThemeConfig / importThemeConfig
 */
import { describe, expect, it, vi, beforeEach, afterEach } from "vitest";

import {
  generateTokens,
  applyTheme,
  generatePreviewCss,
  applyPreview,
  removePreview,
  createCustomPreset,
  generateColorTokensOnly,
  exportThemeConfig,
  importThemeConfig,
  exportThemeDraft,
  importThemeDraft,
  resolveThemeTokens,
  uninstallTheme,
} from "@monitor-platform/ui";

describe("themeEngine", () => {
  const mockPreset = {
    name: "test-preset",
    light: {
      baseHue: 210,
      saturationScale: 0.85,
    },
    dark: {
      baseHue: 210,
      saturationScale: 0.75,
    },
  };

  beforeEach(() => {
    document.head.innerHTML = "";
    delete document.documentElement.dataset.theme;
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  /* ── generateTokens ── */
  it("generateTokens 返回完整的 Token Record", () => {
    const tokens = generateTokens(mockPreset, false);
    expect(typeof tokens).toBe("object");
    expect(Object.keys(tokens).length).toBeGreaterThan(0);
  });

  it("generateTokens 包含核心色板阶梯变量", () => {
    const tokens = generateTokens(mockPreset, false);
    expect(tokens["--color-primary-500"]).toBeTruthy();
    expect(tokens["--color-primary-600"]).toBeTruthy();
    expect(tokens["--color-success-500"]).toBeTruthy();
    expect(tokens["--color-danger-500"]).toBeTruthy();
    expect(tokens["--color-warning-500"]).toBeTruthy();
    expect(tokens["--color-info-500"]).toBeTruthy();
  });

  it("generateTokens 包含间距/圆角/阴影变量", () => {
    const tokens = generateTokens(mockPreset, false);
    expect(tokens["--space-sm"]).toBeTruthy();
    expect(tokens["--radius-md"]).toBeTruthy();
    expect(tokens["--shadow-panel"]).toBeTruthy();
    expect(tokens["--font-ui"]).toBeTruthy();
  });

  it("generateTokens 的 overrides 被正确合并", () => {
    const tokens = generateTokens({
      ...mockPreset,
      light: {
        ...mockPreset.light,
        overrides: { "--custom-override": "#ff0000" },
      },
    }, false);
    expect(tokens["--custom-override"]).toBe("#ff0000");
  });

  it("generateTokens 会在 status/action 语义色之间做镜像补齐", () => {
    const tokens = generateTokens({
      ...mockPreset,
      light: {
        ...mockPreset.light,
        overrides: {
          "--color-status-success": "#22c55e",
          "--color-status-danger-soft": "rgba(239, 68, 68, 0.16)",
        },
      },
    }, false);

    expect(tokens["--color-status-success"]).toBe("#22c55e");
    expect(tokens["--color-action-success"]).toBe("#22c55e");
    expect(tokens["--color-status-danger-soft"]).toBe("rgba(239, 68, 68, 0.16)");
    expect(tokens["--color-action-danger-soft"]).toBe("rgba(239, 68, 68, 0.16)");
  });

  /* ── applyTheme ── */
  it("applyTheme 在 document.head 注入 <style id='theme-runtime-vars'>", () => {
    applyTheme(mockPreset, false);
    const style = document.head.querySelector("style#theme-runtime-vars");
    expect(style).not.toBeNull();
    expect(style!.textContent).toContain("--color-primary");
  });

  it("applyTheme 在指定 target 上写入 style 属性", () => {
    const div = document.createElement("div");
    applyTheme(mockPreset, false, undefined, div);
    expect(div.getAttribute("style")).toContain("--color-primary");
  });

  it("多次 applyTheme 只保留一个 style 标签", () => {
    applyTheme(mockPreset, false);
    applyTheme(mockPreset, false);
    const styles = document.head.querySelectorAll("style#theme-runtime-vars");
    expect(styles.length).toBe(1);
  });

  /* ── generatePreviewCss ── */
  it("generatePreviewCss 返回包含预设选择器的 CSS 字符串", () => {
    const css = generatePreviewCss(mockPreset, false);
    expect(css).toContain(`[data-theme="${mockPreset.name}"]`);
    expect(css).toContain("--color-primary");
  });

  /* ── applyPreview / removePreview ── */
  it("applyPreview 在 target 上添加 style 属性", () => {
    const div = document.createElement("div");
    applyPreview(mockPreset, false, undefined, div);
    expect(div.getAttribute("style")).toContain("--color-primary");
  });

  it("removePreview 恢复原始值并清理 style", () => {
    const div = document.createElement("div");
    div.style.setProperty("--color-primary-500", "#original");
    applyPreview(mockPreset, false, undefined, div);
    expect(div.style.getPropertyValue("--color-primary-500")).not.toBe("#original");
    removePreview(div);
    expect(div.style.getPropertyValue("--color-primary-500")).toBe("#original");
  });

  it("removePreview 默认操作 document.documentElement", () => {
    applyPreview(mockPreset, false);
    expect(document.documentElement.getAttribute("style")).toContain("--color-primary");
    removePreview();
    expect(document.documentElement.getAttribute("style") ?? "").not.toContain("--color-primary");
  });

  /* ── createCustomPreset ── */
  it("createCustomPreset 生成正确 name 与 baseHue", () => {
    const custom = createCustomPreset(mockPreset, {
      name: "custom-test",
      baseHue: 180,
    });
    expect(custom.name).toBe("custom-test");
    expect(custom.light.baseHue).toBe(180);
    expect(custom.dark.baseHue).toBe(180);
    expect(custom.light.saturationScale).toBe(mockPreset.light.saturationScale);
  });

  it("createCustomPreset 不覆盖未提供的属性", () => {
    const custom = createCustomPreset(mockPreset, {});
    expect(custom.name).toBe(`${mockPreset.name}-custom`);
    expect(custom.light.baseHue).toBe(mockPreset.light.baseHue);
  });

  /* ── generateColorTokensOnly ── */
  it("generateColorTokensOnly 仅返回色板相关变量", () => {
    const colors = generateColorTokensOnly(mockPreset, false);
    const keys = Object.keys(colors);
    expect(keys.some((k) => k.startsWith("--color-"))).toBe(true);
    expect(keys).not.toContain("--layout-sidebar-width");
  });

  /* ── exportThemeConfig / importThemeConfig ── */
  it("exportThemeConfig 生成合法 JSON 且包含 preset", () => {
    const json = exportThemeConfig(mockPreset, "light");
    const parsed = JSON.parse(json);
    expect(parsed.preset).toMatchObject({
      name: mockPreset.name,
      baseHue: mockPreset.light.baseHue,
      saturationScale: mockPreset.light.saturationScale,
    });
    expect(parsed.mode).toBe("light");
  });

  it("importThemeConfig 能正确还原 preset 与 mode", () => {
    const json = exportThemeConfig(mockPreset, "dark");
    const result = importThemeConfig(json);
    expect(result.preset.name).toBe(mockPreset.name);
    expect(result.preset.light.baseHue).toBe(mockPreset.light.baseHue);
    expect(result.mode).toBe("dark");
  });

  it("importThemeConfig 对非法 JSON 抛出异常", () => {
    expect(() => importThemeConfig("not-json")).toThrow("Invalid JSON format");
  });

  it("importThemeConfig 对缺失 preset 抛出异常", () => {
    expect(() => importThemeConfig('{"version":1}')).toThrow("missing 'preset'");
  });

  it("importThemeConfig 对超范围 baseHue 抛出异常", () => {
    const bad = JSON.stringify({ preset: { name: "x", baseHue: 500, saturationScale: 0.5, isDark: false } });
    expect(() => importThemeConfig(bad)).toThrow("baseHue must be 0–360");
  });

  it("importThemeConfig 对超范围 saturationScale 抛出异常", () => {
    const bad = JSON.stringify({ preset: { name: "x", baseHue: 200, saturationScale: 1.5, isDark: false } });
    expect(() => importThemeConfig(bad)).toThrow("saturationScale must be 0–1");
  });

  it("resolveThemeTokens 根据草稿生成预览 tokens", () => {
    const tokens = resolveThemeTokens({
      preset: "industrial-blue",
      mode: "dark",
      density: "comfortable",
      customHue: 228,
      customSaturation: 0.9,
    });

    expect(tokens["--color-action-primary"]).toBeTruthy();
    expect(tokens["--space-md"]).toBeTruthy();
    expect(tokens["--color-bg-page"]).toBeTruthy();
  });

  it("exportThemeDraft 与 importThemeDraft 能互相往返", () => {
    const json = exportThemeDraft({
      preset: "fresh",
      mode: "dark",
      density: "compact",
      customHue: 236,
      customSaturation: 0.91,
    });

    const imported = importThemeDraft(json);
    expect(imported).toMatchObject({
      preset: "fresh",
      mode: "dark",
      customHue: 236,
      customSaturation: 0.91,
    });
  });

  /* ── uninstallTheme ── */
  it("uninstallTheme 移除 theme-runtime-vars 并清理 data-theme", () => {
    applyTheme(mockPreset, false);
    expect(document.head.querySelector("style#theme-runtime-vars")).not.toBeNull();
    uninstallTheme();
    expect(document.head.querySelector("style#theme-runtime-vars")).toBeNull();
    expect(document.documentElement.hasAttribute("data-theme")).toBe(false);
  });
});
