/**
 * Fresh – 清新现代主题预设
 *
 * 完全对齐 legacy-system/web 的 theme-green 视觉风格：
 * - 主色：翠绿色 #22c55e（success green）
 * - 纯白底色 + 极浅灰卡片，通透干净
 * - 大圆角、柔和阴影，现代感强
 * - 完整映射 legacy 标准 CSS 变量体系
 */

import type { ThemePreset } from "../types";

export const freshPreset: ThemePreset = {
  name: "fresh",
  baseHue: 142,
  saturationScale: 0.78,
  isDark: false,
  overrides: {
    // ═══════════════════════════════════════
    // 1. 语义化颜色 (Semantic Colors)
    // ═══════════════════════════════════════

    // Primary action (legacy green)
    "--color-action-primary": "#22c55e",
    "--color-action-primary-strong": "#16a34a",
    "--color-action-primary-soft": "rgba(34, 197, 94, 0.12)",
    "--color-action-primary-hover": "#4ade80",
    "--color-action-primary-pressed": "#15803d",
    "--color-action-primary-light": "#86efac",
    "--color-action-primary-lighter": "#bbf7d0",
    "--color-action-primary-dark": "#166534",

    // Background
    "--color-bg-page": "#ffffff",
    "--color-bg-page-muted": "#f7f7f7",
    "--color-bg-surface": "#ffffff",
    "--color-bg-surface-alt": "#f7f7f7",
    "--color-bg-surface-inverse": "#14532d",

    // Text
    "--color-text-primary": "#252525",
    "--color-text-secondary": "#595959",
    "--color-text-muted": "#8e8e8e",
    "--color-text-inverse": "#ffffff",
    "--color-text-disabled": "#bfbfbf",

    // Border
    "--color-border-default": "#ebebeb",
    "--color-border-emphasis": "#d9d9d9",
    "--color-border-light": "#e8e8e8",
    "--color-border-dark": "#bfbfbf",

    // Status
    "--color-action-success": "#22c55e",
    "--color-action-warning": "#f59e0b",
    "--color-action-danger": "#ef4444",
    "--color-action-danger-soft": "#fef2f2",
    "--color-action-info": "#1890ff",

    "--color-status-success": "#22c55e",
    "--color-status-success-soft": "#f0fdf4",
    "--color-status-warning": "#f59e0b",
    "--color-status-warning-soft": "#fffbeb",
    "--color-status-danger": "#ef4444",
    "--color-status-danger-soft": "#fef2f2",
    "--color-status-info": "#1890ff",
    "--color-status-info-soft": "#f0f9ff",

    // ═══════════════════════════════════════
    // 2. Legacy 标准 CSS 变量映射
    // ═══════════════════════════════════════

    // Primary color system (legacy standardized)
    "--primary-color": "#22c55e",
    "--primary-color-hover": "#4ade80",
    "--primary-color-pressed": "#15803d",
    "--primary-color-light": "#86efac",
    "--primary-color-lighter": "#bbf7d0",
    "--primary-color-dark": "#166534",

    // Semantic colors (legacy)
    "--success-color": "#52c41a",
    "--warning-color": "#faad14",
    "--error-color": "#ff4d4f",
    "--info-color": "#1890ff",

    // Neutral – Text
    "--text-color-primary": "#262626",
    "--text-color-secondary": "#595959",
    "--text-color-disabled": "#bfbfbf",
    "--text-color-inverse": "#ffffff",

    // Neutral – Background
    "--background-color-base": "#ffffff",
    "--background-color-light": "#fafafa",
    "--background-color-dark": "#f5f5f5",
    "--background-color-elevated": "#ffffff",

    // Neutral – Border
    "--border-color-base": "#d9d9d9",
    "--border-color-light": "#e8e8e8",
    "--border-color-dark": "#bfbfbf",

    // ═══════════════════════════════════════
    // 3. Layout tokens (清新壳层)
    // ═══════════════════════════════════════
    "--layout-sidebar-width": "300px",
    "--layout-sidebar-width-collapsed": "96px",
    "--layout-sidebar-bg": "#ffffff",
    "--layout-sidebar-bg-alt": "#f7f7f7",
    "--layout-sidebar-padding-x": "20px",
    "--layout-sidebar-padding-y": "20px",
    "--layout-topbar-height": "64px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "20px",
    "--layout-topbar-padding-y": "12px",
    "--layout-topbar-bg":
      "linear-gradient(180deg, rgba(255, 255, 255, 0.98) 0%, rgba(247, 247, 247, 0.98) 100%)",
    "--layout-topbar-border": "rgba(148, 163, 184, 0.2)",
    "--layout-topbar-shadow": "0 4px 12px rgba(15, 23, 42, 0.04)",
    "--layout-page-padding-x": "28px",
    "--layout-page-padding-y": "24px",
    "--layout-section-gap": "20px",

    // ═══════════════════════════════════════
    // 4. Component tokens (圆润柔和)
    // ═══════════════════════════════════════
    "--button-radius": "12px",
    "--button-padding-x": "16px",
    "--button-padding-y": "10px",
    "--button-ghost-bg": "#ffffff",
    "--button-ghost-border": "rgba(148, 163, 184, 0.35)",
    "--button-ghost-text": "#166534",
    "--button-primary-bg": "linear-gradient(180deg, #4ade80 0%, #22c55e 100%)",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "0 10px 24px rgba(34, 197, 94, 0.2)",
    "--button-secondary-bg": "rgba(34, 197, 94, 0.08)",
    "--button-secondary-border": "rgba(34, 197, 94, 0.18)",
    "--button-secondary-text": "#166534",
    "--button-danger-bg": "linear-gradient(180deg, #f87171 0%, #ef4444 100%)",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "0 10px 24px rgba(239, 68, 68, 0.18)",
    "--button-danger-border": "transparent",
    "--input-bg": "#ffffff",
    "--input-border": "rgba(148, 163, 184, 0.35)",
    "--input-focus-border": "rgba(34, 197, 94, 0.5)",
    "--input-focus-ring": "0 0 0 4px rgba(34, 197, 94, 0.08)",

    // ═══════════════════════════════════════
    // 5. Sidebar tokens (Soybean 风格 – 白色 sidebar + 淡紫激活态)
    // ═══════════════════════════════════════
    "--sidebar-bg": "#ffffff",
    "--sidebar-foreground": "#252525",
    "--sidebar-border": "#f0f0f0",
    "--brand-panel-bg": "transparent",
    "--brand-panel-border": "transparent",
    "--brand-panel-shadow": "none",
    "--brand-title-color": "#252525",
    "--brand-subtitle-color": "#8e8e8e",
    "--nav-group-bg": "transparent",
    "--nav-group-border": "transparent",
    "--nav-group-text": "#a1a1aa",
    "--nav-group-text-muted": "#a1a1aa",
    "--nav-group-head-bg": "#f8f8f8",
    "--nav-group-head-border": "transparent",
    "--nav-link-color": "#52525b",
    "--nav-link-border": "transparent",
    "--nav-link-hover-bg": "rgba(99, 102, 241, 0.04)",
    "--nav-link-hover-border": "transparent",
    "--nav-link-active-bg": "rgba(99, 102, 241, 0.06)",
    "--nav-link-active-border": "rgba(99, 102, 241, 0.15)",
    "--nav-link-active-shadow": "none",
    "--nav-link-icon-bg": "transparent",
    "--nav-link-icon-stroke": "#71717a",
    "--nav-link-active-icon-bg": "rgba(99, 102, 241, 0.1)",
    "--nav-link-active-icon-stroke": "#6366f1",
    "--nav-count-bg": "rgba(0, 0, 0, 0.06)",
    "--nav-count-color": "#71717a",
    "--nav-arrow-color": "#a1a1aa",
    "--topbar-breadcrumb-hover-bg": "rgba(99, 102, 241, 0.08)",
    "--topbar-hover-accent-border": "rgba(99, 102, 241, 0.3)",
    "--topbar-hover-accent-shadow": "0 4px 12px rgba(99, 102, 241, 0.1)",
    "--topbar-action-danger-hover-border": "rgba(191, 74, 49, 0.18)",
    "--topbar-action-danger-hover-bg": "rgba(191, 74, 49, 0.08)",
    "--topbar-action-danger-hover-color": "#dc2626",

    // Breadcrumb tokens
    "--breadcrumb-color": "var(--color-primary)",
    "--breadcrumb-hover-color": "var(--color-primary-strong)",
    "--breadcrumb-current-color": "var(--color-text-primary)",

    // ═══════════════════════════════════════
    // 6. Derived gradient tokens
    // ═══════════════════════════════════════
    "--brand-gradient-start": "#4ade80",
    "--brand-gradient-end": "#16a34a",
    "--color-on-brand": "#ffffff",
    "--bg-gradient-accent-start": "#f0fdf4",
    "--bg-gradient-accent-end": "#bbf7d0",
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
    "--state-gradient-info-start": "#1890ff",
    "--state-gradient-info-end": "#38bdf8",
    "--state-gradient-danger-start": "#ef4444",
    "--state-gradient-danger-end": "#f87171",
    "--color-danger-strong": "#dc2626",

    // ═══════════════════════════════════════
    // 6. Radius overrides (更大圆角)
    // ═══════════════════════════════════════
    "--radius-xl": "24px",
    "--radius-lg": "18px",
    "--radius-md": "14px",
    "--radius-sm": "10px",
    "--border-radius-none": "0",
    "--border-radius-sm": "2px",
    "--border-radius-base": "4px",
    "--border-radius-md": "6px",
    "--border-radius-lg": "8px",
    "--border-radius-xl": "12px",
    "--border-radius-full": "9999px",

    // ═══════════════════════════════════════
    // 7. Shadow overrides (柔和阴影)
    // ═══════════════════════════════════════
    "--shadow-panel": "0 12px 40px rgba(15, 23, 42, 0.06)",
    "--shadow-soft": "0 6px 20px rgba(15, 23, 42, 0.04)",
    "--shadow-sm": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
    "--shadow-base": "0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)",
    "--shadow-md": "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
    "--shadow-lg": "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)",
    "--shadow-xl": "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)",

    // ═══════════════════════════════════════
    // 8. Spacing system (legacy)
    // ═══════════════════════════════════════
    "--spacing-xs": "4px",
    "--spacing-sm": "8px",
    "--spacing-md": "16px",
    "--spacing-lg": "24px",
    "--spacing-xl": "32px",
    "--spacing-xxl": "48px",

    // ═══════════════════════════════════════
    // 9. Typography system (legacy)
    // ═══════════════════════════════════════
    "--font-size-xs": "12px",
    "--font-size-sm": "14px",
    "--font-size-base": "16px",
    "--font-size-lg": "18px",
    "--font-size-xl": "20px",
    "--font-size-2xl": "24px",
    "--font-size-3xl": "30px",
    "--font-weight-normal": "400",
    "--font-weight-medium": "500",
    "--font-weight-semibold": "600",
    "--font-weight-bold": "700",
    "--line-height-tight": "1.25",
    "--line-height-normal": "1.5",
    "--line-height-relaxed": "1.75",

    // ═══════════════════════════════════════
    // 10. Chart colors (legacy)
    // ═══════════════════════════════════════
    "--chart-1": "#22c55e",
    "--chart-2": "#06b6d4",
    "--chart-3": "#3b82f6",
    "--chart-4": "#84cc16",
    "--chart-5": "#eab308",

    // ═══════════════════════════════════════
    // 11. Sidebar / Card / Popover / Modal (legacy theme.scss mapping)
    // ═══════════════════════════════════════
    "--sidebar": "#fafafa",
    "--sidebar-primary": "#22c55e",
    "--sidebar-primary-foreground": "#f0fdf4",
    "--sidebar-accent": "#f7f7f7",
    "--sidebar-accent-foreground": "#343434",
    "--sidebar-ring": "#22c55e",

    "--card": "#ffffff",
    "--card-foreground": "#252525",
    "--popover": "#ffffff",
    "--popover-foreground": "#252525",
    "--primary": "#22c55e",
    "--primary-foreground": "#052e16",
    "--secondary": "#f7f7f7",
    "--secondary-foreground": "#343434",
    "--muted": "#f7f7f7",
    "--muted-foreground": "#8e8e8e",
    "--accent": "#f7f7f7",
    "--accent-foreground": "#343434",
    "--destructive": "#ef4444",
    "--input": "#ebebeb",
    "--ring": "#22c55e",
    "--radius": "0.625rem",

    // ═══════════════════════════════════════
    // 12. Z-index system (legacy)
    // ═══════════════════════════════════════
    "--z-dropdown": "1000",
    "--z-sticky": "1020",
    "--z-fixed": "1030",
    "--z-modal-backdrop": "1040",
    "--z-modal": "1050",
    "--z-popover": "1060",
    "--z-tooltip": "1070",
    "--z-toast": "1080",

    // ═══════════════════════════════════════
    // 13. Transition tokens (legacy)
    // ═══════════════════════════════════════
    "--transition-fast": "150ms ease-in-out",
    "--transition-normal": "250ms ease-in-out",
    "--transition-slow": "350ms ease-in-out",
  },
};
