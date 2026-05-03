/**
 * 主题预设注册表
 *
 * 提供预设的注册、查询、枚举能力。
 * 插件可通过 registerPreset() 在运行时新增自定义主题。
 */

import type { ThemePreset } from "../types";
import { industrialBluePreset } from "./industrial-blue";
import { contrastPreset } from "./contrast";
import { freshPreset } from "./fresh";
import { enterpriseProPreset } from "./enterprise-pro";

const registry = new Map<string, ThemePreset>();
const LEGACY_PRESET_ALIASES: Record<string, string> = {
  dark: "industrial-blue",
};

/** 归一化旧版预设名，兼容历史配置 */
export function normalizePresetName(name: string): string {
  return LEGACY_PRESET_ALIASES[name] ?? name;
}

/** 初始化默认预设 */
export function initDefaultPresets(): void {
  registerPreset(industrialBluePreset);
  registerPreset(contrastPreset);
  registerPreset(freshPreset);
  registerPreset(enterpriseProPreset);
}

/** 注册预设 */
export function registerPreset(preset: ThemePreset): void {
  registry.set(preset.name, preset);
}

/** 获取预设 */
export function getPreset(name: string): ThemePreset | undefined {
  return registry.get(normalizePresetName(name));
}

/** 列出所有预设 */
export function listPresets(): ThemePreset[] {
  return Array.from(registry.values());
}

/** 列出所有预设名称 */
export function listPresetNames(): string[] {
  return Array.from(registry.keys());
}

/** 检查预设是否存在 */
export function hasPreset(name: string): boolean {
  return registry.has(normalizePresetName(name));
}

// 模块导入时自动注册默认预设
initDefaultPresets();
