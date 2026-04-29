/**
 * Fresh – 清新现代主题预设
 *
 * 灵感来源于 legacy-system 的 theme-green 与现代化设计趋势：
 * - 青绿色主调（Teal / Emerald），自然清新
 * - 纯白底色 + 极浅灰卡片，通透干净
 * - 大圆角、柔和阴影，现代感强
 * - 降低饱和度的中性色，长时间阅读舒适
 */

import type { ThemePreset } from "../types";

export const freshPreset: ThemePreset = {
  name: "fresh",
  baseHue: 168,
  saturationScale: 0.72,
  isDark: false,
  overrides: {
    // ── Semantic colors (清新自然) ──
    "--color-bg-page": "#f8fafc",
    "--color-bg-page-muted": "#f1f5f9",
    "--color-bg-surface": "#ffffff",
    "--color-bg-surface-alt": "#f8fafc",
    "--color-bg-surface-inverse": "#134e4a",
    "--color-text-primary": "#1e293b",
    "--color-text-secondary": "#64748b",
    "--color-text-muted": "#94a3b8",
    "--color-text-inverse": "#ffffff",
    "--color-border-default": "rgba(148, 163, 184, 0.25)",
    "--color-border-emphasis": "rgba(148, 163, 184, 0.4)",
    "--color-action-primary": "#0d9488",
    "--color-action-primary-strong": "#0f766e",
    "--color-action-primary-soft": "rgba(13, 148, 136, 0.12)",
    "--color-action-success": "#22c55e",
    "--color-action-warning": "#f59e0b",
    "--color-action-danger": "#ef4444",
    "--color-action-danger-soft": "#fef2f2",
    "--color-status-success": "#22c55e",
    "--color-status-success-soft": "#f0fdf4",
    "--color-status-warning": "#f59e0b",
    "--color-status-warning-soft": "#fffbeb",
    "--color-status-danger": "#ef4444",
    "--color-status-danger-soft": "#fef2f2",
    "--color-status-info": "#0ea5e9",
    "--color-status-info-soft": "#f0f9ff",

    // ── Layout tokens (清新壳层) ──
    "--layout-sidebar-width": "300px",
    "--layout-sidebar-width-collapsed": "96px",
    "--layout-sidebar-bg": "#ffffff",
    "--layout-sidebar-bg-alt": "#f8fafc",
    "--layout-sidebar-padding-x": "20px",
    "--layout-sidebar-padding-y": "20px",
    "--layout-topbar-height": "64px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "20px",
    "--layout-topbar-padding-y": "12px",
    "--layout-topbar-bg":
      "linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(248, 250, 252, 0.98) 100%)",
    "--layout-topbar-border": "rgba(148, 163, 184, 0.2)",
    "--layout-topbar-shadow": "0 4px 12px rgba(15, 23, 42, 0.04)",
    "--layout-page-padding-x": "28px",
    "--layout-page-padding-y": "24px",
    "--layout-section-gap": "20px",

    // ── Component tokens (圆润柔和) ──
    "--button-radius": "12px",
    "--button-padding-x": "16px",
    "--button-padding-y": "10px",
    "--button-ghost-bg": "#ffffff",
    "--button-ghost-border": "rgba(148, 163, 184, 0.35)",
    "--button-ghost-text": "#0f766e",
    "--button-primary-bg": "linear-gradient(180deg, #14b8a6 0%, #0d9488 100%)",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "0 10px 24px rgba(13, 148, 136, 0.2)",
    "--button-secondary-bg": "rgba(13, 148, 136, 0.08)",
    "--button-secondary-border": "rgba(13, 148, 136, 0.18)",
    "--button-secondary-text": "#0f766e",
    "--button-danger-bg": "linear-gradient(180deg, #f87171 0%, #ef4444 100%)",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "0 10px 24px rgba(239, 68, 68, 0.18)",
    "--button-danger-border": "transparent",
    "--input-bg": "#ffffff",
    "--input-border": "rgba(148, 163, 184, 0.35)",
    "--input-focus-border": "rgba(13, 148, 136, 0.5)",
    "--input-focus-ring": "0 0 0 4px rgba(13, 148, 136, 0.08)",

    // ── Derived gradient tokens ──
    "--brand-gradient-start": "#14b8a6",
    "--brand-gradient-end": "#0f766e",
    "--color-on-brand": "#ffffff",
    "--bg-gradient-accent-start": "#f0fdfa",
    "--bg-gradient-accent-end": "#ccfbf1",
    "--bg-gradient-warning-start": "#fffbeb",
    "--bg-gradient-warning-end": "#fef3c7",
    "--bg-gradient-alert-start": "#fef2f2",
    "--bg-gradient-alert-end": "#ffffff",
    "--state-gradient-success-start": "#22c55e",
    "--state-gradient-success-end": "#4ade80",
    "--state-gradient-warning-start": "#f59e0b",
    "--state-gradient-warning-end": "#fbbf24",
    "--state-gradient-muted-start": "#94a3b8",
    "--state-gradient-muted-end": "#cbd5e1",
    "--state-gradient-info-start": "#0ea5e9",
    "--state-gradient-info-end": "#38bdf8",
    "--state-gradient-danger-start": "#ef4444",
    "--state-gradient-danger-end": "#f87171",
    "--color-danger-strong": "#dc2626",

    // ── Radius overrides (更大圆角) ──
    "--radius-xl": "24px",
    "--radius-lg": "18px",
    "--radius-md": "14px",
    "--radius-sm": "10px",

    // ── Shadow overrides (更柔和) ──
    "--shadow-panel": "0 12px 40px rgba(15, 23, 42, 0.06)",
    "--shadow-soft": "0 6px 20px rgba(15, 23, 42, 0.04)",
  },
};
