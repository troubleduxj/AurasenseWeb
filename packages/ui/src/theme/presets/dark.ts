/**
 * Dark – 暗黑模式主题预设
 *
 * 基于同一 OKLCH 色板生成器，通过调整 lightness 曲线实现暗色模式。
 * 所有语义 Token 从浅色反转，保证对比度与可读性。
 */

import type { ThemePreset } from "../types";

export const darkPreset: ThemePreset = {
  name: "dark",
  baseHue: 215,
  saturationScale: 0.75,
  isDark: true,
  overrides: {
    // ── Semantic colors (暗色反转) ──
    "--color-bg-page": "#0a0f1a",
    "--color-bg-page-muted": "#0e1524",
    "--color-bg-surface": "#111827",
    "--color-bg-surface-alt": "#151e2e",
    "--color-bg-surface-inverse": "#e8ecf1",
    "--color-text-primary": "#e2e8f0",
    "--color-text-secondary": "#94a3b8",
    "--color-text-muted": "#64748b",
    "--color-text-inverse": "#0a0f1a",
    "--color-border-default": "rgba(148, 163, 184, 0.12)",
    "--color-border-emphasis": "rgba(148, 163, 184, 0.22)",
    "--color-action-primary": "#6ba3e0",
    "--color-action-primary-strong": "#8fbff0",
    "--color-action-primary-soft": "rgba(107, 163, 224, 0.14)",
    "--color-action-success": "#4ade80",
    "--color-action-warning": "#fbbf24",
    "--color-action-danger": "#f87171",
    "--color-action-danger-soft": "rgba(248, 113, 113, 0.14)",
    "--color-status-success": "#4ade80",
    "--color-status-success-soft": "rgba(74, 222, 128, 0.14)",
    "--color-status-warning": "#fbbf24",
    "--color-status-warning-soft": "rgba(251, 191, 36, 0.14)",
    "--color-status-danger": "#f87171",
    "--color-status-danger-soft": "rgba(248, 113, 113, 0.14)",
    "--color-status-info": "#7dd3fc",
    "--color-status-info-soft": "rgba(125, 211, 252, 0.14)",

    // ── Layout tokens (暗色壳层) ──
    "--layout-sidebar-width": "320px",
    "--layout-sidebar-width-collapsed": "108px",
    "--layout-sidebar-bg": "#0c1420",
    "--layout-sidebar-bg-alt": "#111c2e",
    "--layout-sidebar-padding-x": "18px",
    "--layout-sidebar-padding-y": "18px",
    "--layout-topbar-height": "64px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "16px",
    "--layout-topbar-padding-y": "12px",
    "--layout-topbar-bg":
      "radial-gradient(circle at top right, rgba(84, 146, 212, 0.08), transparent 28%), linear-gradient(180deg, rgba(17, 24, 39, 0.98) 0%, rgba(10, 15, 26, 0.98) 100%)",
    "--layout-topbar-border": "rgba(148, 163, 184, 0.08)",
    "--layout-topbar-shadow": "0 6px 18px rgba(0, 0, 0, 0.3)",
    "--layout-page-padding-x": "32px",
    "--layout-page-padding-y": "24px",
    "--layout-section-gap": "18px",

    // ── Component tokens (暗色组件) ──
    "--button-radius": "10px",
    "--button-padding-x": "14px",
    "--button-padding-y": "8px",
    "--button-ghost-bg": "var(--color-bg-surface)",
    "--button-ghost-border": "var(--color-border-emphasis)",
    "--button-ghost-text": "var(--color-action-primary-strong)",
    "--button-primary-bg": "linear-gradient(180deg, #4a8fd4 0%, #2f6cae 100%)",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "0 12px 24px rgba(47, 108, 174, 0.35)",
    "--button-secondary-bg": "rgba(107, 163, 224, 0.10)",
    "--button-secondary-border": "rgba(107, 163, 224, 0.20)",
    "--button-secondary-text": "var(--color-action-primary-strong)",
    "--button-danger-bg": "linear-gradient(180deg, #e85d5d 0%, #c44242 100%)",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "0 12px 24px rgba(196, 66, 66, 0.35)",
    "--button-danger-border": "transparent",
    "--input-bg": "#0d1520",
    "--input-border": "var(--color-border-emphasis)",
    "--input-focus-border": "rgba(107, 163, 224, 0.50)",
    "--input-focus-ring": "0 0 0 4px rgba(107, 163, 224, 0.12)",
  },
};
