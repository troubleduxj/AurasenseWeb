/**
 * Fresh – Soybean Admin 风格主题预设
 *
 * 对齐 Soybean Admin 默认主题视觉风格：
 * - 主色：蓝紫色 #646cff（Soybean 默认主题色）
 * - 布局背景 #f7fafc + 容器纯白
 * - 紧凑圆角 6px、淡雅阴影
 * - 白色 sidebar + 淡紫激活态
 * - 完整映射 legacy 标准 CSS 变量体系
 */

import type { ThemePreset } from "../types";

export const freshPreset: ThemePreset = {
  name: "fresh",
  baseHue: 245,
  saturationScale: 0.72,
  isDark: false,
  overrides: {
    // ═══════════════════════════════════════
    // 1. 语义化颜色 (Semantic Colors)
    // ═══════════════════════════════════════

    // Primary action (Soybean purple-blue)
    "--color-action-primary": "#646cff",
    "--color-action-primary-strong": "#4f46e5",
    "--color-action-primary-soft": "rgba(100, 108, 255, 0.12)",
    "--color-action-primary-hover": "#818cf8",
    "--color-action-primary-pressed": "#4338ca",
    "--color-action-primary-light": "#a5b4fc",
    "--color-action-primary-lighter": "#c7d2fe",
    "--color-action-primary-dark": "#3730a3",

    // Background
    "--color-bg-page": "#f7fafc",
    "--color-bg-page-muted": "#f0f4f8",
    "--color-bg-surface": "#ffffff",
    "--color-bg-surface-alt": "#f7fafc",
    "--color-bg-surface-inverse": "#312e81",

    // Text
    "--color-text-primary": "#1f1f1f",
    "--color-text-secondary": "#4b5563",
    "--color-text-muted": "#9ca3af",
    "--color-text-inverse": "#ffffff",
    "--color-text-disabled": "#d1d5db",

    // Border
    "--color-border-default": "#e5e7eb",
    "--color-border-emphasis": "#d1d5db",
    "--color-border-light": "#f3f4f6",
    "--color-border-dark": "#9ca3af",

    // Status
    "--color-action-success": "#52c41a",
    "--color-action-warning": "#faad14",
    "--color-action-danger": "#f5222d",
    "--color-action-danger-soft": "#fef2f2",
    "--color-action-info": "#2080f0",

    "--color-status-success": "#52c41a",
    "--color-status-success-soft": "#f0fdf4",
    "--color-status-warning": "#faad14",
    "--color-status-warning-soft": "#fffbeb",
    "--color-status-danger": "#f5222d",
    "--color-status-danger-soft": "#fef2f2",
    "--color-status-info": "#2080f0",
    "--color-status-info-soft": "#f0f9ff",

    // ═══════════════════════════════════════
    // 2. Legacy 标准 CSS 变量映射
    // ═══════════════════════════════════════

    // Primary color system (Soybean standardized)
    "--primary-color": "#646cff",
    "--primary-color-hover": "#818cf8",
    "--primary-color-pressed": "#4338ca",
    "--primary-color-light": "#a5b4fc",
    "--primary-color-lighter": "#c7d2fe",
    "--primary-color-dark": "#3730a3",

    // Semantic colors (Soybean)
    "--success-color": "#52c41a",
    "--warning-color": "#faad14",
    "--error-color": "#f5222d",
    "--info-color": "#2080f0",

    // Neutral – Text
    "--text-color-primary": "#1f1f1f",
    "--text-color-secondary": "#4b5563",
    "--text-color-disabled": "#d1d5db",
    "--text-color-inverse": "#ffffff",

    // Neutral – Background
    "--background-color-base": "#ffffff",
    "--background-color-light": "#f7fafc",
    "--background-color-dark": "#f0f4f8",
    "--background-color-elevated": "#ffffff",

    // Neutral – Border
    "--border-color-base": "#e5e7eb",
    "--border-color-light": "#f3f4f6",
    "--border-color-dark": "#d1d5db",

    // ═══════════════════════════════════════
    // 3. Layout tokens (Soybean 紧凑壳层)
    // ═══════════════════════════════════════
    "--layout-sidebar-width": "220px",
    "--layout-sidebar-width-collapsed": "64px",
    "--layout-sidebar-bg": "#ffffff",
    "--layout-sidebar-bg-alt": "#f7fafc",
    "--layout-sidebar-padding-x": "12px",
    "--layout-sidebar-padding-y": "12px",
    "--layout-topbar-height": "56px",
    "--layout-topbar-sticky-top": "0",
    "--layout-topbar-padding-x": "16px",
    "--layout-topbar-padding-y": "8px",
    "--layout-topbar-bg": "#ffffff",
    "--layout-topbar-border": "#f0f0f0",
    "--layout-topbar-shadow": "0 1px 2px rgba(0, 21, 41, 0.08)",
    "--layout-page-padding-x": "24px",
    "--layout-page-padding-y": "20px",
    "--layout-section-gap": "16px",

    // ═══════════════════════════════════════
    // 4. Component tokens (紧凑圆角)
    // ═══════════════════════════════════════
    "--button-radius": "6px",
    "--button-padding-x": "14px",
    "--button-padding-y": "8px",
    "--button-ghost-bg": "#ffffff",
    "--button-ghost-border": "#e5e7eb",
    "--button-ghost-text": "#4f46e5",
    "--button-primary-bg": "#646cff",
    "--button-primary-text": "#ffffff",
    "--button-primary-shadow": "none",
    "--button-secondary-bg": "rgba(100, 108, 255, 0.08)",
    "--button-secondary-border": "rgba(100, 108, 255, 0.18)",
    "--button-secondary-text": "#4f46e5",
    "--button-danger-bg": "#f5222d",
    "--button-danger-text": "#ffffff",
    "--button-danger-shadow": "none",
    "--button-danger-border": "transparent",
    "--input-bg": "#ffffff",
    "--input-border": "#e5e7eb",
    "--input-focus-border": "rgba(100, 108, 255, 0.5)",
    "--input-focus-ring": "0 0 0 3px rgba(100, 108, 255, 0.08)",

    // ═══════════════════════════════════════
    // 5. Sidebar tokens (Soybean 风格 – 白色 sidebar + 淡紫激活态)
    // ═══════════════════════════════════════
    "--sidebar-bg": "#ffffff",
    "--sidebar-foreground": "#1f1f1f",
    "--sidebar-border": "#f0f0f0",
    "--brand-panel-bg": "transparent",
    "--brand-panel-border": "transparent",
    "--brand-panel-shadow": "none",
    "--brand-title-color": "#1f1f1f",
    "--brand-subtitle-color": "#9ca3af",
    "--nav-group-bg": "transparent",
    "--nav-group-border": "transparent",
    "--nav-group-text": "#9ca3af",
    "--nav-group-text-muted": "#9ca3af",
    "--nav-group-head-bg": "transparent",
    "--nav-group-head-border": "transparent",
    "--nav-link-color": "#4b5563",
    "--nav-link-border": "transparent",
    "--nav-link-hover-bg": "rgba(100, 108, 255, 0.04)",
    "--nav-link-hover-border": "transparent",
    "--nav-link-active-bg": "rgba(100, 108, 255, 0.08)",
    "--nav-link-active-border": "rgba(100, 108, 255, 0.2)",
    "--nav-link-active-shadow": "none",
    "--nav-link-icon-bg": "transparent",
    "--nav-link-icon-stroke": "#6b7280",
    "--nav-link-active-icon-bg": "rgba(100, 108, 255, 0.12)",
    "--nav-link-active-icon-stroke": "#6366f1",
    "--nav-count-bg": "rgba(0, 0, 0, 0.04)",
    "--nav-count-color": "#6b7280",
    "--nav-arrow-color": "#9ca3af",
    "--topbar-breadcrumb-hover-bg": "rgba(100, 108, 255, 0.06)",
    "--topbar-hover-accent-border": "rgba(100, 108, 255, 0.3)",
    "--topbar-hover-accent-shadow": "none",
    "--topbar-action-danger-hover-border": "rgba(245, 34, 45, 0.18)",
    "--topbar-action-danger-hover-bg": "rgba(245, 34, 45, 0.06)",
    "--topbar-action-danger-hover-color": "#dc2626",

    // Breadcrumb tokens
    "--breadcrumb-color": "var(--color-primary)",
    "--breadcrumb-hover-color": "var(--color-primary-strong)",
    "--breadcrumb-current-color": "var(--color-text-primary)",

    // ═══════════════════════════════════════
    // 6. Derived gradient tokens
    // ═══════════════════════════════════════
    "--brand-gradient-start": "#818cf8",
    "--brand-gradient-end": "#4f46e5",
    "--color-on-brand": "#ffffff",
    "--bg-gradient-accent-start": "#eef2ff",
    "--bg-gradient-accent-end": "#c7d2fe",
    "--bg-gradient-warning-start": "#fffbeb",
    "--bg-gradient-warning-end": "#fef3c7",
    "--bg-gradient-alert-start": "#fef2f2",
    "--bg-gradient-alert-end": "#ffffff",
    "--state-gradient-success-start": "#52c41a",
    "--state-gradient-success-end": "#73d13d",
    "--state-gradient-warning-start": "#faad14",
    "--state-gradient-warning-end": "#ffc53d",
    "--state-gradient-muted-start": "#9ca3af",
    "--state-gradient-muted-end": "#d1d5db",
    "--state-gradient-info-start": "#2080f0",
    "--state-gradient-info-end": "#4096ff",
    "--state-gradient-danger-start": "#f5222d",
    "--state-gradient-danger-end": "#ff4d4f",
    "--color-danger-strong": "#cf1322",

    // ═══════════════════════════════════════
    // 6. Radius overrides (紧凑圆角)
    // ═══════════════════════════════════════
    "--radius-xl": "16px",
    "--radius-lg": "12px",
    "--radius-md": "8px",
    "--radius-sm": "6px",
    "--border-radius-none": "0",
    "--border-radius-sm": "2px",
    "--border-radius-base": "4px",
    "--border-radius-md": "6px",
    "--border-radius-lg": "8px",
    "--border-radius-xl": "10px",
    "--border-radius-full": "9999px",

    // ═══════════════════════════════════════
    // 7. Shadow overrides (淡雅阴影)
    // ═══════════════════════════════════════
    "--shadow-panel": "0 4px 12px rgba(0, 21, 41, 0.08)",
    "--shadow-soft": "0 2px 8px rgba(0, 21, 41, 0.05)",
    "--shadow-sm": "0 1px 2px rgba(0, 0, 0, 0.05)",
    "--shadow-base": "0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.06)",
    "--shadow-md": "0 4px 6px rgba(0, 0, 0, 0.07)",
    "--shadow-lg": "0 10px 15px rgba(0, 0, 0, 0.05)",
    "--shadow-xl": "0 20px 25px rgba(0, 0, 0, 0.04)",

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
