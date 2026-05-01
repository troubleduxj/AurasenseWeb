/**
 * Component Tokens – 组件级视觉变量
 *
 * 覆盖 Card、Modal、Table、Tag、Banner、Tooltip、Toast 等核心组件。
 * 这些 Token 在预设中通过 overrides 层覆盖，实现主题级组件样式统一。
 */

export interface ComponentTokens {
  /* ── Card ── */
  "card-radius": string;
  "card-bg": string;
  "card-border": string;
  "card-shadow": string;
  "card-padding": string;
  "card-accent-bg": string;
  "card-warning-bg": string;
  "card-danger-bg": string;
  "card-success-bg": string;
  "card-alert-bg": string;
  "card-header-padding": string;
  "card-header-border": string;
  "card-footer-padding": string;
  "card-footer-border": string;

  /* ── Panel ── */
  "panel-radius": string;
  "panel-bg": string;
  "panel-border": string;
  "panel-shadow": string;
  "panel-padding": string;
  "panel-soft-bg": string;
  "panel-soft-shadow": string;

  /* ── Modal / Dialog ── */
  "modal-radius": string;
  "modal-bg": string;
  "modal-border": string;
  "modal-shadow": string;
  "modal-overlay-bg": string;
  "modal-padding": string;
  "modal-header-padding": string;
  "modal-header-border": string;
  "modal-footer-padding": string;
  "modal-footer-border": string;
  "modal-max-width": string;

  /* ── Table ── */
  "table-header-bg": string;
  "table-header-text": string;
  "table-header-border": string;
  "table-row-border": string;
  "table-row-hover-bg": string;
  "table-row-selected-bg": string;
  "table-cell-padding": string;
  "table-stripe-bg": string;

  /* ── Tag / Pill ── */
  "tag-radius": string;
  "tag-padding-x": string;
  "tag-padding-y": string;
  "tag-font-size": string;
  "tag-font-weight": string;
  "tag-default-bg": string;
  "tag-default-text": string;
  "tag-default-border": string;
  "tag-primary-bg": string;
  "tag-primary-text": string;
  "tag-success-bg": string;
  "tag-success-text": string;
  "tag-warning-bg": string;
  "tag-warning-text": string;
  "tag-danger-bg": string;
  "tag-danger-text": string;
  "tag-active-ring": string;

  /* ── Banner / Alert ── */
  "banner-radius": string;
  "banner-padding": string;
  "banner-info-bg": string;
  "banner-info-text": string;
  "banner-info-border": string;
  "banner-success-bg": string;
  "banner-success-text": string;
  "banner-success-border": string;
  "banner-warning-bg": string;
  "banner-warning-text": string;
  "banner-warning-border": string;
  "banner-danger-bg": string;
  "banner-danger-text": string;
  "banner-danger-border": string;
  "banner-soft-ring": string;

  /* ── Tooltip ── */
  "tooltip-radius": string;
  "tooltip-bg": string;
  "tooltip-text": string;
  "tooltip-padding": string;
  "tooltip-font-size": string;
  "tooltip-shadow": string;

  /* ── Toast / Notification ── */
  "toast-radius": string;
  "toast-bg": string;
  "toast-border": string;
  "toast-shadow": string;
  "toast-padding": string;
  "toast-icon-size": string;

  /* ── Forms / Input Shell ── */
  "input-padding": string;
  "input-radius": string;
  "checkbox-padding": string;
  "checkbox-radius": string;
  "checkbox-bg": string;

  /* ── Upload ── */
  "uploader-padding": string;
  "uploader-radius": string;
  "uploader-item-padding": string;
  "uploader-item-radius": string;
}

