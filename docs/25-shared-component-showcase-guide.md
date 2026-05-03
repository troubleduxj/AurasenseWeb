# 25-共享组件可视化演示页说明

> 文档目标：说明平台内置“共享组件演示页”的定位、适用场景与推荐使用方式，让 `FND-14` 不只是新增一个页面，而是形成持续可维护的演示入口。

---

## 1. 页面定位

平台已新增可访问演示页：

- 路径：`/platform/component-showcase`
- 页面名：`PlatformComponentShowcase`

该页面不是业务页面，而是框架级演示页，主要作用是：

- 直观展示共享 CRUD、详情、筛选、状态、工作台 widget 的组合效果
- 让新模块开发不再只能读文档，而能直接参考真实页面拼装方式
- 为后续 `FND-14` 扩展成更完整的组件演示站预留承载入口

---

## 2. 当前已覆盖的演示内容

当前页面已覆盖以下几类内容：

- `SchemaListSection` + `SchemaFilterBar`
- `SchemaCrudModal`
- `SchemaDetailModal`
- `SchemaCatalogGrid`
- `BaseStatusPill`
- `BaseEmptyState`
- `WorkbenchWidgetShell`
- `SchemaImportModal`
- `SchemaActionModal`
- `BaseUploader`
- `AuditDiffViewer`

这意味着当前最常见的：

- 标准治理页
- 弹窗新增编辑
- 详情查看
- 卡片目录
- 工作台 widget

都已经有了统一、可交互、可直接观察的参考页。

第二轮补充后，页面已经不只是“看布局”，而是可以直接体验：

- 导入预览与校验
- 风险动作确认弹窗
- 上传列表与状态反馈
- 字段级差异对比

这使它更接近“框架内置活样板页”，而不是静态示意页。

---

## 3. 推荐使用方式

新增模块时，建议顺序改为：

1. 先看 `docs/24-framework-example-matrix.md`，判断属于哪种接入范式
2. 再看 `docs/10-ui-standards/component-usage-recipes.md`，确认推荐组件组合
3. 然后打开 `/platform/component-showcase`，直接参考交互和布局效果
4. 最后再在具体模块里落真实业务字段和接口

这样做的好处是：

- 避免“知道组件名字，但不知道组合出来长什么样”
- 避免页面开发又重新写回一套私有布局
- 让首页 / Dashboard / 系统治理页 / 插件页在体验上更一致

---

## 4. 后续扩展建议

如果继续推进 `FND-14`，下一轮可以补：

- 共享图表容器演示
- 工作流页组合演示
- 系统管理标准页与业务治理页的对比演示
- 更贴近 Storybook 的按组件分类浏览能力

---

## 5. 一句话结论

**当前演示页已经把“共享组件文档”升级成“共享组件可访问样板”，后续新页面开发可以同时参考文档、页面与脚手架，而不再只依赖记忆式复用。**
