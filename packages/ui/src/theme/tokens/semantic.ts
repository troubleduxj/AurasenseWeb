/**
 * 语义色自动映射层
 *
 * 从 OKLCH 色板自动推导语义 Token，实现：
 * - 修改 baseHue 后，整个主题颜色基调自动跟随变化
 * - 减少预设中 70%+ 的颜色 override
 * - 保持预设 override 只覆盖需要精细调校的特殊值
 */

import type { Palette } from "./colors";
import type { ThemeTokens } from "../types";

/** Hex → rgba 转换 */
function toRgba(hex: string, alpha: number): string {
  const clean = hex.replace("#", "");
  const bigint = parseInt(clean, 16);
  const r = (bigint >> 16) & 255;
  const g = (bigint >> 8) & 255;
  const b = bigint & 255;
  return `rgba(${r}, ${g}, ${b}, ${alpha})`;
}

/**
 * 根据色板生成语义化 Token。
 *
 * 语义色自动从色板映射，背景/文字/边框基于主色的极浅色阶推导。
 */
export function generateSemanticTokens(palette: Palette, isDark: boolean): ThemeTokens {
  return {
    // ── 动作色 ──
    "--color-action-primary": palette.primary[500],
    "--color-action-primary-strong": palette.primary[600],
    "--color-action-primary-soft": toRgba(palette.primary[500], 0.12),
    "--color-action-primary-hover": palette.primary[400],
    "--color-action-primary-pressed": palette.primary[700],

    "--color-action-success": palette.success[500],
    "--color-action-success-soft": toRgba(palette.success[500], 0.12),
    "--color-action-warning": palette.warning[500],
    "--color-action-warning-soft": toRgba(palette.warning[500], 0.12),
    "--color-action-danger": palette.danger[500],
    "--color-action-danger-soft": toRgba(palette.danger[500], 0.12),
    "--color-action-info": palette.info[500],

    // ── 状态色 ──
    "--color-status-success": palette.success[500],
    "--color-status-success-soft": toRgba(palette.success[500], 0.12),
    "--color-status-warning": palette.warning[500],
    "--color-status-warning-soft": toRgba(palette.warning[500], 0.12),
    "--color-status-danger": palette.danger[500],
    "--color-status-danger-soft": toRgba(palette.danger[500], 0.12),
    "--color-status-info": palette.info[500],
    "--color-status-info-soft": toRgba(palette.info[500], 0.12),

    // ── 背景色（基于主色的极浅色阶或暗色反转） ──
    "--color-bg-page": isDark ? "#0a0f1a" : palette.primary[50],
    "--color-bg-surface": isDark ? "#111827" : "#ffffff",
    "--color-bg-surface-alt": isDark ? "#151e2e" : palette.primary[50],
    "--color-bg-surface-inverse": isDark ? "#e8ecf1" : "#0e2235",
    "--color-bg-page-muted": isDark ? "#0e1524" : "#f3f6fa",

    // ── 文字色（中性色，不随主色变） ──
    "--color-text-primary": isDark ? "#e2e8f0" : "#1f1f1f",
    "--color-text-secondary": isDark ? "#94a3b8" : "#4b5563",
    "--color-text-muted": isDark ? "#64748b" : "#9ca3af",
    "--color-text-inverse": isDark ? "#0a0f1a" : "#ffffff",
    "--color-text-disabled": isDark ? "#475569" : "#d1d5db",

    // ── 边框色 ──
    "--color-border-default": isDark ? "rgba(148, 163, 184, 0.12)" : "rgba(22, 44, 66, 0.12)",
    "--color-border-emphasis": isDark ? "rgba(148, 163, 184, 0.22)" : "rgba(22, 44, 66, 0.22)",
    "--color-border-light": isDark ? "rgba(148, 163, 184, 0.06)" : "#f3f4f6",
    "--color-border-dark": isDark ? "#475569" : "#9ca3af",
  };
}
