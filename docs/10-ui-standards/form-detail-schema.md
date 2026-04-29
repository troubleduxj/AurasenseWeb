# 表单与详情 Schema 规范

## 1. 目标

在列表、筛选、卡片母版稳定之后，平台还要把“新增 / 编辑 / 查看详情”这层继续抽象成可复用能力：

- 新增 / 编辑弹窗不再每个页面重复手写表单骨架。
- 详情弹窗不再每个页面重复手写摘要卡片、字段区和事件时间线。
- 复杂页面优先通过扩展 schema 能力演进，而不是回退成整页手写模板。

当前统一承载这层能力的组件为：

- `SchemaForm`
- `SchemaDetailPanel`

## 2. SchemaForm

文件：

- `frontend/src/components/common/SchemaForm.vue`
- `frontend/src/components/common/formSchema.ts`

### 2.1 当前支持的字段类型

- `text`
- `number`
- `textarea`
- `select`
- `date`
- `datetime-local`
- `checkbox`

### 2.2 当前支持的核心能力

- 标准输入框、下拉框、文本域、复选框渲染。
- 表单分组 `sections`。
- 字段级错误提示 `errors`。
- 字段说明 `hint`。
- 代码风格文本域 `variant: "code"`。
- 字段联动显示 `visibleWhen`。
- 条件禁用 `disabledWhen`。
- 条件必填 `requiredWhen`。

### 2.3 推荐字段属性

- `key`
  对应表单模型字段名。
- `label`
  中文标题。
- `type`
  字段类型。
- `placeholder`
  输入提示。
- `options`
  下拉选项。
- `fullWidth`
  是否占满整行。
- `disabled`
  静态禁用。
- `required`
  静态必填。
- `rows`
  多行文本高度。
- `min`
  数字 / 日期下限。
- `step`
  数字步长。
- `hint`
  字段说明。
- `variant`
  当前支持 `default` 与 `code`。
- `visibleWhen`
  控制字段是否展示。
- `disabledWhen`
  控制字段是否进入禁用态。
- `requiredWhen`
  控制字段是否进入必填态。

### 2.4 条件规则写法

`visibleWhen`、`disabledWhen`、`requiredWhen` 支持三类写法：

1. 单条规则对象
2. 规则数组
3. 函数 `(model) => boolean`

规则对象当前支持：

- `key`
- `equals`
- `notEquals`
- `in`
- `notIn`
- `truthy`
- `falsy`

示例：

```ts
{
  key: "metadata_config_text",
  label: "元数据配置",
  type: "textarea",
  variant: "code",
  visibleWhen: { key: "device_type_id", truthy: true },
}
```

说明：

- 单条规则适合简单的开关联动。
- 规则数组按“且”关系处理。
- 函数写法只用于确实无法用声明式规则表达的场景。

### 2.5 分组能力

`sections` 适合按“基础信息 / 接入信息 / 治理配置 / 扩展信息”这类结构组织表单。

推荐原则：

- 每组聚焦一个信息域。
- 每组不宜过长，优先拆成 3 到 6 个字段的小块。
- `section.visibleWhen` 用于整组联动，不建议把整张表单的复杂流程都堆在一个 section 内。

### 2.6 错误提示能力

`errors` 使用 `Record<string, string>` 传入，键名与表单字段 `key` 一一对应。

推荐做法：

- 页面内保留自己的校验函数。
- `SchemaForm` 只负责统一展示错误态与错误文案。
- 字段值变更后及时清理对应错误，避免旧错误残留。

### 2.7 适合接入的页面

- 系统配置
- 设备台账
- 数据源管理
- 设备类型
- 字典管理
- 后续的用户管理、菜单管理、角色管理

### 2.8 暂不建议直接使用的情况

- 需要树形选择、上传器、富文本等高级控件。
- 字段联动包含大量异步请求与跨组交叉依赖。
- 页面布局已经不是“标准表单弹窗”，而是专用配置工作台。

遇到这些情况时，优先扩展 schema；只有 schema 成本明显高于收益时再回退为手写模板。

## 3. SchemaDetailPanel

文件：

- `frontend/src/components/common/SchemaDetailPanel.vue`
- `frontend/src/components/common/detailSchema.ts`

### 3.1 当前支持的结构

- 顶部摘要卡片 `summaryItems`
- 分组详情区 `sections`
- 预格式化内容 `preformatted`
- 顶部工具栏 `toolbar slot`
- 事件时间线 `timelines`
- 时间线标题 `timelineTitle`

### 3.2 时间线适用场景

`timelines` 适合承载：

- 审计事件轨迹
- 告警处理过程
- 会话状态演进
- 配置变更链路

每个时间线节点当前支持：

- `label`
- `value`
- `description`
- `meta`
- `tone`

其中 `tone` 建议统一使用：

- `default`
- `info`
- `success`
- `warning`
- `alarm`

### 3.3 字段组织建议

- 摘要卡片只保留最关键的 3 到 4 个字段。
- `sections` 按“身份 / 来源 / 状态 / 载荷 / 处置”这类信息域划分。
- JSON、SQL、配置片段统一使用 `preformatted`。
- 时间线只保留有顺序意义的节点，不要把所有字段都塞进时间线。

### 3.4 适合接入的页面

- 审计日志详情
- 告警记录详情
- 会话详情
- 系统配置详情
- 设备对象详情

## 4. 已验证页面

当前已经通过实际页面验证的页面包括：

- [系统配置](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/system/config/index.vue)
- [设备台账](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/monitor/device/list/index.vue)
- [审计日志](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/system/audit-log/index.vue)
- [告警记录](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/monitor/alarm/records/index.vue)

其中设备台账已经接入字段联动示例：

- 只有在已选择设备类型后，才展示“元数据配置”字段。

## 5. 下一步建议

- 为 `SchemaForm` 继续补充对象选择器、远程搜索下拉等高级控件适配。
- 为 `SchemaDetailPanel` 增加对象跳转块、关联记录块。
- 提炼“详情弹窗母版”与“表单弹窗母版”示例页面，作为新模块默认脚手架。
