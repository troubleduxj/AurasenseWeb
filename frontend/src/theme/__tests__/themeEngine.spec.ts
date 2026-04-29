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
  uninstallTheme,
} from "@monitor-platform/ui";

describe("themeEngine", () => {
  const mockPreset = {
    name: "test-preset",
    baseHue: 210,
    saturationScale: 0.85,
    isDark: false,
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
    const tokens = generateTokens(mockPreset);
    expect(typeof tokens).toBe("object");
    expect(Object.keys(tokens).length).toBeGreaterThan(0);
  });

  it("generateTokens 包含核心色板阶梯变量", () => {
    const tokens = generateTokens(mockPreset);
    expect(tokens["--color-primary-500"]).toBeTruthy();
    expect(tokens["--color-primary-600"]).toBeTruthy();
    expect(tokens["--color-success-500"]).toBeTruthy();
    expect(tokens["--color-danger-500"]).toBeTruthy();
    expect(tokens["--color-warning-500"]).toBeTruthy();
    expect(tokens["--color-info-500"]).toBeTruthy();
  });

  it("generateTokens 包含间距/圆角/阴影变量", () => {
    const tokens = generateTokens(mockPreset);
    expect(tokens["--space-sm"]).toBeTruthy();
    expect(tokens["--radius-md"]).toBeTruthy();
    expect(tokens["--shadow-panel"]).toBeTruthy();
    expect(tokens["--font-ui"]).toBeTruthy();
  });

  it("generateTokens 的 overrides 被正确合并", () => {
    const tokens = generateTokens({
      ...mockPreset,
      overrides: { "--custom-override": "#ff0000" },
    });
    expect(tokens["--custom-override"]).toBe("#ff0000");
  });

  /* ── applyTheme ── */
  it("applyTheme 在 document.head 注入 <style id='theme-runtime-vars'>", () => {
    applyTheme(mockPreset);
    const style = document.head.querySelector("style#theme-runtime-vars");
    expect(style).not.toBeNull();
    expect(style!.textContent).toContain("--color-primary");
  });

  it("applyTheme 在指定 target 上写入 style 属性", () => {
    const div = document.createElement("div");
    applyTheme(mockPreset, div);
    expect(div.getAttribute("style")).toContain("--color-primary");
  });

  it("多次 applyTheme 只保留一个 style 标签", () => {
    applyTheme(mockPreset);
    applyTheme(mockPreset);
    const styles = document.head.querySelectorAll("style#theme-runtime-vars");
    expect(styles.length).toBe(1);
  });

  /* ── generatePreviewCss ── */
  it("generatePreviewCss 返回包含预设选择器的 CSS 字符串", () => {
    const css = generatePreviewCss(mockPreset);
    expect(css).toContain(`[data-theme="${mockPreset.name}"]`);
    expect(css).toContain("--color-primary");
  });

  /* ── applyPreview / removePreview ── */
  it("applyPreview 在 target 上添加 style 属性", () => {
    const div = document.createElement("div");
    applyPreview(mockPreset, div);
    expect(div.getAttribute("style")).toContain("--color-primary");
  });

  it("removePreview 恢复原始值并清理 style", () => {
    const div = document.createElement("div");
    div.style.setProperty("--color-primary-500", "#original");
    applyPreview(mockPreset, div);
    expect(div.style.getPropertyValue("--color-primary-500")).not.toBe("#original");
    removePreview(div);
    expect(div.style.getPropertyValue("--color-primary-500")).toBe("#original");
  });

  it("removePreview 默认操作 document.documentElement", () => {
    applyPreview(mockPreset);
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
    expect(custom.baseHue).toBe(180);
    expect(custom.saturationScale).toBe(mockPreset.saturationScale);
  });

  it("createCustomPreset 不覆盖未提供的属性", () => {
    const custom = createCustomPreset(mockPreset, {});
    expect(custom.name).toBe(`${mockPreset.name}-custom`);
    expect(custom.baseHue).toBe(mockPreset.baseHue);
  });

  /* ── generateColorTokensOnly ── */
  it("generateColorTokensOnly 仅返回色板相关变量", () => {
    const colors = generateColorTokensOnly(mockPreset);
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
      baseHue: mockPreset.baseHue,
      saturationScale: mockPreset.saturationScale,
      isDark: mockPreset.isDark,
    });
    expect(parsed.mode).toBe("light");
  });

  it("importThemeConfig 能正确还原 preset 与 mode", () => {
    const json = exportThemeConfig(mockPreset, "dark");
    const result = importThemeConfig(json);
    expect(result.preset.name).toBe(mockPreset.name);
    expect(result.preset.baseHue).toBe(mockPreset.baseHue);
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

  /* ── uninstallTheme ── */
  it("uninstallTheme 移除 theme-runtime-vars 并清理 data-theme", () => {
    applyTheme(mockPreset);
    expect(document.head.querySelector("style#theme-runtime-vars")).not.toBeNull();
    uninstallTheme();
    expect(document.head.querySelector("style#theme-runtime-vars")).toBeNull();
    expect(document.documentElement.hasAttribute("data-theme")).toBe(false);
  });
});
