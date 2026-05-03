# 新插件页面升级手册

> 目标：回答“用 `plugin:create` 生成模块后，下一步应该怎么把默认页升级成真正可交付的标准页面”。

---

## 1. 适用范围

适用于通过下面命令生成的新业务模块：

```bash
npx create-monitor-platform plugin:create <module-name>
```

默认生成结果已经具备：

- 后端插件骨架
- 前端动态路由接入
- 独立 i18n 文案
- 工作流 helper 与测试模板
- 标准筛选 / 列表 / 新增编辑弹窗 / 详情弹窗骨架

本手册解决的是下一步：

- 如何把默认示例数据替换成真实业务接口
- 如何沿着共享组件体系继续落业务
- 如何避免重新回到一页一套私有样式

---

## 2. 当前默认生成页包含什么

脚手架当前生成的 `frontend/src/views/<module>/index.vue` 已经默认带有：

1. `BaseSectionHeader`
2. `SchemaFilterBar`
3. `SchemaListSection`
4. `SchemaCrudModal`
5. `SchemaDetailModal`
6. 工作流接入说明区

也就是说，生成后的页面已经不是“纯占位页”，而是一个最小标准治理页骨架。

---

## 3. 推荐改造顺序

建议按下面顺序改，而不是一上来就重写整页：

1. 先替换 `fetch<Module>List()`
   把示例列表接口换成真实后端接口
2. 再补 `columns`
   让表格列映射真实业务字段
3. 再补 `filterFields`
   把关键词、状态替换为当前业务真实筛选条件
4. 再补 `formFields`
   把默认名称/状态表单换成真实新增编辑字段
5. 最后补 `detailSummaryItems / detailSections`
   让详情弹窗成为真实查看入口

这个顺序的好处是：

- 每一步都可运行
- 不会打断已有共享母版
- 不容易因为一次改太多而退回私有结构

---

## 4. 第一阶段：替换列表接口

默认脚手架会生成：

- `frontend/src/api/<module>/index.ts`
- `fetch<Module>List()`

第一步建议只做这件事：

```ts
export interface AssetLedgerListItem {
  id: string;
  name: string;
  code: string;
  status: string;
}

export function fetchAssetLedgerList(params?: Record<string, string>) {
  return getJson<AssetLedgerListItem[]>("/api/v1/asset-ledger/list", params);
}
```

页面层不要先急着改布局，先让数据模型变真。

---

## 5. 第二阶段：替换表格列

优先改 `columns`，而不是重写 `SchemaListSection`。

示例：

```ts
const columns = computed<SchemaTableColumn<AssetLedgerListItem>[]>(() => [
  {
    key: "name",
    label: t("assetLedger.columns.name"),
    kind: "meta",
    strong: true,
    meta: (row) => row.code,
  },
  {
    key: "status",
    label: t("assetLedger.columns.status"),
    kind: "status",
    value: (row) => resolveStatusLabel(row.status),
    tone: (row) => (row.status === "enabled" ? "success" : "muted"),
  },
]);
```

建议：

- 主字段优先用 `meta`
- 状态统一用 `status`
- 操作统一保留在 `actions`

---

## 6. 第三阶段：替换筛选区

不要手写一排 input/select/button，优先继续使用 `SchemaFilterBar`。

示例：

```ts
const filterFields: SchemaFilterField[] = [
  {
    key: "keyword",
    label: t("assetLedger.filters.keyword"),
    placeholder: t("assetLedger.filters.keywordPlaceholder"),
  },
  {
    key: "category",
    label: t("assetLedger.filters.category"),
    type: "select",
    options: categoryOptions.value,
  },
];
```

如果筛选项变多：

- 前几个保留为快捷筛选
- 其余交给高级筛选自动折叠

---

## 7. 第四阶段：升级新增编辑弹窗

默认脚手架已经带 `SchemaCrudModal`，建议继续沿着这条线补业务。

示例方向：

```ts
const formFields: SchemaFormField[] = [
  {
    key: "name",
    label: t("assetLedger.fields.name"),
    required: true,
    fullWidth: true,
  },
  {
    key: "owner",
    label: t("assetLedger.fields.owner"),
  },
  {
    key: "status",
    label: t("assetLedger.fields.status"),
    type: "select",
    options: statusOptions,
  },
];
```

规则：

- 标准新增/编辑不要回退成“页面底部表单”
- 复杂字段也优先放进 `SchemaForm`

---

## 8. 第五阶段：升级详情弹窗

默认脚手架已接入 `SchemaDetailModal`，建议把“查看”动作始终接到这套母版。

示例：

```ts
const detailSections = computed<SchemaDetailSection[]>(() => [
  {
    key: "basic",
    title: t("assetLedger.dialogs.detailSectionTitle"),
    fields: [
      { key: "name", label: t("assetLedger.fields.name"), value: detailItem.value?.name },
      { key: "code", label: t("assetLedger.fields.code"), value: detailItem.value?.code },
    ],
  },
]);
```

适合：

- 资产详情
- 台账详情
- 配置详情
- 工单详情

---

## 9. 工作流接入建议

如果模块未来需要审批流，不建议从页面里重新拼接口，优先从脚手架生成的：

- `frontend/src/features/<module>/workflow-example.ts`

开始改。

推荐顺序：

1. 先改 `entity_type`
2. 再改默认状态与 transitions
3. 再把创建流程实例接到真实“提交”动作

这样能保持模块状态流与系统工作流能力对齐。

---

## 10. 什么情况下可以跳出这套母版

以下场景允许不继续沿用默认生成页：

- 模块首页是大型图表看板
- 模块核心是地图、时序、画布、拓扑
- 页面本质不是治理型列表，而是强交互专页

但即便跳出，也仍建议继续复用：

- `SchemaCrudModal`
- `SchemaDetailModal`
- `BaseStatusPill`
- 主题 token

---

## 11. 最终目标

脚手架生成页的正确用法，不是“看完就删掉重写”，而是：

- 把它当成标准共享组件组合的起点
- 一步步替换为真实业务数据与字段
- 在不破坏母版体系的前提下完成业务接入

这样后续模块越多，系统越不会再次回到“每页一套私有结构”的状态。
