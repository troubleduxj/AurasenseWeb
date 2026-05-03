# 共享组件使用示例手册

> 目标：补足“知道有这些组件”和“真的会用这些组件”之间的落差。  
> 本文档不追求覆盖全部 props，而是优先给出当前项目里最常用、最容易复用的页面拼装方式。

---

## 1. 适用范围

本文档优先服务以下场景：

- 新增一个标准 CRUD 页面时，不想再从头拼结构
- 新增一个详情弹窗 / 新增弹窗时，不确定该用哪套母版
- 想把页面从大量 scoped 样式回归到共享组件体系
- 想快速判断“这个需求应该用哪个公共组件”

对应目录主要是：

- `frontend/src/components/common`
- `frontend/src/features/workbench/components`
- `packages/ui/src/components`

---

## 2. 最常用组件速查

| 场景 | 优先组件 | 说明 |
|------|----------|------|
| 页面标题区 | `BaseSectionHeader` / 页面专用 header | 标题、说明、右侧按钮 |
| 列表筛选区 | `SchemaFilterBar` | 标准筛选条件区 |
| 列表工具栏 | `SchemaListToolbar` | 标题、描述、按钮、选择计数 |
| 数据表格 | `SchemaDataTable` | 标准治理型列表 |
| 目录/卡片列表 | `SchemaCatalogGrid` | 配置项、资源项、模板项 |
| 新增/编辑弹窗 | `SchemaCrudModal + SchemaForm` | 标准 CRUD 弹窗闭环 |
| 详情弹窗 | `SchemaDetailModal + SchemaDetailPanel` | 标准查看场景 |
| 轻确认弹窗 | `SchemaActionModal` | 单动作确认或补少量字段 |
| 状态标签 | `BaseStatusPill` | 统一状态色与状态语义 |
| 空态 | `BaseEmptyState` | 无数据、无权限、无结果 |
| 工作台卡片容器 | `WorkbenchWidgetShell` | 首页 / Dashboard widget 外壳 |
| 工作台页面容器 | `WorkbenchSurface` | workbench 页面统一布局入口 |

---

## 3. 标准 CRUD 页面示例

适用：

- 系统管理
- 配置管理
- 字典、权限、角色、菜单
- 业务台账类页面

推荐组合：

1. `SchemaListToolbar`
2. `SchemaFilterBar`
3. `SchemaDataTable`
4. `SchemaCrudModal`
5. `SchemaDetailModal`

示例骨架：

```vue
<template>
  <section class="page-card">
    <SchemaListToolbar
      title="设备类型"
      description="维护设备类型、编码和启用状态。"
      :selection-count="selectedRowKeys.length"
      @refresh="loadData"
    >
      <template #actions>
        <BaseButton variant="primary" @click="startCreate">新增类型</BaseButton>
      </template>
    </SchemaListToolbar>

    <SchemaFilterBar
      :schema="filterSchema"
      v-model="filters"
      @submit="loadData"
      @reset="resetFilters"
    />

    <SchemaDataTable
      :columns="columns"
      :rows="rows"
      :loading="loading"
      row-key="id"
    />
  </section>

  <SchemaCrudModal
    v-model:open="modalOpen"
    :title="isEditing ? '编辑设备类型' : '新增设备类型'"
    :submitting="submitting"
    @submit="submit"
  >
    <SchemaForm :schema="formSchema" v-model="form" />
  </SchemaCrudModal>
</template>
```

适用判断：

- 如果你页面的主形态仍是“筛选 + 列表 + 弹窗”，优先走这套
- 不要为单个页面重新造一套工具栏、筛选区和表格外壳

---

## 4. 列表工具栏示例

组件：

- `SchemaListToolbar`

适合承载：

- 标题
- 一句话描述
- 右侧新增/导出/刷新操作
- 已选中数量

示例：

```vue
<SchemaListToolbar
  title="调度任务"
  description="统一管理周期任务、启停状态和最近执行结果。"
  :selection-count="selectedIds.length"
>
  <template #actions>
    <BaseButton @click="reload">刷新</BaseButton>
    <BaseButton variant="primary" @click="openCreate">新建任务</BaseButton>
  </template>
</SchemaListToolbar>
```

不要这样用：

- 把复杂筛选条件塞进 toolbar
- 把大段说明文案塞进 description
- 为每个页面再写一套完全不同的页头结构

---

## 5. 筛选区示例

组件：

- `SchemaFilterBar`
- `filterSchema.ts`

推荐写法：

```ts
const filterSchema = [
  {
    key: "keyword",
    label: "关键词",
    type: "input",
    placeholder: "请输入名称或编码",
  },
  {
    key: "status",
    label: "状态",
    type: "select",
    options: [
      { label: "启用", value: "enabled" },
      { label: "停用", value: "disabled" },
    ],
  },
];
```

搭配模板：

```vue
<SchemaFilterBar
  v-model="filters"
  :schema="filterSchema"
  @submit="loadData"
  @reset="resetFilters"
/>
```

适用判断：

- 标准输入框/下拉/日期类筛选优先走 schema
- 不要每页都重新排一遍搜索框和按钮

---

## 6. 表格列示例

组件：

- `SchemaDataTable`
- `displaySchema.ts`

推荐列定义方向：

```ts
const columns = [
  {
    key: "name",
    label: "名称",
    type: "text",
  },
  {
    key: "status",
    label: "状态",
    type: "status",
    toneMap: {
      enabled: "success",
      disabled: "muted",
    },
  },
  {
    key: "actions",
    label: "操作",
    type: "actions",
    actions: [
      { key: "edit", label: "编辑", tone: "primary" },
      { key: "delete", label: "删除", tone: "danger" },
    ],
  },
];
```

