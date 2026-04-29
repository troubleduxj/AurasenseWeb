# 主题规范

## 1. 目标

本规范定义模板化产品基座的主题系统，目标不是只服务当前“设备监测平台”，而是沉淀一套可复用、可扩展、可换肤的产品底座。

主题系统要同时解决四类问题：

- 视觉语言统一
- 壳层结构稳定
- 组件样式可复用
- 业务映射可控

当前主题主实现文件：

- `frontend/src/styles/main.css`

## 2. 当前主题定位

当前基座主题可以概括为：

- 浅色主工作区
- 深色稳定左侧导航
- 克制的工业蓝品牌色
- 低噪声卡片和面板体系
- 轻量阴影，不走营销化炫光路线

这套方向适合作为默认产品主题，因为它既能承载监测、系统管理、CRUD，也能在后续扩展为其他行业版本。

## 3. 主题分层

主题必须分层，不能把所有颜色、尺寸、状态、组件样式都堆在一层变量里。

推荐固定为 5 层：

1. Base Tokens
2. Semantic Tokens
3. Layout Tokens
4. Component Tokens
5. Product Mapping

## 4. Base Tokens

Base Tokens 只表达原始设计属性，不直接表达业务语义。

当前应包含：

- 字体族
- 基础间距
- 圆角尺寸
- 阴影强度
- 动效时长
- 原始色板

当前已落地的代表性 token：

- `--font-ui`
- `--space-2xs`
- `--space-xs`
- `--space-sm`
- `--space-md`
- `--space-lg`
- `--space-xl`
- `--space-2xl`
- `--motion-fast`
- `--motion-medium`
- `--radius-pill`
- `--radius-sm`
- `--radius-md`
- `--radius-lg`
- `--radius-xl`
- `--shadow-soft`
- `--shadow-panel`
- `--color-primary`
- `--color-success`
- `--color-warning`
- `--color-danger`
- `--color-info`

约束：

- 页面不能直接长期依赖原始色值
- 新增尺寸或颜色时，优先先补 Base Token

## 5. Semantic Tokens

Semantic Tokens 是主题系统的核心层。页面和组件应优先消费这一层，而不是直接消费 Base 色板。

当前语义维度至少包括：

- 背景
- 文本
- 边框
- 操作
- 状态

当前已落地的代表性 token：

- `--color-bg-page`
- `--color-bg-page-muted`
- `--color-bg-surface`
- `--color-bg-surface-alt`
- `--color-bg-surface-inverse`
- `--color-text-primary`
- `--color-text-secondary`
- `--color-text-inverse`
- `--color-border-default`
- `--color-border-emphasis`
- `--color-action-primary`
- `--color-action-primary-strong`
- `--color-action-primary-soft`
- `--color-action-success`
- `--color-action-warning`
- `--color-action-danger`
- `--color-action-danger-soft`
- `--color-status-success`
- `--color-status-success-soft`
- `--color-status-warning`
- `--color-status-warning-soft`
- `--color-status-danger`
- `--color-status-danger-soft`
- `--color-status-info`
- `--color-status-info-soft`

规则：

- 页面不能跳过 Semantic Tokens 直接发明颜色方案
- 新增状态表达时，必须先落到语义层，再映射组件层

## 6. Layout Tokens

Layout Tokens 服务于壳层结构，是模板产品复用能力的关键层。

当前 Layout Tokens 应覆盖：

- Sidebar 宽度与收起宽度
- Sidebar 内边距
- Topbar 高度与吸顶行为
- Topbar 背景、边界和阴影
- Page Content 留白
- Section 间距

当前已落地的代表性 token：

- `--layout-sidebar-width`
- `--layout-sidebar-width-collapsed`
- `--layout-sidebar-bg`
- `--layout-sidebar-bg-alt`
- `--layout-sidebar-padding-x`
- `--layout-sidebar-padding-y`
- `--layout-topbar-height`
- `--layout-topbar-sticky-top`
- `--layout-topbar-padding-x`
- `--layout-topbar-padding-y`
- `--layout-topbar-bg`
- `--layout-topbar-border`
- `--layout-topbar-shadow`
- `--layout-page-padding-x`
- `--layout-page-padding-y`
- `--layout-section-gap`

规则：

- 壳层布局参数统一由 Layout Tokens 管理
- 页面组件不要私自定义 Sidebar 宽度、Header 吸顶和页面外层留白
- Header、Sidebar、Content 的关系必须先稳定在布局层，而不是散落在页面里

