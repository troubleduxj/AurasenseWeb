# 框架边界评审清单

> 目标：把“平台层 / 插件层 / 页面层边界”从原则描述，转成开发和评审都能直接打勾的检查清单。

---

## 1. 使用时机

以下场景建议都过一遍本清单：

- 新增一个业务插件
- 新增一个系统页或业务页
- 新增一个首页 / Dashboard widget
- 对共享组件做较大扩展
- 评审“是否应该走专用页”的设计决策

---

## 2. 平台层检查

- [ ] 这次变更是否属于所有项目都应复用的能力，而不是某个单一业务域默认逻辑
- [ ] 是否避免把业务默认数据、业务默认首页内容、业务默认菜单写入平台核心层
- [ ] 是否避免直接改核心静态导航或写死首页跳转到某个业务页面
- [ ] 如果新增的是框架级能力，是否同步更新了 `docs/framework-architecture.md`
- [ ] 如果新增的是共享页面模式，是否同步更新了 `docs/10-ui-standards/` 下对应手册

---

## 3. 插件层检查

- [ ] 后端插件是否实现了 `register_permissions()`、`register_menus()`、`register_pages()`
- [ ] `register_pages()` 中的 `permission_code` 是否已在 `register_permissions()` 中声明
- [ ] 新插件是否使用 feature-locales，而不是直接改全局 `frontend/src/i18n/messages/*`
- [ ] 新插件是否通过 `pluginRouteConfig + componentMap` 接入，而不是手改核心路由
- [ ] 若插件新增 widget，是否先判断该内容应进入 `home` 还是 `Dashboard`

补充规则：

- 首页 `home` surface 只承载个人工作台、通知、收藏、最近访问、快捷入口等轻量内容
- 趋势图、业务态势、设备总览、重统计模块优先进入 `dashboard-system` 或 `dashboard-device`

---

## 4. 页面层检查

- [ ] 页面是否先完成“标准治理页 / 扩展治理页 / 专用页”的路线判断
- [ ] 标准治理页是否优先使用 `SchemaFilterBar`、`SchemaListSection`、`SchemaCrudModal`、`SchemaDetailModal`
- [ ] 新增 / 编辑是否仍走统一弹窗，而不是重新回到页面底部插表单
- [ ] 是否优先通过 schema、slot、局部子组件扩展，而不是直接整页手写私有结构
- [ ] 是否避免大量 scoped 样式覆写去替代共享组件体系

---

## 5. 首页 / Dashboard 专项检查

- [ ] 当前 widget 是否与“当前登录用户”强相关
- [ ] 如果不是，是否应改为独立 Dashboard 页面或 dashboard surface widget
- [ ] widget 是否属于轻量入口、通知、待办、最近访问、收藏一类内容
- [ ] 是否避免把大型图表、趋势分析、业务总览重新塞回首页

---

## 6. 代码评审输出格式建议

做页面或插件评审时，建议至少写出这三行：

1. 页面/模块类型
2. 采用路线
3. 边界判断结论

示例：

- 页面类型：扩展治理页
- 采用路线：标准母版 + schema 扩展 + 详情弹窗
- 边界判断：未突破平台层；i18n 走 feature-locales；无首页业务看板侵入

---

## 7. 当前自动审计已覆盖的边界

当前仓库已经加入轻量自动审计，主要覆盖：

- feature 模块不得直接引用全局 i18n message 文件
- `home` surface 不得注册 `area: "business"` 的 widget

对应测试：

- `backend/tests/unit/test_framework_boundaries.py`

这不是全部边界，但已经覆盖了最容易反复回退的两类问题。
