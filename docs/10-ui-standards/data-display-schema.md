# 数据展示 Schema 规范

## 1. 目的

`SchemaDataTable` 和 `SchemaCatalogGrid` 用来承接平台内最常见的数据展示场景，让页面不再重复手写表头、状态样式、主次信息和操作按钮。

目标不是替代所有自定义页面，而是把“80% 的列表型页面”沉淀成标准能力。

## 2. 表格 Schema

文件：

- `frontend/src/components/common/SchemaDataTable.vue`
- `frontend/src/components/common/displaySchema.ts`

### 支持的列类型

- `text`
  普通文本列。
- `meta`
  主信息 + 次信息列，常用于“名称 + 编码 / 描述”。
- `status`
  状态胶囊列，统一复用 `status-pill`。
- `tag`
  标签列，统一复用 `catalog-tag`。
- `actions`
  操作列，通过 action schema 直接生成按钮。

### 推荐字段

- `key`
  列唯一键。
- `label`
  列标题。
- `kind`
  列类型。
- `value`
  主值提取函数。
- `meta`
  次信息提取函数，仅 `meta` 列使用。
- `tone`
  状态色提取函数，仅 `status` 列使用。
- `align`
  对齐方式。
- `width`
  列宽。
- `actions`
  操作列按钮定义。

### 动作 Schema

每个动作支持：

- `key`
- `label`
- `loadingLabel`
- `buttonType`
- `visible`
- `disabled`
- `loading`
- `onClick`

适用场景：

- 详情 / 编辑 / 删除
- 审核 / 确认 / 恢复
- 按权限显示的动作按钮

## 3. 卡片 Schema

文件：

- `frontend/src/components/common/SchemaCatalogGrid.vue`
- `frontend/src/components/common/displaySchema.ts`

### 支持的卡片能力

- 标题
- 顶部标签
- 状态徽标
- 描述说明
- 主元信息区
- 二级元信息区
- 内建动作按钮

### 推荐结构

- `title`
  卡片主标题。
- `tag`
  分类标签。
- `badge`
  状态徽标，可选择 `status` 或 `tag` 模式。
- `description`
  简要说明。
- `metaFields`
  主元信息。
- `secondaryMetaFields`
  二级元信息。
- `actions`
  卡片动作按钮。

## 4. 使用原则

- 能用 schema 表达的内容，不再手写重复 HTML。
- 单元格或卡片里只有少量特殊显示时，优先保留局部 `slot`。
- 若页面结构明显超出标准卡片 / 标准表格，再回退为专用模板。

## 5. 已验证页面

当前已用于验证的平台页面包括：

- 数据源管理
- 设备类型
- 系统配置
- 设备台账
- 字典管理
- 告警记录
- 审计日志
- 权限管理

这些页面覆盖了：

- 普通表格
- 主从双表
- 状态流转动作列
- 卡片状态徽标
- 卡片底部二级信息
- 复杂矩阵页 + 标准筛选栏

## 6. 后续建议

- 增加统一空状态插画 / 文案规范。
- 为 `actions` 支持危险按钮语义。
- 增加批量选择表格能力。
- 为详情页抽取只读字段组 schema。
