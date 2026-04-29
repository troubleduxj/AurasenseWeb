# 组件规范

## 1. 目标

本规范定义模板化产品基座的公共组件职责边界、使用规则和抽象原则。

目标不是简单列文件清单，而是回答三个问题：

1. 哪些结构已经是平台公共能力
2. 页面应该优先复用哪些组件
3. 什么情况下才允许继续新增组件

当前公共组件主要集中在：

- `frontend/src/components/common`
- `frontend/src/layouts`

## 2. 组件分层

当前组件体系建议分为 4 层：

1. Shell Components
2. Schema Components
3. Primitive Components
4. Placeholder / Transitional Components

### 2.1 Shell Components

负责平台外壳层，不承载具体业务。

当前代表：

- `frontend/src/layouts/AppLayout.vue`

职责：

- 左侧导航
- 顶部 Header
- 用户面板
- 语言面板
- 全局内容容器

约束：

- 页面不得重复发明系统级 Header / Sidebar
- Shell Components 不承载业务表格、业务表单和业务统计逻辑

### 2.2 Schema Components

这是当前模板化复用的核心层，用于快速拼装 CRUD、配置页、详情页和操作面板。

当前代表：

- `SchemaListToolbar.vue`
- `SchemaFilterBar.vue`
- `SchemaDataTable.vue`
- `SchemaListSection.vue`
- `SchemaForm.vue`
- `SchemaActionModal.vue`
- `SchemaCrudModal.vue`
- `SchemaDetailModal.vue`
- `SchemaDetailPanel.vue`
- `SchemaCatalogGrid.vue`

职责：

- 标准列表工具栏
- 标准筛选区
- 标准数据表格
- 标准表单区
- 标准详情展示区
- 标准弹窗壳层

规则：

- 新页面优先组合 Schema 组件，而不是直接写大段页面私有结构
- 组件 props 应优先表达业务语义，不暴露大量一次性样式参数
- 同类页面如果能复用 Schema 组件，就不要再新增“页面专属小组件”

### 2.3 Primitive Components

当前项目里这层还不够独立，但它是后续需要继续完善的一层。

典型对象包括：

- Button
- Input
- Select
- Status Pill
- Banner
- Card
- Panel

当前大多仍以全局 class + Schema 组件内部消费的方式存在。

后续方向：

- 从“样式 class”逐步升级为真正的基础组件
- 让 Schema 组件更多依赖 Primitive Components，而不是直接拼 class

### 2.4 Placeholder / Transitional Components

这类组件用于阶段性交付，不应长期扩散。

当前代表：

- `PagePlaceholder.vue`

规则：

- 只用于模块尚未完成时的过渡表达
- 不能替代正式页面组件长期存在
- 一旦模块进入稳定开发阶段，应尽快替换

## 3. 当前公共组件清单

### 3.1 页面壳层

- `AppLayout.vue`
  平台外壳层，负责 Sidebar、Header 与 Content 组织。

### 3.2 占位组件

- `PagePlaceholder.vue`
  模块未完整实现时的过渡页。

### 3.3 列表与工具栏

- `SchemaListToolbar.vue`
  列表页顶部工具栏，承载标题、说明、选择计数和右侧动作区。

- `SchemaFilterBar.vue`
  筛选区组件，统一列表筛选输入和提交/重置操作。

- `SchemaListSection.vue`
  将列表页主区域组织成统一 section 结构。

### 3.4 数据展示

- `SchemaDataTable.vue`
  标准数据表格，支持文本、状态、标签、元信息和操作列。

- `SchemaCatalogGrid.vue`
  目录型卡片列表，用于配置项、模板项、资源集合等网格展示。

- `SchemaDetailPanel.vue`
  标准详情展示面板，用于静态或半静态信息分组展示。

### 3.5 表单与弹窗

- `SchemaForm.vue`
  标准表单壳层，支持 section、字段、错误、提交、重置等能力。

- `SchemaActionModal.vue`
  轻量操作弹窗，用于确认、补充少量字段、执行单一动作。

- `SchemaCrudModal.vue`
  标准增删改弹窗壳层。

- `SchemaDetailModal.vue`
  标准详情弹窗。

## 4. 核心组件使用规则

### 4.1 `SchemaListToolbar`

适用场景：

- 列表页头部
- 配置页主工具栏
- 支持批量选择状态的列表操作栏

应承载：

- 标题
- 简短描述
- 选择数量
- 刷新 / 新增 / 导出 / 批量操作

