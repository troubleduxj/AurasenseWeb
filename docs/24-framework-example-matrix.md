# 24-框架级示例接入矩阵

> 文档目标：回答“基于当前底座起一个新项目或新业务模块时，应该参考哪一种接入范式、复用哪些现成能力、先跑哪些验证”。

---

## 1. 使用方式

当你准备接入一个新业务时，先不要直接写页面或接口，先回答三个问题：

1. 这个模块更像“治理页”、还是“看板页”、还是“流程页”？
2. 这个模块属于平台通用能力，还是明确的业务插件能力？
3. 当前最小目标是“先可运行”，还是“直接做成完整业务闭环”？

本文件就是用来帮助你快速定位范式的。

---

## 2. 范式总览

| 范式 ID | 场景 | 典型页面形态 | 优先入口 | 推荐复用 |
|---------|------|--------------|----------|----------|
| `EX-01` | 设备监控 / 运行看板 | 趋势图、分布图、摘要卡片 | `Dashboard` | workbench surface、ECharts、平台健康聚合 |
| `EX-02` | 台账 / 主数据治理 | 列表、筛选、详情、新增编辑弹窗 | `plugin:create` 默认页骨架 | `SchemaFilterBar`、`SchemaListSection`、`SchemaCrudModal`、`SchemaDetailModal` |
| `EX-03` | 审批 / 工单 / 状态流转 | 列表 + 流程定义 / 实例 / 流转动作 | `plugin:create` + workflow helper | `workflow-example.ts`、系统工作流 API |
| `EX-04` | 平台治理 / 运维中心 | 健康状态、插件、任务、调度、配置 | `platform` 模块 | `system/workbench/overview`、平台诊断页、系统监控页 |
| `EX-05` | 个人工作台 / 轻量入口 | 欢迎、通知、最近访问、收藏、快捷入口 | `home` surface | workbench registry、通知摘要、最近访问与收藏 |

---

## 3. 详细示例矩阵

### 3.1 `EX-01` 设备监控 / 运行看板型

适合场景：

- 设备在线率、离线趋势、告警分类
- 产线监测、站点态势、时序监控
- 强图表、强概览、强可视化模块

当前可直接参考：

- `frontend/src/views/dashboard/`
- `frontend/src/features/dashboard/`
- `frontend/src/views/dashboard/components/SystemOperationsPanel.vue`
- `frontend/src/views/monitor/dashboard/index.vue`

建议接入方式：

1. 如果是系统级 / 平台级看板，优先挂到 `dashboard-system`
2. 如果是某个业务域看板，优先新增独立 `Dashboard` 页面
3. 不要直接塞回 `home`

优先复用能力：

- `system/workbench/overview` 聚合接口
- 平台健康信号 / 插件状态 / 调度摘要
- `@iconify/vue` 图标与统一主题 token
- 现有图表色板和 `monitorChartTokens`

最小验证：

```bash
cd frontend
npm run build
npm run test:e2e:smoke
```

---

### 3.2 `EX-02` 台账 / 主数据治理型

适合场景：

- 设备台账、资产台账、字典维护
- 组织、角色、菜单、配置等治理页
- 列表 + 筛选 + 详情 + 新增编辑的标准后台页

当前可直接参考：

- `npx create-monitor-platform plugin:create <module-name>`
- `docs/10-ui-standards/plugin-page-upgrade-recipes.md`
- `docs/10-ui-standards/system-page-recipes.md`

建议接入方式：

1. 先用 `plugin:create` 生成最小模块
2. 沿着默认生成的 CRUD 骨架逐步替换真实字段
3. 除非是强交互专页，否则不要脱离共享页面骨架重写

优先复用能力：

- `SchemaFilterBar`
- `SchemaListSection`
- `SchemaCrudModal`
- `SchemaDetailModal`
- `Plugin.register_pages()` + `componentMap`

最小验证：

```bash
cd backend
python -m pytest tests/unit/test_<plugin>_plugin.py
python -m pytest tests/integration/test_<plugin>_api_smoke.py

cd ../frontend
npm run test:unit -- src/features/<plugin>/__tests__/navigation.spec.ts
```

---

### 3.3 `EX-03` 审批 / 工单 / 状态流转型

适合场景：

- 工单审批、请假流、领料流、维修流
- 从“草稿 -> 待审 -> 已通过 / 已驳回”这类状态治理
- 需要记录流转历史和触发动作的页面

当前可直接参考：

- `frontend/src/views/system/workflow/index.vue`
- `frontend/src/features/<plugin>/workflow-example.ts`
- `backend/tests/integration/test_<plugin>_workflow_example.py`

建议接入方式：

1. 先确定业务 `entity_type`
2. 用脚手架生成的 helper 改出最小流程定义
3. 先把“创建实例 + 第一步流转”打通，再补复杂审批规则

优先复用能力：

- 系统工作流定义 / 实例 / 流转 API
- `workflow-example.ts`
- `SchemaCrudModal` / `SchemaDetailModal`
- 工作流历史展示与可执行流转动作

