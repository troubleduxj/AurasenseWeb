import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import dts from "vite-plugin-dts";
import { resolve } from "path";

export default defineConfig({
  plugins: [
    vue(),
    dts({
      insertTypesEntry: true,
      exclude: ["**/__tests__/**", "**/*.spec.ts"],
    }),
  ],
  build: {
    lib: {
      entry: resolve(__dirname, "src/index.ts"),
      name: "MonitorPlatformUI",
      fileName: "index",
      formats: ["es"],
    },
    rollupOptions: {
      external: ["vue", "vue-i18n"],
      output: {
        globals: {
          vue: "Vue",
          "vue-i18n": "VueI18n",
        },
      },
    },
    cssCodeSplit: true,
  },
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
});
