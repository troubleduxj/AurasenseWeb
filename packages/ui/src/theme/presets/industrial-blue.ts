/**
 * Industrial Blue – 默认主题预设
 *
 * 这是当前「设备监测平台」的视觉基线，所有参数锁定以保证向后兼容。
 * 色板基于主色 hue=215，与现有 --color-primary: #2f6cae 对齐。
 */

import type { ThemePreset } from "../types";

export const industrialBluePreset: ThemePreset = {
  name: "industrial-blue",
  baseHue: 215,
  saturationScale: 0.85,
  isDark: false,
  overrides: {
    // 精确锁定现有语义色，保证 100% 视觉一致性
    // 这些值由 generatePalette(215, 0.85, false) 生成后微调而来
    "--color-bg-page": "#e6edf5",
    "--color-bg-page-muted": "#f3f6fa",
    "--color-bg-surface": "#ffffff",
    "--color-bg-surface-alt": "#f7f9fc",
    "--color-bg-surface-inverse": "#0e2235",
    "--color-text-primary": "#142535",
    "--color-text-secondary": "#607286",
    "--color-text-muted": "#94a3b8",
    "--color-text-inverse": "#ecf3fa",
    "--color-border-default": "rgba(22, 44, 66, 0.12)",
    "--color-border-emphasis": "rgba(22, 44, 66, 0.22)",
    "--color-action-primary": "#2f6cae",
    "--color-action-primary-strong": "#1d4f82",
    "--color-action-primary-soft": "rgba(61, 122, 190, 0.14)",
    "--color-action-success": "#1c7c4d",
    "--color-action-warning": "#b27407",
    "--color-action-danger": "#bf4a31",
    "--color-action-danger-soft": "#fdebe6",
    "--color-status-success": "#1c7c4d",
    "--color-status-success-soft": "#e5f5ec",
    "--color-status-warning": "#b27407",
    "--color-status-warning-soft": "#fff3dc",
    "--color-status-danger": "#bf4a31",
    "--color-status-danger-soft": "#fdebe6",
    "--color-status-info": "#2665b2",
    "--color-status-info-soft": "#e8f1ff",

    // Layout tokens
    "--layout-sidebar-width": "320px",
    "--layout-sidebar-width-collapsed": "108px",
    "--layout-sidebar-bg": "#0f2234",
    "--layout-sidebar-bg-alt": "#17324b",
    "--layout-sidebar-padding-x": "18px",
    "--layout-sidebar-padding-y": "18px",
    "--layout-topbar-height": "64px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "16px",
    "--layout-topbar-padding-y": "12px",
    "--layout-topbar-bg":
      "radial-gradient(circle at top right, rgba(84, 146, 212, 0.1), transparent 28%), linear-gradient(180deg, rgba(255, 255, 255, 0.94) 0%, rgba(246, 249, 252, 0.96) 100%)",
    "--layout-topbar-border": "rgba(20, 37, 53, 0.08)",
    "--layout-topbar-shadow": "0 6px 18px rgba(10, 32, 52, 0.06)",
    "--layout-page-padding-x": "32px",
    "--layout-page-padding-y": "24px",
    "--layout-section-gap": "18px",

    // Component tokens
    "--button-radius": "10px",
    "--button-padding-x": "14px",
    "--button-padding-y": "8px",
    "--button-ghost-bg": "var(--color-bg-surface)",
    "--button-ghost-border": "var(--color-border-emphasis)",
    "--button-ghost-text": "var(--color-action-primary-strong)",
    "--button-primary-bg": "linear-gradient(180deg, #2f6cae 0%, #235684 100%)",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "0 12px 24px rgba(35, 86, 132, 0.22)",
    "--button-secondary-bg": "rgba(47, 108, 174, 0.08)",
    "--button-secondary-border": "rgba(47, 108, 174, 0.18)",
    "--button-secondary-text": "var(--color-action-primary-strong)",
    "--button-danger-bg": "linear-gradient(180deg, #cb5a41 0%, #a7402a 100%)",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "0 12px 24px rgba(167, 64, 42, 0.2)",
    "--button-danger-border": "transparent",
    "--input-bg": "#fbfcfe",
    "--input-border": "var(--color-border-emphasis)",
    "--input-focus-border": "rgba(47, 108, 174, 0.42)",
    "--input-focus-ring": "0 0 0 4px rgba(47, 108, 174, 0.08)",

    // Derived gradient tokens (extracted from main.css)
    "--brand-gradient-start": "#3c84cf",
    "--brand-gradient-end": "#20496f",
    "--color-on-brand": "#ffffff",
    "--bg-gradient-accent-start": "#f8fbfe",
    "--bg-gradient-accent-end": "#eef4fb",
    "--bg-gradient-warning-start": "#fff9f1",
    "--bg-gradient-warning-end": "#fffdf8",
    "--bg-gradient-alert-start": "#fff6f2",
    "--bg-gradient-alert-end": "#ffffff",
    "--state-gradient-success-start": "#2e9c68",
    "--state-gradient-success-end": "#57be8c",
    "--state-gradient-warning-start": "#c48b11",
    "--state-gradient-warning-end": "#e1b04b",
    "--state-gradient-muted-start": "#8698aa",
    "--state-gradient-muted-end": "#b7c3cf",
    "--state-gradient-info-start": "#296eb9",
    "--state-gradient-info-end": "#6ca3e1",
    "--state-gradient-danger-start": "#c2553e",
    "--state-gradient-danger-end": "#df8d7e",
    "--color-danger-strong": "#a63e29",
  },
};
