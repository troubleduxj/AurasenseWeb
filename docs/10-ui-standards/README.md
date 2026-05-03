# UI 规范总览

## 目录目标

本目录用于沉淀当前重构版前端的统一界面规范，服务于两个目标：

1. 支撑当前项目持续稳定迭代
2. 把当前项目沉淀为后续可复用的模板型产品底座

适用范围：

- `frontend/src/layouts`
- `frontend/src/features/monitor/components`
- `frontend/src/components/common`
- `frontend/src/composables`
- `frontend/src/styles/main.css`

## 文档索引

- `theme.md`
  主题设计语言、设计令牌分层、组件语义、模板产品换肤边界与主题实施路线
- `components.md`
  组件清单、职责边界、使用约束与组件抽象规则
- `component-usage-recipes.md`
  面向实际开发的共享组件速查与使用示例，优先解决“知道组件存在但不会组合使用”的问题
- `plugin-page-upgrade-recipes.md`
  面向 `plugin:create` 生成模块的升级手册，说明如何把默认骨架页继续落成标准 CRUD / 详情 / 工作流页面
- `system-page-recipes.md`
  系统管理标准页面的组合示例，帮助后续系统页回归统一母版
- `workbench-dashboard-recipes.md`
  首页工作台与 Dashboard widget 的注册示例与归属判断，避免业务看板重新侵入首页
- `layout-navigation.md`
  应用壳层、侧边栏、顶部 Header、页面内容容器与响应式布局规范
- `crud-page-pattern.md`
  标准 CRUD 页面母版规范，包括状态命名、弹窗流程、Schema 约束和通用 composable 用法
- `platform-abstraction-boundaries.md`
  平台抽象边界原则，说明哪些能力必须统一、哪些允许差异化、哪些场景应升级为专用页面
- `framework-boundary-review-checklist.md`
  平台层 / 插件层 / 页面层的评审清单，帮助把边界原则转成可执行检查项
- `page-development-checklist.md`
  新页面开发前的判定清单与落地流程，用于判断应该走标准母版、扩展母版还是专用页面

## 当前文档体系的主线

本目录建议按以下顺序阅读和落地：

1. 先看 `theme.md`
   先统一主题底层，明确什么是模板产品级主题系统
2. 再看 `components.md`
   明确哪些组件是平台共性，哪些应该继续抽象
3. 再看 `platform-abstraction-boundaries.md`
   明确模板底盘与业务差异化的边界
4. 最后结合 `crud-page-pattern.md` 和 `page-development-checklist.md`
   指导具体页面开发

## 基本原则

- 公共结构优先组件化，不允许在多个页面持续复制同类头部、卡片、弹窗和状态机代码
- 主题变量统一沉淀到全局样式层，不允许页面长期散落硬编码视觉值
- 组件应优先消费语义 token，而不是直接消费原始颜色
- 页面优先组织内容和业务，不应承担系统级视觉规则
- 先做底盘，再做个性化页面，避免模板能力尚未稳定时过早投入大量专页定制成本

## 模板化维护要求

- 当同类页面结构在 3 个及以上页面重复出现时，应优先抽象为共享组件或 composable
- 当新增视觉语义、状态语义或组件变体时，应先更新规范，再落实现
- 当规范与代码不一致时，以“补齐规范并收敛实现”为优先方向，而不是继续扩散页面私有写法
- 如果后续继续推进 UI 整体升级，本目录文档必须同步更新，不能只改代码不改规范

## 一句话定位

这套 UI 文档不只是“当前项目怎么写页面”，而是“如何把当前项目沉淀为可复用模板产品”的前端规范底座。
