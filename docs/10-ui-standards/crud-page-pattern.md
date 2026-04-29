# CRUD 页面母版规范

## 1. 目标

平台内的大量页面都属于“筛选 + 列表 / 卡片 + 弹窗新增 / 编辑 / 详情”的标准治理场景。为了把当前前端沉淀成后续项目都能复用的平台母体，页面必须统一：

- 状态命名
- 弹窗流程
- 筛选写法
- 列表展示
- 表单 schema
- 详情 schema

当前母版能力主要落在以下文件：

- `frontend/src/composables/useCrudDialog.ts`
- `frontend/src/components/common/SchemaFilterBar.vue`
- `frontend/src/components/common/filterSchema.ts`
- `frontend/src/components/common/SchemaDataTable.vue`
- `frontend/src/components/common/SchemaCatalogGrid.vue`
- `frontend/src/components/common/displaySchema.ts`
- `frontend/src/components/common/SchemaForm.vue`
- `frontend/src/components/common/formSchema.ts`
- `frontend/src/components/common/SchemaDetailPanel.vue`
- `frontend/src/components/common/detailSchema.ts`

## 2. 标准页面结构

推荐顺序如下：

1. 页面标题区
2. 统计卡片区
3. 筛选区或主从目录区
4. 列表区或卡片区
5. 新增 / 编辑弹窗区
6. 详情弹窗区

落地要求：

- 页面标题区使用 `MonitorPageHeader`，仅保留标题、说明和右侧操作按钮。
- 统计卡片区使用 `MonitorStatCard`，只展示当前页面治理相关的摘要指标。
- 筛选区、列表区、目录区统一承载在 `page-card` 内，标题统一使用 `MonitorSectionHeader`。
- 新增 / 编辑统一通过 `MonitorModalShell + SchemaForm` 进入。
- 详情统一优先通过 `MonitorModalShell + SchemaDetailPanel` 进入。

## 3. 平台统一状态命名

CRUD 页面统一使用以下命名：

- `loading`
  页面主数据加载中。
- `submitting`
  新增或编辑提交中。
- `modalOpen`
  表单弹窗是否打开。
- `errorMessage`
  页面级加载错误。
- `submitError`
  表单提交错误。
- `submitSuccess`
  表单提交成功提示。
- `editingId`
  当前编辑对象主键。
- `isEditing`
  当前是否处于编辑态。

统一收益：

- 页面间的实现方式和排查路径一致。
- 后续继续抽象脚手架时，不需要兼容各页私有状态机。
- 新成员接手时，可以按同一口径理解所有标准 CRUD 页。

## 4. `useCrudDialog` 约定

文件：

- `frontend/src/composables/useCrudDialog.ts`

职责：

- 托管通用 CRUD 弹窗状态。
- 提供 `startCreate`、`startEdit`、`closeModal`、`resetForm` 等标准动作。
- 统一处理加载错误、提交错误和成功提示。
- 让业务页聚焦在 API 调用、表单映射和业务校验。

核心输入：

- `createEmptyForm`
- `mapEntityToForm`
- `getEntityId`

核心输出：

- 状态：`loading`、`submitting`、`modalOpen`、`errorMessage`、`submitError`、`submitSuccess`、`editingId`、`isEditing`
- 表单：`form`
- 动作：`resetForm`、`closeModal`、`startCreate`、`startEdit`、`runLoad`、`runSubmit`

## 5. `SchemaFilterBar` 约定

文件：

- `frontend/src/components/common/SchemaFilterBar.vue`
- `frontend/src/components/common/filterSchema.ts`

目标：

- 统一筛选栏布局与按钮区。
- 降低页面重复编写 `input`、`select`、查询按钮的成本。
- 让筛选区也具备平台级复用能力。

字段结构：

- `key`
- `label`
- `type`
- `placeholder`
- `options`
- `fullWidth`

## 6. 展示 Schema 约定

文件：

- `frontend/src/components/common/SchemaDataTable.vue`
- `frontend/src/components/common/SchemaCatalogGrid.vue`
- `frontend/src/components/common/displaySchema.ts`

当前已沉淀能力：

- 表格列宽和对齐。
- 主信息 + 次信息复合单元格。
- 状态列快捷写法。
- 标签列快捷写法。
- 操作列按钮 schema。
- 卡片徽标、主次信息、底部元信息、动作区。

辅助标签层：

- `frontend/src/features/system/permissionLabels.ts`
- `frontend/src/features/system/auditLabels.ts`

作用：

- 统一系统标签中文口径。
- 避免页面内部反复维护映射常量。

## 7. 表单与详情 Schema 在 CRUD 中的位置

表单层统一使用：

- `SchemaForm`

详情层统一使用：

- `SchemaDetailPanel`

这意味着标准 CRUD 页面应当优先遵守：

- 表单布局走 schema，而不是页面里重复写骨架。
- 字段错误走统一错误态，而不是各页自己拼提示 DOM。
- 简单联动优先用 `visibleWhen`、`disabledWhen`、`requiredWhen`。
- 详情弹窗的摘要区、字段区、时间线优先走统一 schema。

## 8. 推荐交流程

推荐顺序如下：

1. 页面维护筛选条件和列表数据。
2. 通过 `runLoad` 包裹主数据请求。
3. 通过 `startCreate` 打开新增弹窗。
4. 通过 `startEdit(entity)` 打开编辑弹窗。
5. 提交时通过 `runSubmit` 注入 `create` 与 `update`。
6. 成功后在 `onSuccess` 中刷新页面数据。
7. 只读查看通过详情弹窗打开，不与编辑弹窗混用。

## 9. 页面落地规则

每个标准 CRUD 页面应遵守以下规则：

- 筛选状态只维护查询条件，不与弹窗状态混写。
- 表单初始值必须通过 `createEmptyForm` 统一生成。
- 编辑态表单必须通过 `mapEntityToForm` 回填。
- 页面级错误和提交级错误必须分开展示。
- 新增和编辑优先使用弹窗，不在页面正文直接铺大表单。
- 表格页和卡片页优先接入展示 schema，而不是重复手写结构。
- 标准表单优先接入 `SchemaForm`。
- 标准只读详情优先接入 `SchemaDetailPanel`。
- 简单联动优先扩展 schema，不要轻易退回整页手写。

## 10. 已验证页面

当前已经接入或验证的平台页面包括：

- 系统配置
- 审计日志
- 字典管理
- 权限管理
- 数据源管理
- 设备类型
- 设备台账
- 告警记录

## 11. 下一阶段建议

- 抽取统一列表工具栏和批量操作区。
- 在 `SchemaForm` 上继续补对象选择器、远程搜索和更细粒度校验。
- 在 `SchemaDetailPanel` 上继续补对象跳转块、关联记录块。
- 建立标准 CRUD 页面脚手架，让新模块默认按母版起步。
