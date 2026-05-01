/**
 * 主题系统核心类型定义
 */

import type { Palette } from "./tokens/colors";

/** 预设名称 */
export type ThemePresetName = "industrial-blue" | "contrast" | "fresh" | string;

/** 主题模式 */
export type ThemeMode = "light" | "dark" | "auto";

/** 密度模式 */
export type DensityMode = "compact" | "default" | "comfortable";

/** 单条主题变体定义 */
export interface ThemeVariant {
  /** 主色色相 (0–360) */
  baseHue: number;
  /** 饱和度缩放 (0–1) */
  saturationScale: number;
  /** 当前变体下的精细化 Token 覆盖 */
  overrides?: Partial<ThemeTokens>;
}

/** 单条主题预设定义 */
export interface ThemePreset {
  name: ThemePresetName;
  /** 亮色变体 */
  light: ThemeVariant;
  /** 暗色变体 */
  dark: ThemeVariant;
}

/** 单条语义映射规则 */
export interface SemanticMapping {
  background: string;
  surface: string;
  "surface-alt": string;
  "surface-strong": string;
  "text-primary": string;
  "text-secondary": string;
  "text-muted": string;
  "text-inverse": string;
  "border-default": string;
  "border-emphasis": string;
  "action-primary": string;
  "action-primary-strong": string;
  "action-primary-soft": string;
  "action-success": string;
  "action-warning": string;
  "action-danger": string;
  "action-danger-soft": string;
  "status-success": string;
  "status-success-soft": string;
  "status-warning": string;
  "status-warning-soft": string;
  "status-danger": string;
  "status-danger-soft": string;
  "status-info": string;
  "status-info-soft": string;
}

/** 布局 Token */
export interface LayoutTokens {
  "layout-sidebar-width": string;
  "layout-sidebar-width-collapsed": string;
  "layout-sidebar-bg": string;
  "layout-sidebar-bg-alt": string;
  "layout-sidebar-padding-x": string;
  "layout-sidebar-padding-y": string;
  "layout-topbar-height": string;
  "layout-topbar-sticky-top": string;
  "layout-topbar-padding-x": string;
  "layout-topbar-padding-y": string;
  "layout-topbar-bg": string;
  "layout-topbar-border": string;
  "layout-topbar-shadow": string;
  "layout-page-padding-x": string;
  "layout-page-padding-y": string;
  "layout-section-gap": string;
}

/** 组件 Token */
export interface ComponentTokens {
  "button-radius": string;
  "button-padding-x": string;
  "button-padding-y": string;
  "button-ghost-bg": string;
  "button-ghost-border": string;
  "button-ghost-text": string;
  "button-primary-bg": string;
  "button-primary-text": string;
  "button-primary-shadow": string;
  "button-secondary-bg": string;
  "button-secondary-border": string;
  "button-secondary-text": string;
  "button-danger-bg": string;
  "button-danger-text": string;
  "button-danger-shadow": string;
  "button-danger-border": string;
  "input-bg": string;
  "input-border": string;
  "input-focus-border": string;
  "input-focus-ring": string;
}

/** 所有 Token 的扁平映射 */
export type ThemeTokens = Record<string, string>;

/** 主题引擎配置 */
export interface ThemeEngineConfig {
  presets: ThemePreset[];
  defaultPreset: ThemePresetName;
}

/** 用户主题偏好（来自后端/本地存储） */
export interface UserThemePreference {
  mode: ThemeMode;
  preset: ThemePresetName;
  /** 密度模式 */
  density?: DensityMode;
  /** 自定义主色色相 */
  customHue?: number;
  /** 自定义主色饱和度 */
  customSaturation?: number;
}
