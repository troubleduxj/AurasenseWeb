import { inject, type InjectionKey } from "vue";

import type { UseThemeReturn } from "./useTheme";

export const themeContextKey: InjectionKey<UseThemeReturn> = Symbol("monitor-platform-theme");

export function useThemeContext(): UseThemeReturn {
  const context = inject(themeContextKey, null);

  if (!context) {
    throw new Error("useThemeContext must be used within ThemeProvider");
  }

  return context;
}