/** 默认组件 Token（与当前 main.css 组件样式对齐） */
export const defaultComponentTokens: ComponentTokens = {
  /* Card */
  "card-radius": "var(--radius-lg, 20px)",
  "card-bg": "var(--color-bg-surface, #ffffff)",
  "card-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "card-shadow": "var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08))",
  "card-padding": "24px",
  "card-accent-bg":
    "radial-gradient(circle at top right, rgba(61, 122, 190, 0.16), transparent 34%), linear-gradient(180deg, var(--bg-gradient-accent-start) 0%, var(--bg-gradient-accent-end) 100%)",
  "card-warning-bg":
    "radial-gradient(circle at top right, rgba(237, 159, 41, 0.14), transparent 34%), linear-gradient(180deg, var(--bg-gradient-warning-start) 0%, var(--bg-gradient-warning-end) 100%)",
  "card-danger-bg":
    "radial-gradient(circle at top right, rgba(191, 74, 49, 0.14), transparent 34%), linear-gradient(180deg, rgba(255, 248, 244, 0.98) 0%, rgba(255, 255, 255, 0.98) 100%)",
  "card-success-bg":
    "radial-gradient(circle at top right, rgba(28, 124, 77, 0.14), transparent 34%), linear-gradient(180deg, rgba(247, 253, 249, 0.98) 0%, rgba(255, 255, 255, 0.98) 100%)",
  "card-alert-bg":
    "radial-gradient(circle at top right, rgba(228, 112, 83, 0.15), transparent 34%), linear-gradient(180deg, var(--bg-gradient-alert-start) 0%, var(--bg-gradient-alert-end) 100%)",
  "card-header-padding": "0 0 14px",
  "card-header-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "card-footer-padding": "14px 0 0",
  "card-footer-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",

  /* Panel */
  "panel-radius": "var(--radius-lg, 20px)",
  "panel-bg": "var(--color-bg-surface, #ffffff)",
  "panel-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "panel-shadow": "var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08))",
  "panel-padding": "24px",
  "panel-soft-bg": "var(--color-bg-surface-alt, #f7f9fc)",
  "panel-soft-shadow": "var(--shadow-soft, 0 10px 30px rgba(10, 32, 52, 0.05))",

  /* Modal */
  "modal-radius": "var(--radius-xl, 26px)",
  "modal-bg": "var(--color-bg-surface, #ffffff)",
  "modal-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "modal-shadow": "var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08))",
  "modal-overlay-bg": "rgba(10, 20, 34, 0.45)",
  "modal-padding": "24px",
  "modal-header-padding": "0 0 18px",
  "modal-header-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "modal-footer-padding": "14px 0 0",
  "modal-footer-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "modal-max-width": "560px",

  /* Table */
  "table-header-bg": "transparent",
  "table-header-text": "var(--color-text-muted, #607286)",
  "table-header-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "table-row-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "table-row-hover-bg": "var(--color-bg-surface-alt, #f7f9fc)",
  "table-row-selected-bg": "var(--color-action-primary-soft, rgba(61, 122, 190, 0.14))",
  "table-cell-padding": "10px 12px",
  "table-stripe-bg": "var(--color-bg-page-muted, #f3f6fa)",

  /* Tag */
  "tag-radius": "999px",
  "tag-padding-x": "10px",
  "tag-padding-y": "4px",
  "tag-font-size": "12px",
  "tag-font-weight": "700",
  "tag-default-bg": "var(--color-bg-surface-alt, #f7f9fc)",
  "tag-default-text": "var(--color-text-secondary, #607286)",
  "tag-default-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "tag-primary-bg": "var(--color-action-primary-soft, rgba(61, 122, 190, 0.14))",
  "tag-primary-text": "var(--color-action-primary-strong, #1d4f82)",
  "tag-success-bg": "var(--color-status-success-soft, #e5f5ec)",
  "tag-success-text": "var(--color-status-success, #1c7c4d)",
  "tag-warning-bg": "var(--color-status-warning-soft, #fff3dc)",
  "tag-warning-text": "var(--color-status-warning, #b27407)",
  "tag-danger-bg": "var(--color-status-danger-soft, #fdebe6)",
  "tag-danger-text": "var(--color-status-danger, #bf4a31)",
  "tag-active-ring": "color-mix(in srgb, var(--color-action-primary) 18%, transparent)",

  /* Banner */
  "banner-radius": "var(--radius-lg, 20px)",
  "banner-padding": "14px 18px",
  "banner-info-bg": "var(--color-status-info-soft, #e8f1ff)",
  "banner-info-text": "var(--color-status-info, #2665b2)",
  "banner-info-border": "rgba(38, 101, 178, 0.16)",
  "banner-success-bg": "var(--color-status-success-soft, #e5f5ec)",
  "banner-success-text": "var(--color-status-success, #1c7c4d)",
  "banner-success-border": "rgba(28, 124, 77, 0.16)",
  "banner-warning-bg": "var(--color-status-warning-soft, #fff3dc)",
  "banner-warning-text": "var(--color-status-warning, #b27407)",
  "banner-warning-border": "rgba(178, 116, 7, 0.14)",
  "banner-danger-bg": "var(--color-status-danger-soft, #fdebe6)",
  "banner-danger-text": "var(--color-status-danger, #bf4a31)",
  "banner-danger-border": "rgba(191, 74, 49, 0.12)",
  "banner-soft-ring": "var(--shadow-soft, 0 10px 30px rgba(10, 32, 52, 0.05))",

  /* Tooltip */
  "tooltip-radius": "10px",
  "tooltip-bg": "var(--color-bg-surface-inverse, #0e2235)",
  "tooltip-text": "var(--color-text-inverse, #ecf3fa)",
  "tooltip-padding": "8px 12px",
  "tooltip-font-size": "12px",
  "tooltip-shadow": "var(--shadow-soft, 0 10px 30px rgba(10, 32, 52, 0.05))",

  /* Toast */
  "toast-radius": "var(--radius-lg, 20px)",
  "toast-bg": "var(--color-bg-surface, #ffffff)",
  "toast-border": "var(--color-border-default, rgba(22, 44, 66, 0.12))",
  "toast-shadow": "var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08))",
  "toast-padding": "14px 18px",
  "toast-icon-size": "20px",

  /* Forms */
  "input-padding": "10px 12px",
  "input-radius": "14px",
  "checkbox-padding": "14px 16px",
  "checkbox-radius": "14px",
  "checkbox-bg": "var(--color-bg-surface-alt, #f7f9fc)",

  /* Upload */
  "uploader-padding": "32px 24px",
  "uploader-radius": "var(--radius-lg, 20px)",
  "uploader-item-padding": "10px 12px",
  "uploader-item-radius": "var(--radius-sm, 12px)",
};

/** 将 ComponentTokens 扁平化为 CSS 变量映射 */
export function componentTokensToCssVars(tokens: ComponentTokens): Record<string, string> {
  const vars: Record<string, string> = {};
  for (const [key, value] of Object.entries(tokens)) {
    vars[`--${key}`] = value;
  }
  return vars;
}
