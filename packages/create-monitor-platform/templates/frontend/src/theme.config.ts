/**
 * 插件主题配置模板
 *
 * 插件开发者可通过此文件声明：
 * 1. 自定义主题预设（扩展平台默认色板）
 * 2. Token 覆盖（只覆盖特定变量，不影响其他）
 * 3. 组件级样式注入
 *
 * 用法：
 *   import { registerPreset } from "@monitor-platform/ui";
 *   import pluginTheme from "./theme.config";
 *   registerPreset(pluginTheme.preset);
 */

// 当插件作为 monorepo 成员时，可改为：
// import type { ThemePreset } from "@monitor-platform/ui";
// 否则使用内联类型定义：
interface ThemePreset {
  name: string;
  baseHue: number;
  saturationScale: number;
  isDark: boolean;
  overrides?: Record<string, string>;
}

/**
 * 插件自定义预设。
 *
 * 建议：
 * - 保持 baseHue 在平台主色附近（±30°），确保视觉统一
 * - 只覆盖必要 Token，其余继承平台默认值
 * - 预设名使用 `插件名:风格名` 格式，避免冲突
 */
export const pluginPreset: ThemePreset = {
  name: "my-plugin:default",
  baseHue: 200, // 偏青的蓝，与平台工业蓝协调
  saturationScale: 0.8,
  isDark: false,
  overrides: {
    // 只覆盖插件特有的语义 Token
    "--my-plugin-accent": "#3b9dd8",
    "--my-plugin-accent-soft": "rgba(59, 157, 216, 0.12)",
  },
};

/**
 * Token 覆盖映射（运行时注入）。
 *
 * 用于根据业务状态动态调整主题，如：
 * - 告警级别对应的颜色强度
 * - 不同租户的品牌色微调
 */
export const tokenOverrides: Record<string, string> = {
  // 示例：插件特定的卡片背景
  // "--card-bg-special": "linear-gradient(180deg, #f0f9ff, #e0f2fe)",
};

/**
 * 主题配置导出。
 *
 * 平台会在插件注册时自动读取并应用。
 */
export default {
  preset: pluginPreset,
  overrides: tokenOverrides,
};
