/**
 * Contrast – 高对比度无障碍主题预设
 *
 * 遵循 WCAG 2.1 AAA 级对比度标准：
 * - 正文文本对比度 ≥ 7:1
 * - 大面积 UI 元素对比度 ≥ 4.5:1
 * - 消除半透明/模糊效果，使用实色边界
 * - 状态色保持色相辨识度，同时提高明度差异
 */

import type { ThemePreset } from "../types";

export const contrastPreset: ThemePreset = {
  name: "contrast",
  baseHue: 215,
  saturationScale: 1.0,
  isDark: false,
  overrides: {
    // ── Semantic colors (高对比实色) ──
    "--color-bg-page": "#ffffff",
    "--color-bg-page-muted": "#f5f5f5",
    "--color-bg-surface": "#ffffff",
    "--color-bg-surface-alt": "#f0f0f0",
    "--color-bg-surface-inverse": "#000000",
    "--color-text-primary": "#000000",
    "--color-text-secondary": "#333333",
    "--color-text-muted": "#595959",
    "--color-text-inverse": "#ffffff",
    "--color-border-default": "#000000",
    "--color-border-emphasis": "#000000",
    "--color-action-primary": "#0044cc",
    "--color-action-primary-strong": "#0033aa",
    "--color-action-primary-soft": "#e6eeff",
    "--color-action-success": "#006600",
    "--color-action-warning": "#cc7a00",
    "--color-action-danger": "#cc0000",
    "--color-action-danger-soft": "#ffe6e6",
    "--color-status-success": "#006600",
    "--color-status-success-soft": "#e6f5e6",
    "--color-status-warning": "#cc7a00",
    "--color-status-warning-soft": "#fff5e6",
    "--color-status-danger": "#cc0000",
    "--color-status-danger-soft": "#ffe6e6",
    "--color-status-info": "#0044cc",
    "--color-status-info-soft": "#e6eeff",

    // ── Layout tokens (高对比壳层) ──
    "--layout-sidebar-width": "320px",
    "--layout-sidebar-width-collapsed": "108px",
    "--layout-sidebar-bg": "#000000",
    "--layout-sidebar-bg-alt": "#1a1a1a",
    "--layout-sidebar-padding-x": "18px",
    "--layout-sidebar-padding-y": "18px",
    "--layout-topbar-height": "64px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "16px",
    "--layout-topbar-padding-y": "12px",
    "--layout-topbar-bg": "#ffffff",
    "--layout-topbar-border": "#000000",
    "--layout-topbar-shadow": "none",
    "--layout-page-padding-x": "32px",
    "--layout-page-padding-y": "24px",
    "--layout-section-gap": "18px",

    // ── Component tokens (高对比组件) ──
    "--button-radius": "4px",
    "--button-padding-x": "16px",
    "--button-padding-y": "10px",
    "--button-ghost-bg": "#ffffff",
    "--button-ghost-border": "#000000",
    "--button-ghost-text": "#000000",
    "--button-primary-bg": "#000000",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "none",
    "--button-secondary-bg": "#ffffff",
    "--button-secondary-border": "#000000",
    "--button-secondary-text": "#000000",
    "--button-danger-bg": "#cc0000",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "none",
    "--button-danger-border": "#cc0000",
    "--input-bg": "#ffffff",
    "--input-border": "#000000",
    "--input-focus-border": "#0044cc",
    "--input-focus-ring": "0 0 0 4px #e6eeff",

    // Derived gradient tokens (高对比度下使用实色替代渐变)
    "--brand-gradient-start": "#0044cc",
    "--brand-gradient-end": "#0033aa",
    "--color-on-brand": "#ffffff",
    "--bg-gradient-accent-start": "#e6eeff",
    "--bg-gradient-accent-end": "#ccdaff",
    "--bg-gradient-warning-start": "#fff5e6",
    "--bg-gradient-warning-end": "#ffeacc",
    "--bg-gradient-alert-start": "#ffe6e6",
    "--bg-gradient-alert-end": "#ffffff",
    "--state-gradient-success-start": "#006600",
    "--state-gradient-success-end": "#004d00",
    "--state-gradient-warning-start": "#cc7a00",
    "--state-gradient-warning-end": "#995c00",
    "--state-gradient-muted-start": "#595959",
    "--state-gradient-muted-end": "#404040",
    "--state-gradient-info-start": "#0044cc",
    "--state-gradient-info-end": "#0033aa",
    "--state-gradient-danger-start": "#cc0000",
    "--state-gradient-danger-end": "#990000",
    "--color-danger-strong": "#990000",
  },
};
