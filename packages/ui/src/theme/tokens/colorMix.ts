/**
 * Color Mix 辅助函数
 *
 * 将当前主题中常见的 `rgba(R, G, B, alpha)` 硬编码模式替换为
 * 基于 CSS `color-mix()` 的动态生成，使半透明色能随主题色自动变化。
 *
 * 生成格式：`color-mix(in oklch, <base-color> <percentage>%, transparent)`
 */

/**
 * 生成基于主色的半透明混合色。
 *
 * @param baseVar 基础 CSS 变量名，如 `--color-primary-500`
 * @param percentage 不透明百分比 (0-100)
 * @returns CSS color-mix() 表达式
 *
 * @example
 *   mix("--color-primary-500", 8)  // "color-mix(in oklch, var(--color-primary-500) 8%, transparent)"
 */
export function mix(baseVar: string, percentage: number): string {
  return `color-mix(in oklch, var(${baseVar}) ${percentage}%, transparent)`;
}

/**
 * 快捷：主色半透明混合。
 *
 * @example
 *   primaryMix(8)   // 主色 8% 不透明
 *   primaryMix(14)  // 主色 14% 不透明
 */
export function primaryMix(percentage: number): string {
  return mix("--color-action-primary", percentage);
}

/**
 * 快捷：危险色半透明混合。
 */
export function dangerMix(percentage: number): string {
  return mix("--color-action-danger", percentage);
}

/**
 * 快捷：成功色半透明混合。
 */
export function successMix(percentage: number): string {
  return mix("--color-action-success", percentage);
}

/**
 * 快捷：文本色半透明混合。
 *
 * 用于边框、分割线等需要随文本颜色变化的场景。
 */
export function textMix(percentage: number): string {
  return mix("--color-text-primary", percentage);
}

/**
 * 快捷：边框色半透明混合（基于当前 border token）。
 */
export function borderMix(percentage: number): string {
  return mix("--color-border-emphasis", percentage);
}

/**
 * 生成一组常用的半透明 Token。
 *
 * 输出可直接用于 preset.overrides 中，替代硬编码的 rgba 值。
 */
export function generateMixTokens(): Record<string, string> {
  return {
    "--mix-primary-8": primaryMix(8),
    "--mix-primary-10": primaryMix(10),
    "--mix-primary-14": primaryMix(14),
    "--mix-primary-18": primaryMix(18),
    "--mix-primary-32": primaryMix(32),
    "--mix-primary-42": primaryMix(42),
    "--mix-danger-8": dangerMix(8),
    "--mix-danger-10": dangerMix(10),
    "--mix-danger-14": dangerMix(14),
    "--mix-danger-18": dangerMix(18),
    "--mix-danger-48": dangerMix(48),
    "--mix-success-8": successMix(8),
    "--mix-success-14": successMix(14),
    "--mix-success-16": successMix(16),
    "--mix-text-8": textMix(8),
    "--mix-text-12": textMix(12),
    "--mix-text-22": textMix(22),
    "--mix-border-8": borderMix(8),
    "--mix-border-12": borderMix(12),
  };
}