推荐原则：

- 状态统一走 `status`
- 操作统一走 `actions`
- 不要在每个页面手写一套按钮颜色和状态样式

---

## 7. 新增 / 编辑弹窗示例

组件：

- `SchemaCrudModal`
- `SchemaForm`
- `useCrudDialog`

示例：

```vue
<SchemaCrudModal
  v-model:open="modalOpen"
  :title="isEditing ? '编辑角色' : '新增角色'"
  :submitting="submitting"
  :error-message="submitError"
  @submit="handleSubmit"
>
  <SchemaForm :schema="formSchema" v-model="form" />
</SchemaCrudModal>
```

推荐配套：

```ts
const {
  form,
  modalOpen,
  isEditing,
  submitting,
  submitError,
  startCreate,
  startEdit,
  runSubmit,
} = useCrudDialog(...)
```

规则：

- 标准新增/编辑优先走弹窗
- 不要再把大表单直接铺在列表页下方

---

## 8. 详情查看示例

组件：

- `SchemaDetailModal`
- `SchemaDetailPanel`
- `detailSchema.ts`

示例：

```vue
<SchemaDetailModal v-model:open="detailOpen" title="查看任务详情">
  <SchemaDetailPanel :schema="detailSchema" :data="detailData" />
</SchemaDetailModal>
```

适用：

- 会话详情
- 审计详情
- 任务详情
- 设备详情

不要这样用：

- 为了看详情再写一套私有弹窗结构
- 在详情弹窗里混入复杂编辑逻辑

---

## 9. 目录 / 卡片列表示例

组件：

- `SchemaCatalogGrid`

适用：

- 配置模板
- 字典分类
- 插件目录
- 资源卡片列表

示例：

```vue
<SchemaCatalogGrid
  :items="catalogItems"
  empty-title="暂无分类"
  empty-description="新建后会在此处展示。"
/>
```

如果页面核心是“若干对象卡片平铺”，优先考虑它，而不是为每页手写卡片网格。

---

## 10. 状态与空态示例

组件：

- `BaseStatusPill`
- `BaseEmptyState`
- `BaseBanner`

状态示例：

```vue
<BaseStatusPill tone="success" label="运行正常" />
<BaseStatusPill tone="warning" label="待处理" />
<BaseStatusPill tone="danger" label="已失败" />
```

空态示例：

```vue
<BaseEmptyState
  title="暂无任务数据"
  description="切换筛选条件或稍后再试。"
/>
```

规则：

- 状态色必须复用统一 tone
- 不要每页自行发明绿色/黄色/红色块

---

## 11. 工作台 widget 示例

组件：

- `WorkbenchWidgetShell`
- `WorkbenchSurface`

适用：

- 首页个人工作台
- Dashboard 系统看板
- 轻量 widget 卡片

单卡示例：

```vue
<WorkbenchWidgetShell
  eyebrow="Workbench"
  title="最近访问"
  description="快速回到刚刚处理过的页面。"
>
  <div class="widget-list">...</div>
</WorkbenchWidgetShell>
```

整页示例：

```vue
<WorkbenchSurface surface="dashboard-system" />
```

关键规则：

- `home` 只放轻量、用户相关 widget
- 图表、趋势、业务看板优先进 `Dashboard`

---

## 12. 什么时候不该复用这些母版

以下情况允许跳出标准母版：

- 大型监测看板
- 强图表驱动页面
- 时序分析/地图/拓扑/画布类页面
- 明显不是 CRUD、不是目录、不是详情表单的复杂专页

即便如此，也仍建议复用：

- `BaseStatusPill`
- `BaseBanner`
- `BasePanel`
- 主题 token
- 统一弹窗外壳

---

## 13. 新页面开发推荐顺序

建议按下面顺序判断：

1. 是不是标准 CRUD？
   如果是，先看 `SchemaListToolbar / SchemaFilterBar / SchemaDataTable / SchemaCrudModal`
2. 是不是标准详情？
   如果是，先看 `SchemaDetailPanel / SchemaDetailModal`
3. 是不是工作台 / 看板 widget？
   如果是，先看 `WorkbenchWidgetShell / WorkbenchSurface`
4. 只有上述都不匹配时，才考虑新建页面专属结构

---

## 14. 当前优先推荐复用的组件

如果后续要快速减少页面试错成本，优先记住这 8 个：

- `SchemaListToolbar`
- `SchemaFilterBar`
- `SchemaDataTable`
- `SchemaCrudModal`
- `SchemaForm`
- `SchemaDetailModal`
- `SchemaDetailPanel`
- `WorkbenchWidgetShell`

这 8 个基本覆盖当前最常见的页面开发主链路。

---

## 15. 新业务模块最小落地示例

如果你是通过 `create-monitor-platform plugin:create <module-name>` 新建模块，当前推荐的“第一轮最小落地”不是直接大改页面，而是先沿着下面的顺序补业务：

1. 先改 `frontend/src/views/<module>/index.vue`
   把默认的概览卡片替换为 `SchemaListToolbar + SchemaFilterBar + SchemaDataTable`
2. 再补 `SchemaCrudModal + SchemaForm`
   保持新增/编辑仍走统一弹窗，不要回到页面下插表单
3. 如果有查看详情，再补 `SchemaDetailModal + SchemaDetailPanel`
4. 如果需要审批/流转，再从 `workflow-example.ts` 扩展，而不是重写一套流程 helper

推荐理解方式：

- 脚手架生成的是“契约闭环骨架”
- 本文档这些共享组件是“把骨架升级成真实标准页面”的首选积木

因此，新模块开发不建议直接跳到大量 scoped 私有布局，而应优先把脚手架页替换为共享组件组合。
