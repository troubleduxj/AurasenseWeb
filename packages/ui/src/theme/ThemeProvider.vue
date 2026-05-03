<script setup lang="ts">
/**
 * ThemeProvider – 全局主题上下文
 *
 * 负责：
 * 1. 在应用挂载时初始化主题引擎
 * 2. 向后端配置或 localStorage 同步主题偏好
 * 3. 通过 provide/inject 向子树暴露 theme 上下文
 *
 * 用法：
 *   <ThemeProvider>
 *     <App />
 *   </ThemeProvider>
 */

import { provide, onMounted, watch } from "vue";
import { useTheme } from "./useTheme";
import { themeContextKey } from "./useThemeContext";

interface Props {
  /** 初始模式（后端配置传入） */
  initialMode?: "light" | "dark" | "auto";
  /** 初始预设（后端配置传入） */
  initialPreset?: string;
  /** 初始密度 */
  initialDensity?: "compact" | "default" | "comfortable";
  /** 初始品牌色相 */
  initialCustomHue?: number;
  /** 初始品牌饱和度 */
  initialCustomSaturation?: number;
  /** 是否允许用户覆盖平台主题 */
  allowUserOverride?: boolean;
}

const props = defineProps<Props>();

const theme = useTheme({
  initialMode: props.initialMode,
  initialPreset: props.initialPreset as any,
  initialDensity: props.initialDensity,
  initialCustomHue: props.initialCustomHue,
  initialCustomSaturation: props.initialCustomSaturation,
  allowUserOverride: props.allowUserOverride,
  deferApply: true, // 延迟首次应用，等待后端配置传入
});

// 在挂载时显式初始化主题（此时后端配置已通过 props 传入并初始化到 ref 中）
onMounted(() => {
  theme.initialize();
});

watch(
  () => ({
    mode: props.initialMode,
    preset: props.initialPreset,
    density: props.initialDensity,
    hue: props.initialCustomHue,
    saturation: props.initialCustomSaturation,
    allowUserOverride: props.allowUserOverride,
  }),
  (next) => {
    theme.setAllowUserOverride(next.allowUserOverride ?? true);
    theme.commitTheme({
      mode: next.mode,
      preset: next.preset as any,
      density: next.density,
      customHue: next.hue,
      customSaturation: next.saturation,
    });
  },
  { flush: "post" },
);

// 向子树注入 theme 上下文
provide(themeContextKey, theme);
</script>

<template>
  <slot />
</template>
