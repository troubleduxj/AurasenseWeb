/**
 * 间距、圆角、动效、字体等物理 Token
 *
 * 这些 Token 不随主题颜色变化，但可随「紧凑/舒适」密度模式变化。
 */

export interface SpacingTokens {
  /* ── 字体 ── */
  "font-ui": string;

  /* ── 间距 ── */
  "space-2xs": string;
  "space-xs": string;
  "space-sm": string;
  "space-md": string;
  "space-lg": string;
  "space-xl": string;
  "space-2xl": string;

  /* ── 圆角 ── */
  "radius-pill": string;
  "radius-sm": string;
  "radius-md": string;
  "radius-lg": string;
  "radius-xl": string;

  /* ── 动效 ── */
  "motion-fast": string;
  "motion-medium": string;

  /* ── 阴影 ── */
  "shadow-soft": string;
  "shadow-panel": string;
}

/** 默认间距 Token（与当前 main.css 完全一致） */
export const defaultSpacingTokens: SpacingTokens = {
  "font-ui": '"Bahnschrift", "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif',
  "space-2xs": "8px",
  "space-xs": "10px",
  "space-sm": "12px",
  "space-md": "14px",
  "space-lg": "16px",
  "space-xl": "18px",
  "space-2xl": "24px",
  "radius-pill": "999px",
  "radius-sm": "12px",
  "radius-md": "16px",
  "radius-lg": "20px",
  "radius-xl": "26px",
  "motion-fast": "120ms ease",
  "motion-medium": "180ms ease",
  "shadow-soft": "0 10px 30px rgba(10, 32, 52, 0.05)",
  "shadow-panel": "0 18px 50px rgba(10, 32, 52, 0.08)",
};

/** 紧凑模式间距 Token */
export const compactSpacingTokens: SpacingTokens = {
  ...defaultSpacingTokens,
  "space-2xs": "4px",
  "space-xs": "6px",
  "space-sm": "8px",
  "space-md": "10px",
  "space-lg": "12px",
  "space-xl": "14px",
  "space-2xl": "18px",
  "radius-sm": "8px",
  "radius-md": "10px",
  "radius-lg": "14px",
  "radius-xl": "18px",
};

/** 舒适模式间距 Token（更宽松的间距） */
export const comfortableSpacingTokens: SpacingTokens = {
  ...defaultSpacingTokens,
  "space-2xs": "12px",
  "space-xs": "14px",
  "space-sm": "16px",
  "space-md": "18px",
  "space-lg": "22px",
  "space-xl": "26px",
  "space-2xl": "32px",
  "radius-sm": "14px",
  "radius-md": "18px",
  "radius-lg": "24px",
  "radius-xl": "30px",
};

/**
 * 将 SpacingTokens 扁平化为 CSS 变量映射。
 */
export function spacingTokensToCssVars(tokens: SpacingTokens): Record<string, string> {
  const vars: Record<string, string> = {};
  for (const [key, value] of Object.entries(tokens)) {
    vars[`--${key}`] = value;
  }
  return vars;
}
