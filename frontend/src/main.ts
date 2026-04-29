import { createApp, watch } from "vue";

import App from "./App.vue";
import i18n, { syncDocumentLocale } from "./i18n";
import router from "./router";
import { loadDynamicPluginRoutesFromBackend } from "@/router/dynamic";
import { pinia } from "./store";
import { useAuthStore } from "./store/auth";
import { useTheme } from "@monitor-platform/ui";
import "./styles/main.css";

const app = createApp(App);

app.use(pinia);
app.use(i18n);
app.use(router);

// 初始化主题引擎（在 pinia 之后，mount 之前）
useTheme();

const authStore = useAuthStore(pinia);

// 认证状态就绪后从后端加载插件路由元数据并动态注册到 router
watch(
  () => authStore.isAuthenticated,
  (isAuth) => {
    if (isAuth) {
      void loadDynamicPluginRoutesFromBackend(router);
    }
  },
  { immediate: true },
);

syncDocumentLocale();
app.mount("#app");
