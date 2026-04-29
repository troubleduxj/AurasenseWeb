import setupPermissionDirective from "./permission";
import enhancedPermissionDirectives from "./enhanced-permission";

/** setup custom vue directives. - [安装自定义的vue指令] */
export function setupDirectives(app) {
  console.log("📋 开始设置指令系统...");

  // P2-1 指令策略：
  // 1. `v-permission` 作为主权限指令入口
  // 2. `v-enhanced-*` 保留为兼容包装层，避免历史页面一次性重构
  // 3. 新页面/新组件优先使用 `v-permission`

  try {
    console.log("🔒 设置基础权限指令...");
    setupPermissionDirective(app);
    console.log("✅ 基础权限指令设置完成");

    console.log("🔒+ 设置增强版权限指令...");
    app.use(enhancedPermissionDirectives);
    console.log("✅ 增强版权限指令设置完成");
  } catch (error) {
    console.error("❌ 指令系统设置失败:", error);
    console.error("错误堆栈:", error.stack);
    throw error;
  }
}