最小验证：

```bash
cd backend
python -m pytest tests/integration/test_<plugin>_workflow_example.py

cd ../frontend
npm run test:unit -- src/features/<plugin>/__tests__/workflow-example.spec.ts
```

---

### 3.4 `EX-04` 平台治理 / 运维中心型

适合场景：

- 插件管理、系统监控、配置中心、审计查询
- 任务 / 调度 / API Key / 诊断页
- 偏平台运维、偏框架治理的页面

当前可直接参考：

- `frontend/src/views/platform/plugin-management.vue`
- `frontend/src/views/platform/system-monitor.vue`
- `frontend/src/views/platform/diagnostic-center.vue`
- `frontend/src/views/system/task/index.vue`
- `frontend/src/views/system/scheduled-job/index.vue`

建议接入方式：

1. 如果是框架所有项目都要复用的能力，优先放平台层
2. 如果只是某个业务域才有的治理页，仍应放插件层
3. 优先复用已有系统聚合接口，不要为概览页重复造后端接口

优先复用能力：

- `/api/v1/system/workbench/overview`
- `/api/v1/health` / `/health/ready` / `/health/live`
- `/api/v1/system/plugins`
- `/api/v1/system/scheduled-jobs`
- `/api/v1/system/tasks`

最小验证：

```bash
cd backend
python -m pytest tests/integration/test_platform_framework_flow.py

cd ../frontend
npm run build
npm run test:e2e:smoke
```

---

### 3.5 `EX-05` 首页工作台 / 个人入口型

适合场景：

- 欢迎卡片、通知摘要、最近访问、收藏入口
- 我的待办、我的任务、轻量提醒
- 与“当前登录用户”强相关的轻量信息

当前可直接参考：

- `frontend/src/views/home/index.vue`
- `frontend/src/features/home/widgets/`
- `frontend/src/features/workbench/`
- `docs/22-home-dashboard-governance-plan.md`

建议接入方式：

1. 首页只放“人相关”的内容
2. 重图表、重统计、重业务态势统一进 `Dashboard`
3. 插件如要进首页，只放轻量提醒或入口型 widget

优先复用能力：

- workbench registry / surface 规则
- 最近访问 / 收藏 / 通知摘要组件
- `home` 与 `dashboard-system` / `dashboard-device` surface 治理

最小验证：

```bash
cd frontend
npm run test:e2e:smoke
```

---

## 4. 选型速查

如果你不确定该走哪条路，可以直接按下面判断：

| 问题 | 建议 |
|------|------|
| 主要是表格、筛选、新增编辑？ | 走 `EX-02` |
| 主要是审批、状态流转、历史记录？ | 走 `EX-03` |
| 主要是图表、趋势、告警分布？ | 走 `EX-01` |
| 主要是插件、任务、调度、配置、平台排障？ | 走 `EX-04` |
| 主要是当前用户看到的入口、提醒、最近访问？ | 走 `EX-05` |

---

## 5. 与脚手架、平台层、插件层的关系

### 5.1 默认起手式

对于绝大多数新业务模块，推荐顺序都是：

1. 先执行 `plugin:create`
2. 再决定当前模块属于 `EX-01` / `EX-02` / `EX-03`
3. 最后决定是否需要向 `Dashboard` 或 `home` 注入内容

### 5.2 什么时候不该放平台层

以下情况默认不应进平台层：

- 某个行业才会出现的业务台账
- 某个业务域专有的告警规则
- 某个项目特定的审批流
- 某个插件自己的大屏 / 看板 / 图表

平台层应该只保留：

- 所有项目共用的系统治理能力
- 所有项目共用的框架运维能力
- 所有项目都会依赖的壳层与共享组件

---

## 6. 推荐落地顺序

如果是一个全新的业务域，推荐按下面顺序落：

1. 先用 `EX-02` 做出最小治理页闭环
2. 如果有审批，再补 `EX-03`
3. 如果有可视化，再补 `EX-01`
4. 如果需要用户工作台入口，再补 `EX-05`

这个顺序的好处是：

- 先把数据、权限、菜单、页面闭环跑通
- 再往上叠流程和看板
- 不容易一开始就做成“视觉很多、契约不稳”的脆弱模块

---

## 7. 当前文档配套关系

| 文档 | 用途 |
|------|------|
| `docs/plugin-development-guide.md` | 新插件怎么建 |
| `docs/10-ui-standards/plugin-page-upgrade-recipes.md` | 生成模块后怎么升级成真实页面 |
| `docs/framework-architecture.md` | 平台层 / 插件层 / 页面层边界 |
| `docs/22-home-dashboard-governance-plan.md` | 首页与 Dashboard 如何分工 |
| `docs/23-framework-release-and-deployment-guide.md` | 接入、发布、部署如何验收 |

---

## 8. 一句话结论

**当前框架已经不是“只能起一个新项目模板”，而是已经具备多种可复用接入范式；后续新增业务时，优先先选范式，再选实现，而不是每次从页面和接口结构重新发明一遍。**
