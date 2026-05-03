# 系统管理页面示例手册

> 目标：把“系统模块页面应该怎么写”从抽象原则，进一步沉淀为可直接参考的组合模板。

---

## 1. 适用范围

适合以下类型页面：

- 用户、角色、菜单、权限、字典、部门
- 系统配置、会话、任务、调度、通知
- 任何以“治理、维护、列表操作”为核心的系统管理页

不适合：

- 大型看板
- 监测图表页
- 地图、时序、画布等强专页

---

## 2. 推荐页面骨架

系统管理标准页面建议按下面顺序组织：

1. 页面标题区
2. 摘要指标区
3. 筛选区
4. 列表区
5. 新增/编辑弹窗
6. 详情弹窗

推荐组合：

- `MonitorPageHeader`
- `MonitorStatCard`
- `SchemaFilterBar`
- `SchemaListSection`
- `SchemaCrudModal`
- `SchemaDetailModal`

---

## 3. 以“通知管理页”为参考的标准写法

参考文件：

- `frontend/src/views/system/notification/index.vue`

这个页面已经具备典型的系统治理页结构：

- 顶部标题与操作区
- 轻量统计条
- schema 筛选区
- schema 列表区
- 详情弹窗

推荐骨架：

```vue
<template>
  <section class="page-container page-stack">
    <MonitorPageHeader title="通知中心" description="统一查看系统提醒与待处理消息。">
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" @click="loadData">刷新</button>
          <button class="ghost-button" type="button" @click="handleMarkAllRead">全部已读</button>
        </div>
      </template>
    </MonitorPageHeader>

    <div class="summary-strip">
      <MonitorStatCard label="总数" :value="totalCount" tone="accent" />
      <MonitorStatCard label="未读" :value="unreadCount" tone="warning" />
    </div>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :model-value="filters"
      @submit="loadData"
      @reset="resetFilters"
    />

    <SchemaListSection
      :columns="tableColumns"
      :rows="rows"
      :loading="loading"
      :error-message="errorMessage"
      headerless
    />

    <SchemaDetailModal
      :open="Boolean(detailItem)"
      title="通知详情"
      @close="closeDetail"
    />
  </section>
</template>
```

---

## 4. 什么时候要用 `SchemaListSection`

优先使用场景：

- 仍以“表格主列表”为核心
- 需要统一分页、空态、错误态、加载态
- 希望把 header 和列表作为一个治理区整体承载

适合页面：

- 用户管理
- 角色管理
- API Key
- 调度任务
- 任务中心
- 通知中心

如果只是一个极轻量卡片区，才考虑不走它。

---

## 5. 什么时候要用 `MonitorPageHeader`

适合：

- 系统模块首页
- 标准治理页
- 需要右上角操作按钮的页面

推荐承载：

- 页面标题
- 1 行说明
- 刷新 / 新增 / 批量处理等操作

不建议承载：

- 多段说明
- 复杂筛选器
- 大面积业务统计图

---

## 6. 摘要指标区推荐规则

系统管理页如果需要指标区，建议只放轻量治理指标：

- 总数
- 启用数 / 停用数
- 未读 / 待处理
- 在线 / 离线

适合组件：

- `MonitorStatCard`

不建议在系统治理页指标区放：

- 大型趋势图
- 饼图
- 与本页治理目标无关的业务统计

---

## 7. 系统管理页的弹窗规则

### 新增 / 编辑

优先：

- `SchemaCrudModal + SchemaForm`

### 查看详情

优先：

- `SchemaDetailModal + SchemaDetailPanel`

### 轻确认

优先：

- `SchemaActionModal`

统一要求：

- 不在页面底部直接堆新增表单
- 不在单个系统页里再发明一套私有弹窗壳层

---

## 8. 推荐状态命名

系统管理标准页建议统一使用：

- `loading`
- `submitting`
- `errorMessage`
- `submitError`
- `modalOpen`
- `detailItem`
- `page`
- `pageSize`

这样后续页面维护和排查更统一。

---

## 9. 开发时的优先判断

新增系统页时建议按这个顺序判断：

1. 是不是标准治理页？
   如果是，优先套这份母版
2. 能不能用 `SchemaFilterBar + SchemaListSection` 解决？
3. 新增/编辑是否能用标准 CRUD 弹窗？
4. 查看详情是否能用标准详情弹窗？

只有这些都不适合时，才考虑新建页面专属结构。

---

## 10. 当前最适合参考的系统页

优先参考：

- `frontend/src/views/system/notification/index.vue`

后续如果还要补更多“可抄作业”的实例，建议继续沉淀：

- 用户管理页
- 调度任务页
- 工作流页
- 系统配置页