不应承载：

- 大段业务说明
- 多行复杂筛选条件
- 页面主内容

### 4.2 `SchemaDataTable`

适用场景：

- 标准 CRUD 列表
- 审计日志
- 配置项列表
- 记录查询结果

已支持的列语义：

- text
- meta
- status
- tag
- actions

规则：

- 操作列按钮类型统一映射为 `primary / secondary / danger / ghost`
- 状态列统一用 `tone` 映射，不允许每个页面自己拼状态颜色
- 表格空态、加载态、错误态优先复用组件内建结构

### 4.3 `SchemaForm`

适用场景：

- 新增
- 编辑
- 配置维护
- 轻量详情修订

已支持能力：

- section 分组
- checkbox / input / select / textarea / custom
- required / disabled / visible 条件
- 错误展示
- 提交与重置动作

规则：

- 页面层负责 schema 和数据，不负责重复写表单骨架
- 字段显隐逻辑优先通过 schema 条件表达
- 表单动作区保持统一，不允许页面各自发明一套底部按钮布局

### 4.4 `SchemaDetailPanel`

适用场景：

- 详情页
- 审计详情
- 会话详情
- 配置详情

规则：

- 详情展示优先分组，不要长串平铺
- 标题、标签、字段值的层级必须稳定
- 详情面板用于“看”，不承担复杂编辑职责

### 4.5 `Schema*Modal`

规则：

- 新增 / 编辑 / 查看优先使用标准 modal 壳层
- 标题必须清楚表达对象与动作
- 弹窗正文优先复用 `SchemaForm` 或 `SchemaDetailPanel`
- 弹窗内不要再重复制造二级工具栏结构

## 5. 抽象边界

组件抽象必须遵守以下边界：

- 组件负责结构与统一视觉
- 页面负责业务数据与交互编排
- schema 负责配置字段、列定义和可见规则

不要做的事情：

- 把页面里一次性逻辑硬塞进公共组件
- 把组件做成只服务某一个页面的“伪公共组件”
- 为了复用而把 props 设计得过度宽泛

## 6. 新增组件判定规则

满足以下条件，才建议新增公共组件：

1. 同类结构在 3 个及以上页面重复出现
2. 它表达的是稳定语义，而不是一次性样式拼装
3. 提取后能减少页面复杂度，而不是增加抽象噪音

如果不满足以上条件：

- 优先留在页面内部
- 或优先扩展现有 Schema 组件能力

## 7. 命名规则

命名必须体现语义层级。

推荐：

- `Schema*`
  表示模板化页面结构组件

- `App*` / `Shell*`
  表示平台壳层组件

- `PagePlaceholder`
  表示阶段性占位组件

不推荐：

- 带具体页面名的公共组件
- 带临时业务语义的通用组件
- `CommonThing`、`BaseBox` 这类无语义名称

## 8. 与主题系统的绑定规则

公共组件必须优先消费主题 token，而不是长期依赖散落的局部样式值。

最低要求：

- Button 行为依赖按钮 token
- Input 焦点态依赖输入 token
- Shell 组件依赖 Layout Tokens
- 状态与提示依赖 Semantic Tokens

目标：

- 组件层不再继续扩散新的硬编码尺寸和颜色
- 页面层只组合组件，不重新定义视觉规则

## 9. 当前组件体系的现状判断

目前项目已经进入“可复用组件基座”阶段，但还未完全成熟。

已具备：

- Shell 层统一
- Schema 组件主干成形
- CRUD / 详情 / 表单 / 弹窗已有统一入口

仍需推进：

- Primitive Components 仍偏弱
- 组件文案国际化还没有全覆盖
- 一些默认文案仍存在历史编码污染
- 组件与 token 的绑定还可继续增强

## 10. 下一阶段建议

建议后续继续推进三件事：

1. 给 `Schema*` 组件默认文案全面接入 i18n
2. 把 Button / Input / Banner / Status Pill 抽成真正的 Primitive Components
3. 补齐 Card / Panel / Modal / Table 的组件级 token 规范

## 11. 验收清单

当以下问题大多数都能回答“是”时，说明组件基座达标：

- 新增 CRUD 页面主要通过 `Schema*` 组件组合完成
- 页面不再重复写列表工具栏、表格动作列、表单底部按钮区
- 新增详情页优先复用详情面板和详情弹窗
- 公共组件命名稳定且具有语义
- 组件视觉大多可以从 token 层追溯
- 页面自身只编排业务，不继续扩散系统级结构
