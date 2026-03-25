/** 重置样式 */
import "@/styles/reset.css";
import "@/styles/theme.scss";
import "@/styles/theme-standardized.scss";
import "uno.css";
import "@/styles/global.scss";

import { createApp } from "vue";
import { setupRouter } from "@/router";
import { setupStore } from "@/store";
import App from "./App.vue";
import { setupDirectives } from "./directives";
import { useResize } from "@/utils";
import i18n from "~/i18n";
import PermissionComponents from "@/components/Permission";
import PermissionRealtimePlugin from "@/plugins/permission-realtime";
import { setupGlobalErrorHandler } from "@/utils/vue-error-handler";
import "@/utils/fix-vue-errors";
import { autoFixAuthState, watchAuthState } from "@/utils/auth-state-fix";
import { initMockInterceptor, disableMock } from "@/utils/mock-interceptor";
import logger from "@/utils/logger";

// 开发环境检查和工具加载
if (import.meta.env.DEV) {
  console.log("✅ 开发环境已启用");
  const enableDevTools = import.meta.env.VITE_ENABLE_DEV_TOOLS === "true";

  if (enableDevTools) {
    import("@/utils/theme-system-test.js")
      .then(() => {
        console.log("🔧 主题系统测试工具已加载");
      })
      .catch((error) => {
        console.warn("主题测试工具加载失败:", error);
      });

    import("@/utils/auth-diagnosis.js")
      .then(() => {
        console.log("🔧 认证诊断工具已加载");
        console.log(
          "💡 可用命令: runAuthDiagnosis(), autoFixAuth(), clearAllAuthData()"
        );
      })
      .catch((error) => {
        console.warn("认证诊断工具加载失败:", error);
      });
  }
}

async function setupApp() {
  logger.info("🚀 开始应用初始化...");

  try {
    logger.info("📱 创建Vue应用实例...");
    const app = createApp(App);
    logger.info("✅ Vue应用实例创建成功");

    logger.info("🛡️ 设置全局错误处理器...");
    setupGlobalErrorHandler(app);
    logger.info("✅ 全局错误处理器设置完成");

    logger.info("🏪 初始化状态管理...");
    await setupStore(app);
    logger.info("✅ 状态管理初始化完成");

    logger.info("🎭 初始化Mock拦截器...");
    try {
      if (!import.meta.env.VITE_ENABLE_MOCK) {
        disableMock();
      }
      await initMockInterceptor();
      logger.info("✅ Mock拦截器初始化完成");
    } catch (error) {
      logger.warn("⚠️ Mock拦截器初始化失败", error);
    }

    logger.info("👀 启动认证状态监听...");
    watchAuthState();
    logger.info("✅ 认证状态监听启动完成");

    logger.info("🔐 自动修复认证状态...");
    try {
      const authResult = await autoFixAuthState();
      logger.info("✅ 认证状态检查完成", authResult);
    } catch (error) {
      logger.warn("⚠️ 认证状态自动修复失败", error);
    }

    logger.info("🛣️ 设置路由系统...");
    await setupRouter(app);
    logger.info("✅ 路由系统设置完成");

    logger.info("📋 设置指令系统...");
    setupDirectives(app);
    logger.info("✅ 指令系统设置完成");

    logger.info("🔒 注册权限组件...");
    app.use(PermissionComponents);
    logger.info("✅ 权限组件注册完成");

    logger.info("⚡ 注册权限实时更新插件...");
    app.use(PermissionRealtimePlugin, {
      autoRefresh: true,
      refreshInterval: 30000,
      enableApiInterception: true,
      enableStorageWatch: true,
      debugMode: false,
    });
    logger.info("✅ 权限实时更新插件注册完成");

    logger.info("📐 注册工具插件...");
    app.use(useResize);
    logger.info("✅ useResize插件注册完成");

    logger.info("🌍 注册国际化...");
    app.use(i18n);
    logger.info("✅ 国际化注册完成");

    logger.info("🎯 挂载应用到DOM...");
    app.mount("#app");
    logger.info("🎉 应用挂载完成！");

    if (import.meta.env.DEV) {
      logger.info("✅ 应用已准备就绪");
    }
  } catch (error) {
    logger.error("❌ 应用初始化失败", {
      message: error.message,
      stack: error.stack,
    });
    throw error;
  }
}

setupApp();
