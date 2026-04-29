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

import { provide, onMounted } from "vue";
import { useTheme } from "./useTheme";

interface Props {
  /** 初始模式（后端配置传入） */
  initialMode?: "light" | "dark" | "auto";
  /** 初始预设（后端配置传入） */
  initialPreset?: string;
}

const props = defineProps<Props>();

const theme = useTheme();

// 如果后端传入了初始配置，优先使用
onMounted(() => {
  if (props.initialMode) {
    theme.setMode(props.initialMode);
  }
  if (props.initialPreset && props.initialPreset !== theme.preset.value) {
    theme.setPreset(props.initialPreset);
  }
});

// 向子树注入 theme 上下文
provide("theme", theme);
</script>

<template>
  <slot />
</template>