## 7. Component Tokens

Component Tokens 是主题和组件之间的桥梁，用来让按钮、输入框、卡片、面板、表格等具备统一视觉口径。

当前至少需要覆盖：

- Button
- Input / Select / Textarea
- Card / Panel
- Modal
- Table
- Tag / Status Pill
- Banner / Alert

当前已落地的代表性 token：

- `--button-radius`
- `--button-padding-x`
- `--button-padding-y`
- `--button-ghost-bg`
- `--button-ghost-border`
- `--button-ghost-text`
- `--button-primary-bg`
- `--button-primary-text`
- `--button-primary-shadow`
- `--button-secondary-bg`
- `--button-secondary-border`
- `--button-secondary-text`
- `--button-danger-bg`
- `--button-danger-text`
- `--button-danger-shadow`
- `--button-danger-border`
- `--input-bg`
- `--input-border`
- `--input-focus-border`
- `--input-focus-ring`

规则：

- 组件优先依赖 Component Tokens，不直接拼装原始值
- Button、Input、Panel 的 hover / focus / disabled 必须有统一闭环
- 同类组件在不同页面上不能长出新的私有视觉分支

## 8. Product Mapping

Product Mapping 不是主题本身，而是业务状态到平台语义的映射规则。

例如：

- 设备在线 -> `success`
- 设备离线 -> `neutral` 或 `muted`
- 告警触发 -> `danger`
- 告警处理中 -> `warning`
- 会话撤销 -> `danger`
- 审计异常 -> `warning`

规则：

- 业务状态先映射到平台语义，再映射到组件表现
- 禁止每个页面各自发明一套状态颜色

## 9. 壳层主题规范

当前壳层主题已具备以下基座特征：

- Sidebar 为深色稳定底盘
- Workspace 为浅色主工作区
- Header 为满宽 sticky 顶栏
- Header 与页面内容分层，但不过度厚重
- 语言入口和用户入口收敛为面板触发器

主题层要求：

- Header / Sidebar 都必须依赖 Layout Tokens
- 下拉面板与用户面板要共享一致的面板语义
- 壳层视觉不能压过内容层

## 10. 多语言与主题的关系

多语言不是单独功能，而是模板产品的公共基座能力。

当前要求：

- 默认支持 `zh-CN` 与 `en-US`
- 登录页、导航、Header 公共文案纳入 i18n
- 新增语言只扩展字典和入口配置，不改壳层结构

主题规范与多语言的关系：

- 文案切换不能破坏壳层布局密度
- Header 下拉和用户面板要考虑多语言长度差异
- 路由标题、分组标题、按钮标签应优先使用 key 驱动而不是硬编码文本

## 11. 当前主题系统的现状判断

目前项目已经具备“可用的主题基础”，但还没有完全达到“成熟的模板产品级主题系统”。

已完成的部分：

- 主题变量集中在全局样式层
- 壳层结构已具备 Layout Token
- Button / Input 等已开始组件化语义表达
- Header / Sidebar / 多语言具备统一基座能力

仍需继续推进的部分：

- 卡片、面板、表格、弹窗的 Component Tokens 仍不够完整
- `main.css` 中仍存在较多直接样式实现，后续需继续抽象
- 主题文档与组件变体之间仍需更强的一一对应关系
- Product Mapping 还未形成完整字典

## 12. 下一阶段建议

建议按以下顺序继续推进：

1. 完善 Component Tokens
2. 统一 Card / Panel / Modal / Table 视觉语义
3. 建立状态映射字典
4. 将 `main.css` 继续拆分为更清晰的主题文件结构

建议后续结构演进为：

- `tokens.css`
- `theme-default.css`
- `layout.css`
- `components.css`

当前阶段如果暂不拆文件，至少应继续保持：

- 按 Base / Semantic / Layout / Component 分段维护
- 壳层能力优先沉淀为 token
- 页面样式优先减少，不继续扩散

## 13. 验收清单

当以下问题大多数都能回答“是”时，说明主题系统达标：

- 新页面 80% 以上样式可以依赖现有 token 和公共组件完成
- Header / Sidebar / Login / CRUD 页面共享一致主题语言
- 新增语言不需要修改壳层结构
- 新增危险操作不需要重新定义一套红色按钮样式
- 新增状态标签可以先映射 tone，再复用组件
- 页面自身只组织内容，不反向定义系统级视觉规则
- 壳层与组件层的大多数关键尺寸和颜色都可以在 token 层找到
