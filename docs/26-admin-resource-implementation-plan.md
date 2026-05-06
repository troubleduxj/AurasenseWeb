# Admin Resource 改造实施设计与任务台账

## 1. 文档目的

本文档用于承接当前系统与 `fastapi-admin` 在后台资源驱动能力上的差距分析，并把后续优化工作收口为一份可持续更新的落地文档。

本文档同时承担 4 个角色：

- 设计文档：定义目标架构、数据契约、边界和试点策略
- 改造路线图：分阶段说明 P0 / P1 / P2 的实施内容
- 任务台账：追踪每个任务的状态、范围和输出
- 推进日志：记录每轮已完成事项、风险和下一步

说明：

- 本次改造目标不是机械迁移到 `fastapi-admin`
- 本次改造目标是在现有平台能力之上补齐“资源驱动 Admin 引擎”
- 所有改造必须兼容现有系统管理页面与插件架构，不以推倒重写为前提

## 2. 当前判断

### 2.1 当前系统的强项

当前系统已经具备比 `fastapi-admin` 更强的平台底座：

- 插件发现、依赖排序、启停、迁移、seed、动态路由
- 认证、RBAC、菜单、会话、审计、配置、任务、通知、工作流等平台能力
- Vue 3 前端壳层、组件库、主题体系、工作台和 Dashboard surface 治理

这些能力已经形成平台化产品基础，不应在本次改造中被削弱。

### 2.2 当前系统的主要短板

当前系统在“资源驱动后台框架”这一层仍不够成熟，主要表现为：

- `AdminConfig` 仍偏后端 CRUD 配置，未形成前后端共用的资源契约
- `auto_crud` 仍以基础 CRUD 为主，缺少分页、排序、搜索、筛选、批量动作
- `/api/v1/auto/registry` 元数据不足，前端无法直接据此渲染通用资源页
- 大多数系统页仍是“手工拼装页面”，而不是“资源声明 + 通用渲染”
- 字段类型、过滤器类型、动作类型、关联字段能力仍不完整

### 2.3 改造目标

将当前系统逐步升级为：

`Model / Plugin Resource`
→ `AdminResource 元数据`
→ 后端统一查询与 CRUD 接口
→ 前端通用 ResourcePage 渲染
→ 自动接入权限、菜单、导入导出、审计和插件路由

## 3. 改造原则

### 3.1 兼容优先

- 现有手写页面在改造过程中必须继续可用
- 现有系统接口优先保持兼容，不进行大面积破坏式替换
- `auto_crud` 新能力优先通过增强元数据和统一响应补齐

### 3.2 平台边界优先

- 平台只提供通用资源驱动能力
- 复杂业务工作台、看板、专题页面仍允许保留手写定制
- 不把 `system/config` 这类含平台工作台特化区的页面强行改造成纯通用列表页

### 3.3 试点先行

- 先做后端资源契约与元数据增强
- 再新增前端通用资源页
- 首个完整试点优先选择低风险页面

### 3.4 文档与代码同步推进

- 每次推进必须同步更新本文档中的状态、已完成项、风险和下一步
- 不再单独维护“另一个版本”的实施清单，本文档作为唯一推进台账

## 4. 目标架构

### 4.1 目标分层

```text
Plugin / System Model
  -> AdminResource declaration
  -> AdminRegistry / ResourceRegistry
  -> Auto CRUD + Query Engine
  -> /api/v1/auto/registry resource metadata
  -> Frontend ResourcePage renderer
  -> Shared schema widgets / filters / actions
```

### 4.2 目标角色划分

后端负责：

- 统一资源声明
- 统一权限码、路径、查询、动作、批量动作
- 返回可直接渲染的 registry 元数据

前端负责：

- 根据 registry 元数据生成列表、筛选、表单、详情和动作区域
- 将字段类型映射到已有 Schema 组件体系
- 允许局部自定义 slot 覆盖通用渲染

插件负责：

- 声明资源
- 声明业务特有字段、动作、筛选器和页面元数据
- 在必要场景下注入自定义渲染器和扩展动作

## 5. 目标数据契约

### 5.1 后端 AdminResource 契约草案

后端资源配置目标字段如下：

| 字段 | 说明 |
| --- | --- |
| `model` | SQLAlchemy 模型 |
| `name` | 资源唯一标识，默认取模型名 |
| `label` | 资源显示名称 |
| `group` | 资源分组，如 `system` / `monitor` |
| `icon` | 资源图标 |
| `path` | auto 路由路径片段 |
| `list_fields` | 列表展示字段 |
| `detail_fields` | 详情展示字段 |
| `form_fields` | 表单字段 |
| `filter_fields` | 筛选字段 |
| `search_fields` | 搜索字段 |
| `sort_fields` | 可排序字段 |
| `default_sort` | 默认排序 |
| `page_size` | 默认分页大小 |
| `page_size_options` | 可选分页大小 |
| `permissions` | 支持的动作权限 |
| `permission_*` | 自定义权限码覆盖 |
| `actions` | 行级动作元数据 |
| `bulk_actions` | 批量动作元数据 |
| `importable` | 是否支持导入 |
| `exportable` | 是否支持导出 |
| `readonly_fields` | 只读字段 |
| `field_overrides` | 字段类型与展示覆盖配置 |
| `description` | 资源说明 |

### 5.2 字段元数据草案

字段元数据目标结构：

| 字段 | 说明 |
| --- | --- |
| `name` | 字段名 |
| `label` | 字段标签 |
| `kind` | `string/number/boolean/datetime/date/text/json/enum/fk/m2m/uuid` |
| `nullable` | 是否可空 |
| `required` | 是否必填 |
| `read_only` | 是否只读 |
| `searchable` | 是否参与搜索 |
| `filterable` | 是否可筛选 |
| `sortable` | 是否可排序 |
| `visible_in_list` | 列表显示 |
| `visible_in_detail` | 详情显示 |
| `visible_in_form` | 表单显示 |
| `choices` | 枚举可选值 |
| `placeholder` | 表单占位 |
| `help_text` | 帮助说明 |

### 5.3 Registry 接口响应目标

目标接口：

- `GET /api/v1/auto/registry`
- `GET /api/v1/auto/{resource}`

`/api/v1/auto/registry` 目标返回字段：

| 字段 | 说明 |
| --- | --- |
| `name` | 资源名 |
| `model` | 模型名 |
| `label` | 显示名 |
| `group` | 资源组 |
| `icon` | 图标 |
| `path` | API 路径片段 |
| `base_path` | 完整 API 前缀 |
| `description` | 资源说明 |
| `permission_codes` | 资源权限码 |
| `list_fields` | 列表字段 |
| `detail_fields` | 详情字段 |
| `form_fields` | 表单字段 |
| `filter_fields` | 筛选字段 |
| `search_fields` | 搜索字段 |
| `sort_fields` | 排序字段 |
| `default_sort` | 默认排序 |
| `page_size` | 默认分页大小 |
| `page_size_options` | 分页选项 |
| `capabilities` | create/update/delete/import/export/bulk-actions |

### 5.4 列表接口目标响应

当前 `GET /api/v1/auto/{resource}` 直接返回数组，目标升级为：

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 20
}
```

支持的通用 query 参数：

- `page`
- `page_size`
- `sort`
- `q`
- 动态筛选字段，如 `status=enabled`

## 6. 前端目标设计

### 6.1 通用资源页目标

计划新增通用资源页能力：

- `useResourceRegistry`
- `useResourcePage`
- `ResourcePage.vue`
- 资源渲染类型定义

这层优先复用现有组件：

- `SchemaFilterBar`
- `SchemaListSection`
- `SchemaCrudModal`
- `SchemaForm`
- `SchemaDetailPanel`

### 6.2 自定义扩展策略

前端资源页不追求 100% 全自动，而采用“通用渲染 + 局部覆盖”策略：

- 默认字段走统一映射
- 复杂字段允许 `slot` 覆盖
- 页面允许在通用资源页之上插入“工作台 / 摘要 / 提示区”

这样可以兼容 `system/config` 这类既有通用 CRUD 又有平台工作台特化区的页面。

## 7. 首批试点策略

### 7.1 试点分层

首批试点分两层：

- 基础试点：先完成后端资源契约与 registry 元数据增强
- 页面试点：首个完整接入通用资源页的页面，优先选择简单系统页

### 7.2 页面优先级

推荐顺序：

1. `monitor/device-type`
2. `monitor/datasource`
3. `system/dict`
4. `system/dept`
5. `system/config`

### 7.3 为什么首个试点调整为 `monitor/device-type`

原计划曾考虑 `system/dict` 或 `system/dept` 作为首个试点，但在代码复核后发现：

- `system/dict` 是“字典类型 + 字典数据”的双实体主从页面
- `system/dept` 是树表结构，不是标准平铺资源列表

它们都不适合作为第一批“最小通用资源页”试点。

`monitor/device-type` 更适合作为首个试点，因为它具备以下特征：

- 已经存在对应的 auto CRUD 资源
- 数据结构是单资源平铺列表
- 表单结构相对标准
- 只需要少量 JSON 字段适配即可完成闭环验证

### 7.4 为什么暂不把 `system/config` 作为第一个纯通用试点

`system/config` 虽然适合作为资源化对象，但当前页面包含明显的平台工作台特化区：

- 平台预设卡片
- 结构化 JSON 编辑区
- 工作台分组与快捷定位

因此它适合做“第二阶段试点”：

- 保留定制工作台区
- 列表、筛选、表单逐步接入统一资源元数据

## 8. 分阶段实施计划

### 8.1 P0：资源契约与查询能力打底

P0 目标：

- 升级 `AdminConfig` 为更完整的 `AdminResource` 契约
- 完善 `auto_crud` 查询能力
- 增强 `/auto/registry`
- 保持现有页面继续可用

P0 任务：

- P0-1：增强 registry 元数据结构
- P0-2：统一字段元数据推导
- P0-3：增强 auto_crud 列表查询能力
- P0-4：补充分页响应结构
- P0-5：补充单元测试与主链路测试

### 8.2 P1：前端通用资源页接入

P1 目标：

- 新增前端 `ResourcePage`
- 让首个系统页走通完整资源驱动渲染

P1 任务：

- P1-1：前端资源类型定义
- P1-2：registry 拉取与缓存
- P1-3：表格 / 表单 / 筛选适配器
- P1-4：试点页面迁移

### 8.3 P2：平台增强联动

P2 目标：

- 将导入导出、审计、任务、通知、工作流动作接入资源层

P2 任务：

- P2-1：导入导出接入
- P2-2：审计联动增强
- P2-3：任务型批处理动作
- P2-4：关联字段和远程选择器增强

## 9. 任务台账

状态说明：

- `pending`：未开始
- `in_progress`：进行中
- `done`：已完成
- `blocked`：受阻

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| P0-1 | P0 | 设计并实现增强版 AdminResource / AdminConfig 元数据 | `done` | 已完成后端契约扩展，保留原有插件注册方式 |
| P0-2 | P0 | 为 registry 补齐字段元数据、路径和能力描述 | `done` | `/api/v1/auto/registry` 已返回 fields、capabilities、base_path 等元数据 |
| P0-3 | P0 | 为 auto_crud 列表接口补充分页、排序、搜索、筛选 | `done` | 已支持 `page/page_size/q/sort` 与配置化 filter_fields |
| P0-4 | P0 | 统一 auto_crud 列表响应结构 | `done` | 已从数组升级为分页对象 |
| P0-5 | P0 | 更新单元测试与主链路测试 | `done` | 已完成相关测试更新并通过验证 |
| P1-1 | P1 | 设计前端资源页类型和 composables | `done` | 已新增 resourceTypes、registry composable 与 adapter |
| P1-2 | P1 | 实现前端 ResourcePage 通用页面 | `done` | 已完成最小可用 ResourcePage |
| P1-3 | P1 | 选择首个资源页试点接入 | `done` | 已调整为 `monitor/device-type` 并完成接入 |
| P1-4 | P1 | 接入第二个平铺资源页试点 | `done` | 已完成 `monitor/datasource` 接入 |
| P1-5 | P1 | 为 ResourcePage 增加摘要区与详情弹窗 | `done` | 已完成并接入两个试点资源 |
| P1-6 | P1 | 让 `system/config` 进入“定制区 + 通用资源区”混合模式 | `done` | 保留平台配置工作台，同时接入 `SystemConfigEntry` 资源元数据、筛选和摘要 |
| P1-7 | P1 | 抽取树表资源通用适配器 | `done` | 已从 `system/dept` 沉淀树构建、扁平化、展开状态工具 |
| P1-8 | P1 | 抽取树表资源通用列表组件 | `done` | 已新增 `TreeResourceListSection` 并让 `system/dept` 接入展示层 |
| P1-9 | P1 | 接入第二个树表页面验证复用性 | `done` | 已让 `system/menu` 接入树资源工具与 `TreeResourceListSection` |
| P1-10 | P1 | 抽取树资源状态 composable | `done` | 已新增 `useTreeResourceState` 并接入 `system/dept`、`system/menu` |
| P1-11 | P1 | 抽取主从资源状态 composable | `done` | 已新增 `useMasterDetailResourceState` 并接入 `system/dict` |
| P1-12 | P1 | 抽取主从资源展示 section | `done` | 已新增 `MasterDetailResourceSection` 并接入 `system/dict` |
| P1-13 | P1 | 增强主从资源 section 的从表默认渲染 | `done` | `MasterDetailResourceSection` 已支持 detail table，`system/dict` 从表接入 |
| P1-14 | P1 | 让 `system/menu` 进入树资源混合元数据模式 | `done` | 后端注册 `SystemMenu` 只读资源，前端菜单页加载资源元数据并复用通用摘要 |
| P1-15 | P1 | 让 `system/role` 进入复杂资源混合元数据模式 | `done` | 后端注册 `SystemRole` 只读资源，前端角色页加载资源元数据并保留授权矩阵业务逻辑 |
| P1-16 | P1 | 让 `system/user` 进入复杂资源混合元数据模式 | `done` | 后端注册 `SystemUser` 安全只读资源，前端用户页加载资源元数据并保留密码/角色业务表单 |
| P1-17 | P1 | 让 `system/permission` 接入资源元数据依赖 | `done` | 权限矩阵页加载 `SystemMenu` / `SystemRole` 元数据，保持矩阵分析页面形态 |
| P2-1 | P2 | 导入导出能力接入资源层 | `done` | auto CRUD 已支持配置化 JSON/CSV 导出与 JSON 导入，首批在 `DeviceType` / `Datasource` 开启 |
| P2-2 | P2 | 审计日志与资源动作联动增强 | `done` | create/update/delete/export/import/bulk-delete 已自动记录资源审计 |
| P2-3 | P2 | 批量动作与后台任务联动 | `done` | 已提供通用 bulk-delete，并通过任务队列记录批量动作结果 |
| P2-4 | P2 | 复杂字段类型与关联选择器增强 | `done` | 字段元数据已支持 relation 信息和 FK 推导，前端类型契约已补齐 |
| P3-1 | P3 | 导入流程 dry-run 预检 | `done` | `POST /api/v1/auto/{resource}/import?dry_run=true` 已支持只校验不落库，并返回 `dry_run/valid` 统计 |
| P3-2 | P3 | relation/FK 字段远程选择器 | `done` | `ResourcePage` 已根据 `relation.remote_options_path` 拉取远程选项，并将 FK/relation 字段渲染为 select |
| P3-3 | P3 | 资源注册表运行时一致性与前端缓存自愈 | `done` | 已定位 8000 端口运行旧后端进程导致 system 资源缺失，并为前端元数据加载增加缺失时强制刷新 registry 的兜底 |
| P3-4 | P3 | API 文档 OpenAPI 生成稳定性修复 | `done` | 已修复 auto CRUD 动态 schema 在 OpenAPI 生成时出现 `ForwardRef('CreateSchema')` 未解析导致 `/openapi.json` 500 的问题 |
| P4-1 | P4 | 运行时 admin resource 诊断健康检查 | `done` | 新增 `/api/v1/health/admin-resources`，统一检查插件、资源注册表和 OpenAPI 生成状态 |
| P4-2 | P4 | 页面资源化覆盖矩阵收口 | `done` | 已按纯资源页、混合资源页、特殊业务页梳理当前页面覆盖边界，作为后续核查基线 |
| P4-3 | P4 | API 文档与资源诊断 E2E 冒烟护栏 | `done` | 新增 Playwright 用例覆盖 `/openapi.json`、`/api/v1/health/admin-resources` 与 API 文档页入口 |
| P4-4 | P4 | 导入预检字段级错误结构 | `done` | 导入 dry-run 响应新增 `errors[].fields`，前端导入提示可显示行号、字段和具体错误 |
| P4-5 | P4 | relation 远程选择器搜索与分页加载 | `done` | 通用表单 select 支持远程搜索提示，ResourcePage relation 选项改为首屏分页加载并支持 `q` 搜索 |
| P4-6 | P4 | 导入结果详情面板 | `done` | ResourcePage 新增最近一次导入结果弹窗，展示统计、行级错误和字段级错误明细 |
| P4-7 | P4 | 敏感资源字段暴露与权限边界复核 | `done` | AdminConfig 默认排除敏感字段，auto CRUD 对 secret 配置值脱敏，并补充注册资源安全测试 |
| P4-8 | P4 | 导入错误报告下载 | `done` | 导入结果面板支持下载 JSON/CSV 错误报告，便于运营分派和修正源文件 |
| P4-9 | P4 | secret 配置脱敏占位符误写保护 | `done` | 系统配置更新遇到 `******`/`********` 占位符时保留原值，避免脱敏值误写回数据库 |
| P4-10 | P4 | 导入错误报告原始行映射 | `done` | 导入结果和 JSON/CSV 错误报告新增原始导入记录片段，便于按行定位源数据问题 |
| P4-11 | P4 | 导入批次元数据基础契约 | `done` | 通用导入响应新增 batch_id、task_id、status、total，并投递导入摘要到任务队列视图，为后续批次历史做铺垫 |
| P4-12 | P4 | 导入批次持久化模型 | `done` | 新增 AdminImportBatch 模型、迁移和记录服务，通用导入执行后持久化批次摘要与错误摘要 |
| P4-13 | P4 | 导入批次列表与详情 API | `done` | 新增 `/system/import-batches` 列表与详情接口，支持资源、状态、dry-run、操作者和关键词过滤 |
| P4-14 | P4 | 前端导入批次历史入口 | `done` | 通用资源页新增导入历史入口，按当前资源拉取批次列表并展示状态、统计、操作者和错误摘要 |
| P4-15 | P4 | 导入历史分页筛选与批次详情面板 | `done` | 导入历史弹窗新增状态筛选、分页、批次详情、错误摘要和报告快照展示 |
| P4-16 | P4 | 服务端导入批次报告下载 | `done` | 新增批次 JSON/CSV 报告下载接口，并在前端批次详情提供下载入口 |
| P4-17 | P4 | 导入批次异步进度契约 | `done` | 已补齐 processed、progress、can_cancel、can_retry 字段，导入响应、批次历史、详情和报告均可展示进度与后续动作能力 |

## 10. 本轮推进记录

### 10.1 本轮目标

本轮推进聚焦：

- 新增统一实施文档
- 明确后端优先、页面兼容、试点分层策略
- 开始实现 P0-1 与 P0-2 的后端基础改造

### 10.2 已完成

- 完成当前系统与 `fastapi-admin` 的差距复核
- 确认当前项目强项是平台底座，不是简单 admin 页面数量
- 明确首轮不进行破坏式页面替换
- 建立本文档作为唯一实施设计与任务台账
- 完成 `backend/app/platform/admin/registry.py` 的增强版资源契约扩展
- 完成 `backend/app/platform/admin/auto_crud.py` 的分页、搜索、排序、筛选增强
- 完成 `/api/v1/auto/registry` 元数据输出增强
- 完成相关单元测试与 auto CRUD 主链路测试更新

### 10.3 当前进行中

- P1 延伸阶段：为第二个资源页试点和系统页混合接入做准备

### 10.4 风险与注意事项

- 当前仓库存在大量未提交变更，本次改造必须避免影响无关文件
- `system/config` 页面有较强平台定制能力，不适合直接粗暴替换
- 现有 `auto_crud` 测试对旧响应结构有依赖，改造时需同步调整测试

### 10.5 本轮实现结果

本轮代码层已完成：

- `AdminConfig` 已具备资源级元数据能力
- registry 已返回：
  - `name`
  - `label`
  - `group`
  - `path`
  - `base_path`
  - `fields`
  - `capabilities`
  - `actions`
  - `bulk_actions`
- auto CRUD 列表接口已返回分页对象：
  - `items`
  - `total`
  - `page`
  - `page_size`
- auto CRUD 已支持：
  - `page`
  - `page_size`
  - `q`
  - `sort`
  - `filter_fields` 对应 query 参数

### 10.6 验证记录

已通过验证：

- `backend/tests/unit/test_admin_registry.py`
- `backend/tests/unit/test_auto_crud.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`

说明：

- 测试通过使用的是 `backend/.venv`
- 从仓库根目录直接执行 pytest 会受本机默认 Python 环境影响

### 10.7 下一步

1. 扩展 `ResourcePage` 对资源摘要、详情面板和更丰富字段渲染的支持
2. 推进第二个试点页面，优先考虑 `monitor/datasource`
3. 再评估 `system/dict` 与 `system/dept` 的主从 / 树表特化适配方案
4. 继续推进 `system/config` 的“工作台特化区 + 通用资源区”混合接入

## 11. P1 本轮推进记录

### 11.1 本轮新增内容

前端已新增：

- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/resourceAdapters.ts`
- `frontend/src/features/admin/useAdminResourceRegistry.ts`
- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/api/admin/resources.ts`
- `frontend/src/views/monitor/device/type/ResourceDeviceTypePage.vue`

同时已将：

- `frontend/src/views/monitor/device/type/index.vue`

切换为新的资源页实现入口。

### 11.2 本轮后端联动修正

为保证前端试点可在真实权限体系下工作，已同步增强：

- `backend/app/plugins/monitor/__init__.py`

包括：

- 为 `DeviceType` / `Datasource` 补齐 `label`、`description`
- 增加 `form_fields`、`detail_fields`、`filter_fields`
- 为 `DeviceType` 显式绑定监控模块既有权限码
- 为关键字段补齐 `field_overrides`

### 11.3 本轮验证

已通过：

- `frontend npm run build`

说明：

- 当前验证是“类型检查 + 生产构建”级别
- 尚未补充 `ResourcePage` 的前端单元测试

## 12. P1 延伸推进记录

### 12.1 本轮目标

本轮继续围绕通用资源页推进：

- 补齐服务端分页在前端表格层的显示契约
- 接入第二个平铺资源试点 `monitor/datasource`
- 保持生产构建通过

### 12.2 已完成

已增强：

- `frontend/src/components/common/SchemaDataTable.vue`
- `frontend/src/components/common/SchemaListSection.vue`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- `SchemaDataTable` 支持外部 `total`
- `SchemaDataTable` 支持 `remotePagination`
- `SchemaListSection` 可透传服务端分页参数
- `ResourcePage` 首次挂载会自动加载资源数据
- `ResourcePage` 的列表 meta 使用服务端 `total`

已新增：

- `frontend/src/views/monitor/datasource/ResourceDatasourcePage.vue`

已切换：

- `frontend/src/views/monitor/datasource/index.vue`

### 12.3 当前试点状态

已接入通用资源页的平铺资源：

- `monitor/device-type`
- `monitor/datasource`

### 12.4 本轮验证

已通过：

- `frontend npm run build`

### 12.5 下一步

1. 为 `ResourcePage` 增加可选摘要区，承接原页面的统计卡片能力
2. 为 `ResourcePage` 增加详情抽屉 / 详情面板，避免通用页只停留在列表与编辑
3. 评估 `system/config` 的混合接入方式
4. 为 `system/dict` 设计主从资源页适配
5. 为 `system/dept` 设计树表资源页适配

## 13. P1 详情与摘要增强记录

### 13.1 本轮目标

本轮目标是让通用资源页从“列表 + 新增 / 编辑”升级为更接近真实管理页的形态：

- 页面顶部可展示资源摘要指标
- 点击列表行可查看详情
- 试点页面可按业务语义自定义详情字段

### 13.2 已完成

已增强：

- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/views/monitor/device/type/ResourceDeviceTypePage.vue`
- `frontend/src/views/monitor/datasource/ResourceDatasourcePage.vue`

新增能力：

- `ResourcePage` 支持 `buildSummaryItems`
- `ResourcePage` 支持 `buildDetailSections`
- `ResourcePage` 支持 `buildDetailSummaryItems`
- `ResourcePage` 支持自定义详情标题与描述
- 列表行点击打开 `SchemaDetailModal`

### 13.3 试点接入效果

`monitor/device-type` 已接入：

- 类型总数
- 启用类型数
- 业务分类数
- 基础信息详情
- 元数据 JSON 详情

`monitor/datasource` 已接入：

- 数据源总数
- 启用节点数
- 协议类型数
- 基础信息详情
- 连接配置 JSON 详情
- 轮询配置 JSON 详情

### 13.4 验证

已通过：

- `frontend npm run build`

### 13.5 下一步

1. 抽象通用默认摘要生成器，减少每个资源页重复写统计逻辑
2. 推进 `system/config` 混合接入
3. 设计 `system/dict` 主从资源页适配器
4. 设计 `system/dept` 树表资源页适配器

## 14. P1 详情编辑闭环记录

### 14.1 本轮目标

本轮继续收敛通用资源页的基础操作闭环：

- 用户从列表进入详情后，可以直接从详情进入编辑
- 编辑入口仍复用资源权限与能力配置，不绕过 `canUpdate`
- 保持两个试点资源页无需重复实现该交互

### 14.2 已完成

已增强：

- `frontend/src/features/admin/ResourcePage.vue`

新增能力：

- `SchemaDetailModal` 工具栏接入通用资源页
- 当资源具备更新能力且当前用户有更新权限时，详情弹窗展示“编辑”按钮
- 点击详情弹窗“编辑”按钮后，关闭详情弹窗并打开当前记录的编辑弹窗

### 14.3 验证

已通过：

- `frontend npm run build`

### 14.4 下一步

1. 推进 `system/config` 混合接入
2. 设计 `system/dict` 主从资源页适配器
3. 设计 `system/dept` 树表资源页适配器

## 15. P1 默认摘要生成器记录

### 15.1 本轮目标

本轮目标是减少资源试点页的重复统计逻辑，让资源页只声明摘要指标，而不是每页手写过滤、计数和去重。

### 15.2 已完成

已增强：

- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/resourceAdapters.ts`
- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/views/monitor/device/type/ResourceDeviceTypePage.vue`
- `frontend/src/views/monitor/datasource/ResourceDatasourcePage.vue`

新增能力：

- 新增 `ResourceSummaryItem` 类型，作为通用资源摘要展示契约
- 新增 `buildResourceSummaryItems`
- 支持 `total`
- 支持按布尔字段统计 `truthy-count`
- 支持按字段去重统计 `distinct-count`
- 支持忽略空值的去重统计

试点页变化：

- `monitor/device-type` 改为声明式摘要配置
- `monitor/datasource` 改为声明式摘要配置

### 15.3 验证

已通过：

- `frontend npm run build`

### 15.4 下一步

1. 设计 `system/dict` 主从资源页适配器
2. 设计 `system/dept` 树表资源页适配器

## 16. P1 系统配置混合接入记录

### 16.1 本轮目标

本轮目标是推进 `system/config` 的混合资源化接入：

- 让系统配置进入资源注册表
- 避免自动 CRUD 绕过现有业务校验、审计和平台设置刷新
- 前端保留配置工作台与预设配置体验，同时接入资源元数据生成能力

### 16.2 后端已完成

已增强：

- `backend/app/platform/admin/auto_crud.py`
- `backend/app/core/config.py`

已新增：

- `backend/app/plugins/system/__init__.py`

能力变化：

- 自动 CRUD 路由生成开始尊重 `AdminConfig.permissions` 推导出的 capabilities
- 当资源只声明 `view` 时，只挂载列表与详情端点，不再无条件暴露新增、更新、删除端点
- 新增 `system` 基础插件，注册 `SystemConfigEntry` 的资源元数据
- `system` 基础插件默认随平台加载，`PLUGINS=monitor` 时最终加载顺序包含 `system` 与 `monitor`
- `SystemConfigEntry` 当前只作为只读自动资源注册，新增/更新仍走现有 `/api/v1/system/configs` 业务 API

### 16.3 前端已完成

已增强：

- `frontend/src/views/system/config/index.vue`

能力变化：

- 页面启动时尝试加载资源注册表中的 `SystemConfigEntry`
- 资源元数据可用时，筛选栏基于 `buildResourceFilterFields` 生成，并将通用 `q` 映射到现有业务 API 的 `keyword`
- 摘要区改为复用 `buildResourceSummaryItems`
- 值类型选项优先使用资源字段 `value_type` 的 choices
- 资源注册表不可用时保留旧的兼容筛选逻辑，不阻断配置中心使用
- 配置新增、更新、预设、JSON 格式化和平台设置刷新仍保留原业务路径

### 16.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

### 16.5 下一步

1. 设计 `system/dept` 树表资源页适配器
2. 将更多系统页按“纯资源页 / 混合资源页 / 特殊资源页”分层接入

## 17. P1 字典主从资源接入记录

### 17.1 本轮目标

本轮目标是推进 `system/dict` 的主从资源化接入：

- `SystemDictType` 作为主资源进入资源注册表
- `SystemDictData` 作为从资源进入资源注册表
- 保留现有字典业务 API，避免绕过审计、系统字典删除保护和默认项归一化
- 前端主从页面开始复用资源元数据和通用摘要生成器

### 17.2 后端已完成

已增强：

- `backend/app/plugins/system/__init__.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`

能力变化：

- `SystemDictType` 注册为只读自动资源
- `SystemDictData` 注册为只读自动资源
- 两个资源均使用 `system:dictionary:view` 作为查看权限
- 新增 / 更新 / 删除权限码仍写入资源元数据，但自动 CRUD 不挂载对应变更端点
- 字典写操作继续走 `/api/v1/system/dicts/types` 与 `/api/v1/system/dicts/data`

设计取舍：

- 不直接使用自动 CRUD 写入字典数据，因为现有服务层包含：
  - 字典类型编码唯一性校验
  - 系统字典类型删除保护
  - 字典项同类型下值唯一性校验
  - 默认字典项归一化
  - 审计日志记录

### 17.3 前端已完成

已增强：

- `frontend/src/views/system/dict/index.vue`

能力变化：

- 页面启动时加载 `SystemDictType` 与 `SystemDictData` 资源元数据
- 字典类型筛选栏优先基于 `SystemDictType` 元数据生成
- 字典数据筛选栏优先基于 `SystemDictData` 元数据生成
- 通用 `q` 字段映射到现有业务 API 使用的 `keyword`
- 从资源筛选中隐藏 `dict_type_id`，因为主从上下文由当前选中的字典类型提供
- 摘要卡片改为复用 `buildResourceSummaryItems`
- 资源注册表不可用时保留旧的兼容筛选逻辑

### 17.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

### 17.5 下一步

1. 抽象 `TreeResourcePage`，承接部门这类树表资源页面
2. 抽象 `MasterDetailResourcePage`，承接字典这类主从资源页面
3. 评估系统页是否进一步迁移表格列与表单字段到资源元数据声明

## 18. P1 部门树表资源接入记录

### 18.1 本轮目标

本轮目标是推进 `system/dept` 的树表资源化接入：

- `SystemDepartment` 进入资源注册表
- 保留现有部门树表交互
- 保留现有部门业务 API，避免绕过父子约束、删除保护和审计记录
- 前端树表页面开始复用资源元数据和通用摘要生成器

### 18.2 后端已完成

已增强：

- `backend/app/plugins/system/__init__.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`

能力变化：

- `SystemDepartment` 注册为只读自动资源
- 使用 `system:department:view` 作为查看权限
- 新增 / 更新 / 删除权限码写入资源元数据，但自动 CRUD 不挂载对应变更端点
- 部门写操作继续走 `/api/v1/system/departments`

设计取舍：

- 不直接使用自动 CRUD 写入部门数据，因为现有服务层包含：
  - 部门编码唯一性校验
  - 父部门存在校验
  - 禁止部门把自己设为父级
  - 存在子部门时禁止删除
  - 审计日志记录

### 18.3 前端已完成

已增强：

- `frontend/src/views/system/dept/index.vue`

能力变化：

- 页面启动时加载 `SystemDepartment` 资源元数据
- 筛选栏优先基于 `SystemDepartment` 元数据生成
- 通用 `q` 字段映射到现有业务 API 使用的 `keyword`
- 摘要卡片改为复用 `buildResourceSummaryItems`
- 根部门统计保留树结构业务计算
- 资源注册表不可用时保留旧的兼容筛选逻辑
- 树表展开 / 折叠、父级选择、新增、编辑、删除仍走现有页面逻辑和业务 API

### 18.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

说明：

- 第一次前端构建使用 120 秒超时，构建未失败但命中超时
- 第二次使用 240 秒超时，构建通过，用时约 2 分 11 秒

### 18.5 下一步

1. 抽象 `TreeResourcePage`，沉淀树表资源页通用能力
2. 抽象 `MasterDetailResourcePage`，沉淀主从资源页通用能力
3. 评估 `system/user`、`system/role` 等更复杂系统页的资源化边界

## 19. P1 资源元数据加载共性沉淀记录

### 19.1 本轮目标

本轮目标是在抽象 `TreeResourcePage` 与 `MasterDetailResourcePage` 之前，先沉淀已经在多个系统页重复出现的资源元数据加载逻辑：

- 按模型名加载资源注册表元数据
- 支持一个页面加载一个或多个资源
- 加载失败或资源缺失时进入兼容模式
- 页面继续保留自身业务 API 与特殊交互

### 19.2 已完成

已新增：

- `frontend/src/features/admin/useAdminResourceMetadata.ts`

已增强：

- `frontend/src/views/system/config/index.vue`
- `frontend/src/views/system/dict/index.vue`
- `frontend/src/views/system/dept/index.vue`

能力变化：

- 新增 `useAdminResourceMetadata`
- 支持单资源加载，例如 `SystemConfigEntry`、`SystemDepartment`
- 支持多资源加载，例如 `SystemDictType` + `SystemDictData`
- 统一维护资源注册表加载错误与兼容模式提示
- 三个系统页移除重复的 `useAdminResourceRegistry` 调用与 try/catch 模板代码

### 19.3 设计取舍

本轮没有直接抽象完整页面组件，而是优先抽出低风险共性：

- 不改变 `system/config` 的配置工作台
- 不改变 `system/dict` 的主从弹窗
- 不改变 `system/dept` 的树表展开 / 折叠
- 不改变任何业务写 API

这样可以降低后续抽象复杂资源页时的变量数量。

### 19.4 验证

已通过：

- `frontend npm run build`

### 19.5 下一步

1. 抽象 `TreeResourcePage`，优先从 `system/dept` 沉淀树构建、展开状态、资源筛选和摘要契约
2. 抽象 `MasterDetailResourcePage`，优先从 `system/dict` 沉淀主资源选择、从资源弹窗、上下文筛选和双资源元数据契约
3. 评估 `system/user`、`system/role` 等更复杂系统页的资源化边界

## 20. P1 树资源适配器沉淀记录

### 20.1 本轮目标

本轮目标是在完整抽象 `TreeResourcePage` 之前，先把 `system/dept` 中已经稳定的树表结构逻辑抽成可复用工具：

- 树形行构建
- 按展开状态扁平化可见行
- 自动收集可展开节点
- 数据刷新后同步展开状态
- 展开 / 折叠状态判断与切换

### 20.2 已完成

已新增：

- `frontend/src/features/admin/treeResourceAdapters.ts`

已增强：

- `frontend/src/views/system/dept/index.vue`

能力变化：

- 新增 `TreeResourceItem` 与 `TreeResourceRow`
- 新增 `buildTreeResourceRows`
- 新增 `flattenTreeResourceRows`
- 新增 `collectExpandableTreeResourceIds`
- 新增 `syncExpandedTreeResourceIds`
- 新增 `hasExpandedTreeResourceId`
- 新增 `toggleExpandedTreeResourceId`
- `system/dept` 删除本地重复树构建与展开状态工具，改为复用通用适配器

### 20.3 设计取舍

本轮仍没有直接抽象完整 `TreeResourcePage` 组件，而是先抽出更稳定、低耦合的纯工具层：

- 不改变部门页 UI 结构
- 不改变部门筛选、表单、权限和业务 API
- 不改变部门树默认展开行为
- 不把部门专属字段固化进通用适配器

这样可以让后续树表页面抽象更稳，不会一开始就被 UI、业务接口和资源元数据三类变量缠在一起。

### 20.4 验证

已通过：

- `frontend npm run build`

说明：

- 本次构建使用 240 秒超时
- 实际构建通过，用时约 1 分 53 秒

### 20.5 下一步

1. 基于 `treeResourceAdapters` 继续抽象 `TreeResourcePage` 的页面级契约
2. 评估 `system/dept` 是否适合先接入半通用 `TreeResourcePage`，保留业务表单与写 API
3. 并行设计 `MasterDetailResourcePage`，为 `system/dict` 的主从结构沉淀通用能力

## 21. P1 树资源列表组件沉淀记录

### 21.1 本轮目标

本轮在纯工具层之上继续推进一层页面组件抽象：

- 抽出树表列表外壳
- 保留树节点缩进、展开 / 折叠按钮与现有样式
- 让树表列定义使用 `SchemaTableColumn`
- 不接管部门新增、编辑、删除、校验和业务 API

### 21.2 已完成

已新增：

- `frontend/src/features/admin/TreeResourceListSection.vue`

已增强：

- `frontend/src/components/common/SchemaDataTable.vue`
- `frontend/src/components/common/SchemaListSection.vue`
- `frontend/src/views/system/dept/index.vue`

能力变化：

- `SchemaDataTable` 支持 `tableClass`，用于复用现有树表样式
- `SchemaListSection` 透传 `tableClass`
- `TreeResourceListSection` 基于 `SchemaListSection` 渲染树表
- `TreeResourceListSection` 支持树列 slot 覆盖
- `TreeResourceListSection` 支持普通单元格 slot 继续向下转发
- `TreeResourceListSection` 支持展开 / 折叠事件上抛
- `system/dept` 的树表展示层改为复用 `TreeResourceListSection`
- `system/dept` 的列定义改为 `SchemaTableColumn`

### 21.3 设计取舍

本轮仍保持“半通用树资源页”路线，而不是一次性抽象完整 `TreeResourcePage`：

- 数据加载仍由部门页负责
- 筛选、摘要、表单仍由部门页负责
- 新增、编辑、删除仍走现有部门业务 API
- 通用组件只负责树表展示、列渲染和展开交互

这个切分能避免通用组件过早侵入业务规则，也让后续菜单管理、组织架构等树资源页面有可复用入口。

### 21.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮组件抽象后执行了两次前端生产构建
- 最终构建通过，用时约 1 分 25 秒

### 21.5 下一步

1. 评估 `system/menu` 是否接入 `treeResourceAdapters` 与 `TreeResourceListSection`
2. 在两个树表页面都稳定后，再抽象更高阶的 `TreeResourcePage`
3. 继续推进 `MasterDetailResourcePage`，避免主从页和树表页抽象互相污染

## 22. P1 菜单树表复用接入记录

### 22.1 本轮目标

本轮目标是用第二个真实树表页面验证前面沉淀的树资源能力：

- `system/menu` 接入 `treeResourceAdapters`
- `system/menu` 接入 `TreeResourceListSection`
- 保留菜单页原有默认展开目录节点的行为
- 保留菜单新增、编辑、删除后的权限上下文刷新逻辑

### 22.2 已完成

已增强：

- `frontend/src/features/admin/treeResourceAdapters.ts`
- `frontend/src/views/system/menu/index.vue`

能力变化：

- `syncExpandedTreeResourceIds` 支持可选默认展开节点集合
- `system/menu` 删除本地树构建函数
- `system/menu` 删除本地扁平化函数
- `system/menu` 删除本地展开状态同步函数
- `system/menu` 的树表展示层改为复用 `TreeResourceListSection`
- `system/menu` 的列定义改为 `SchemaTableColumn`
- 菜单权限编码列继续通过 slot 渲染 `<code>` 样式

### 22.3 设计取舍

菜单页与部门页的树表骨架一致，但默认展开策略不同：

- 部门页默认展开所有有子节点的节点
- 菜单页默认展开 `directory` 类型节点

因此本轮没有硬编码默认展开规则，而是在 `syncExpandedTreeResourceIds` 增加可选默认展开集合，让不同树资源页面可以保留自身产品语义。

同时，本轮仍不把菜单页改造成纯自动 CRUD：

- 菜单写操作继续走现有业务 API
- 菜单新增 / 修改后继续刷新权限上下文
- 菜单表单中的类型联动清理逻辑继续保留在页面内

### 22.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮构建使用 240 秒超时
- 实际构建通过，用时约 1 分 43 秒

### 22.5 下一步

1. 基于 `system/dept` 与 `system/menu` 两个树表页面总结 `TreeResourcePage` 的最小页面级契约
2. 在抽象 `TreeResourcePage` 前，评估是否需要将树表摘要和筛选元数据也纳入统一配置
3. 开始设计 `MasterDetailResourcePage`，承接 `system/dict` 的主从资源页

## 23. P1 树资源状态 Composable 沉淀记录

### 23.1 本轮目标

本轮目标是在 `treeResourceAdapters` 和 `TreeResourceListSection` 之间补齐状态组合层：

- 页面不再重复维护 `expandedIds`
- 页面不再重复声明 `tree`
- 页面不再重复声明 `treeRows`
- 页面不再重复编写展开同步和展开切换函数
- 保留不同树资源的默认展开策略

### 23.2 已完成

已新增：

- `frontend/src/features/admin/useTreeResourceState.ts`

已增强：

- `frontend/src/views/system/dept/index.vue`
- `frontend/src/views/system/menu/index.vue`

能力变化：

- 新增 `useTreeResourceState`
- 统一返回 `expandedIds`
- 统一返回 `tree`
- 统一返回 `treeRows`
- 统一提供 `syncExpanded`
- 统一提供 `toggleExpanded`
- `system/dept` 改为通过 composable 管理树状态
- `system/menu` 改为通过 composable 管理树状态，并保留默认展开 `directory` 节点策略

### 23.3 设计取舍

本轮仍没有直接抽象完整 `TreeResourcePage`，原因是：

- `system/dept` 已经接入资源元数据筛选和摘要
- `system/menu` 暂未接入资源元数据
- 两个页面写操作和表单联动差异较大

因此当前最稳的共性层是“树状态 + 树表展示”，而不是“一站式树资源页面”。这能让后续 `TreeResourcePage` 以更清晰的契约组合现有能力，而不是吞掉所有业务细节。

### 23.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮构建使用 240 秒超时
- 实际构建通过，用时约 1 分 57 秒

### 23.5 下一步

1. 开始整理 `TreeResourcePage` 最小契约，明确哪些能力由页面组件接管，哪些继续留给业务页
2. 评估 `system/menu` 是否需要像 `system/dept` 一样进入资源注册表混合模式
3. 启动 `MasterDetailResourcePage` 的状态层抽象，优先沉淀 `system/dict` 的主从选择和上下文筛选

## 24. P1 主从资源状态 Composable 沉淀记录

### 24.1 本轮目标

本轮目标是开始沉淀 `system/dict` 这类主从资源页的共性状态层：

- 主资源选中 ID
- 当前主资源对象
- 从资源详情区打开 / 关闭状态
- 主资源刷新后的选中兜底
- 打开从资源详情时自动选中主资源

### 24.2 已完成

已新增：

- `frontend/src/features/admin/useMasterDetailResourceState.ts`

已增强：

- `frontend/src/views/system/dict/index.vue`

能力变化：

- 新增 `useMasterDetailResourceState`
- `system/dict` 改为通过 composable 管理当前字典类型
- `system/dict` 改为通过 composable 管理字典数据详情弹窗打开状态
- 字典类型列表刷新后，通过 `ensureSelectedMaster` 保持当前选择或自动兜底到第一项
- 打开字典数据详情时，通过 `openDetail` 统一完成选择和打开动作

### 24.3 设计取舍

本轮只抽取主从页面的状态骨架，不抽取字典业务行为：

- 不接管字典类型加载 API
- 不接管字典数据加载 API
- 不接管字典新增 / 编辑 / 删除
- 不接管字典表单上下文字段
- 不改变系统字典保护、默认项归一化、审计等服务端业务规则

这样可以让 `MasterDetailResourcePage` 的后续抽象建立在稳定状态契约之上，而不是直接吞掉业务页的全部复杂度。

### 24.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮构建使用 240 秒超时
- 实际构建通过，用时约 1 分 50 秒

### 24.5 下一步

1. 抽象主从页面的列表展示层，例如 `MasterDetailResourceLayout` 或 `MasterDetailResourceSection`
2. 评估 `system/dict` 的主资源列表和从资源弹窗是否能进一步复用统一 section 组件
3. 与树资源路线保持并行，避免过早把树表和主从页合并成一个过大的抽象

## 25. P1 主从资源展示 Section 沉淀记录

### 25.1 本轮目标

本轮在 `useMasterDetailResourceState` 之上继续沉淀主从资源页展示层：

- 主资源列表卡片外壳
- 主资源列表表格渲染
- 从资源详情弹窗外壳
- 从资源详情内容插槽
- 主资源分页事件透传

### 25.2 已完成

已新增：

- `frontend/src/features/admin/MasterDetailResourceSection.vue`

已增强：

- `frontend/src/views/system/dict/index.vue`

能力变化：

- 新增 `MasterDetailResourceSection`
- 组件内部复用 `MonitorSectionHeader`
- 组件内部复用 `SchemaDataTable`
- 组件内部复用 `BaseModalShell`
- 支持主资源列表分页参数和事件透传
- 支持主资源行点击回调
- 支持主资源行 class 回调
- 支持从资源详情内容通过 `detail` slot 注入
- `system/dict` 的字典类型列表和字典数据详情弹窗外壳改为复用该组件

### 25.3 设计取舍

本轮只抽取展示外壳，不抽取业务行为：

- 字典类型加载仍在页面内
- 字典数据加载仍在页面内
- 字典类型和字典数据表单仍在页面内
- 字典写操作仍走现有业务 API
- 字典数据详情里的筛选栏、工具栏和从表仍作为 slot 内容传入

这样可以先稳定主从页的 UI 结构契约，再考虑是否继续抽象更高阶的 `MasterDetailResourcePage`。

### 25.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮构建使用 240 秒超时
- 实际构建通过，用时约 2 分 17 秒

### 25.5 下一步

1. 评估 `MasterDetailResourceSection` 是否需要支持默认的从资源表格渲染，减少 `system/dict` 的 slot 代码
2. 汇总 `TreeResourcePage` 与 `MasterDetailResourcePage` 的最小契约，避免两条抽象线重复定义相同能力
3. 继续推进资源元数据与复杂页面展示层的组合边界

## 26. P1 主从资源从表默认渲染增强记录

### 26.1 本轮目标

本轮目标是继续收敛 `MasterDetailResourceSection` 的通用展示能力：

- 支持从资源表格默认渲染
- 支持从资源表格分页参数
- 支持从资源表格分页事件
- 支持从资源单元格 slot 覆盖
- 减少 `system/dict` 详情 slot 中的重复表格结构

### 26.2 已完成

已增强：

- `frontend/src/features/admin/MasterDetailResourceSection.vue`
- `frontend/src/views/system/dict/index.vue`

能力变化：

- `MasterDetailResourceSection` 新增 detail table props
- 支持 `detailRows`
- 支持 `detailColumns`
- 支持 `detailRowKey`
- 支持 `detailLoading` / `detailErrorMessage` / `detailEmptyText`
- 支持 `detailPaginated`
- 支持 `detailPage` / `detailPageSize` / `detailPageSizeOptions`
- 支持 `update:detailPage` / `update:detailPageSize`
- 支持 `detail-cell-*` slot 转发到从资源表格
- 支持 `detailFooter` slot
- `system/dict` 的字典数据表格改为由 `MasterDetailResourceSection` 默认渲染
- `system/dict` 保留颜色列的 `detail-cell-color` 自定义渲染

### 26.3 设计取舍

本轮仍然不让 `MasterDetailResourceSection` 接管业务逻辑：

- 从资源筛选栏仍由业务页提供
- 从资源工具栏仍由业务页提供
- 从资源新增 / 编辑 / 删除仍由业务页控制
- 从资源数据加载仍由业务页控制

组件只负责可复用的展示结构和表格事件转发，避免把主从资源页面抽象得过早、过满。

### 26.4 验证

已通过：

- `frontend npm run build`

说明：

- 本轮构建使用 240 秒超时
- 实际构建通过，用时约 1 分 27 秒

### 26.5 下一步

1. 汇总当前树资源与主从资源的共同契约，准备设计 `ComplexResourcePage` 边界
2. 评估 `system/dict` 是否还能进一步将从资源筛选栏交给主从 section，但暂不接管写操作
3. 继续补齐复杂资源页与 registry 元数据的映射策略

## 27. P1 菜单树资源元数据混合接入记录

### 27.1 本轮目标

本轮目标是补齐 `system/menu` 在树表展示复用之后缺失的资源元数据接入：

- `SystemMenu` 进入后端资源注册表
- 菜单页启动时加载 `SystemMenu` 资源元数据
- 菜单页摘要区复用通用资源摘要生成器
- 保留菜单业务 API、类型联动表单和权限上下文刷新

### 27.2 已完成

已增强：

- `backend/app/plugins/system/__init__.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`
- `frontend/src/views/system/menu/index.vue`

能力变化：

- `SystemMenu` 注册为只读自动资源
- 使用 `system:menu:view` 作为查看权限
- 新增 / 更新 / 删除权限码写入资源元数据，但自动 CRUD 不挂载对应变更端点
- 菜单页通过 `useAdminResourceMetadata` 加载 `SystemMenu`
- 菜单页资源注册表不可用时展示兼容模式提示
- 菜单页摘要改为复用 `buildResourceSummaryItems`

### 27.3 设计取舍

本轮仍不把菜单页改造成纯自动 CRUD：

- 菜单新增 / 编辑 / 删除继续走 `/api/v1/system/menus`
- 菜单保存后继续刷新访问上下文
- 菜单类型切换时的路由、组件、权限编码清理逻辑继续保留在页面内
- 菜单接口当前不支持筛选参数，因此本轮不强行接入资源筛选栏

### 27.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

## 28. P1 角色复杂资源元数据混合接入记录

### 28.1 本轮目标

本轮目标是让 `system/role` 进入资源元数据体系，同时避免破坏授权矩阵：

- `SystemRole` 进入后端资源注册表
- 角色页启动时加载 `SystemRole` 资源元数据
- 角色页筛选栏优先基于资源元数据生成
- 角色页摘要区复用通用资源摘要生成器
- 保留角色菜单授权矩阵与业务写 API

### 28.2 已完成

已增强：

- `backend/app/plugins/system/__init__.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`
- `frontend/src/views/system/role/index.vue`

能力变化：

- `SystemRole` 注册为只读自动资源
- 使用 `system:role:view` 作为查看权限
- 新增 / 更新 / 删除权限码写入资源元数据，但自动 CRUD 不挂载对应变更端点
- 角色页通过 `useAdminResourceMetadata` 加载 `SystemRole`
- 角色页筛选栏优先复用 `buildResourceFilterFields`
- 通用 `q` 字段映射到页面本地使用的 `keyword`
- 角色页摘要改为复用 `buildResourceSummaryItems`
- 资源注册表不可用时保留旧筛选字段并展示兼容模式提示

### 28.3 设计取舍

`menu_ids` 是角色业务 schema 的聚合字段，不是 `SystemRole` 表字段，因此没有放进 `SystemRole` 的自动资源元数据。

角色写操作继续走 `/api/v1/system/roles`，因为现有服务层包含：

- 角色编码唯一性校验
- 菜单 ID 解析与存在性校验
- 系统角色删除保护
- 角色菜单关系替换
- 审计日志记录
- 保存后访问上下文刷新

### 28.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

## 29. P1 用户复杂资源元数据混合接入记录

### 29.1 本轮目标

本轮目标是让 `system/user` 进入资源元数据体系，同时控制敏感字段边界：

- `SystemUser` 进入后端资源注册表
- `password_hash` 不进入列表、详情和表单元数据
- 用户页启动时加载 `SystemUser` 资源元数据
- 用户页筛选栏优先基于资源元数据生成
- 用户页摘要区复用通用资源摘要生成器
- 保留密码设置、角色分配和壳层上下文刷新逻辑

### 29.2 已完成

已增强：

- `backend/app/plugins/system/__init__.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`
- `frontend/src/views/system/user/index.vue`

能力变化：

- `SystemUser` 注册为只读自动资源
- 使用 `system:user:view` 作为查看权限
- 新增 / 更新 / 删除权限码写入资源元数据，但自动 CRUD 不挂载对应变更端点
- 用户资源元数据只暴露用户名、显示名称、邮箱、启停、超级管理员标识、最近登录时间等安全字段
- 主链路测试增加 `password_hash` 不出现在 `list_fields/detail_fields/form_fields` 的断言
- 用户页通过 `useAdminResourceMetadata` 加载 `SystemUser`
- 用户页筛选栏优先复用 `buildResourceFilterFields`
- 通用 `q` 字段映射到页面本地使用的 `keyword`
- 用户页摘要改为复用 `buildResourceSummaryItems`
- 资源注册表不可用时保留旧筛选字段并展示兼容模式提示

### 29.3 设计取舍

本轮不把用户页改造成纯自动 CRUD，原因是：

- `password` 是前端业务表单字段，不是模型字段
- `password_hash` 是敏感存储字段，不能暴露给资源渲染层
- `role_ids` / `roles` 是用户角色关系聚合，不属于 `SystemUser` 本体表字段
- 用户创建 / 更新需要密码哈希、邮箱唯一性校验、角色解析、审计日志和壳层上下文刷新

因此用户写操作继续走 `/api/v1/system/users`，资源元数据只承担安全展示、筛选和后续复杂资源抽象的契约基础。

### 29.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

### 29.5 下一步

1. 汇总 `system/menu`、`system/role`、`system/user` 的复杂资源混合模式，抽象复杂资源页的安全边界
2. 继续评估 `system/permission` 是否应只接入资源元数据，还是保持纯业务矩阵页面
3. 开始为资源层导入导出、审计联动和批量动作设计 P2 入口

## 30. P1 权限矩阵资源依赖元数据接入记录

### 30.1 本轮目标

本轮目标是让 `system/permission` 与资源注册表建立连接，但不改变权限矩阵的分析型页面定位：

- 权限矩阵页加载 `SystemMenu` 资源元数据
- 权限矩阵页加载 `SystemRole` 资源元数据
- 元数据不可用时展示兼容模式提示
- 保留现有菜单 / 角色业务 API、权限覆盖率计算、角色查询视图和详情弹窗

### 30.2 已完成

已增强：

- `frontend/src/views/system/permission/index.vue`

能力变化：

- 页面启动时通过 `useAdminResourceMetadata` 加载 `SystemMenu` 与 `SystemRole`
- 资源注册表不可用时展示兼容模式提示
- 权限矩阵仍以菜单权限编码和角色授权关系为数据源
- 页面筛选、分组、缺失动作计算和详情弹窗保持原有业务逻辑

### 30.3 设计取舍

`system/permission` 不是单一模型的 CRUD 页面，而是由菜单、角色、当前用户权限共同组成的权限矩阵视图。因此本轮不新增独立的后端 `SystemPermission` 资源，也不把矩阵页强行改造成通用 `ResourcePage`。

更稳妥的边界是：

- `SystemMenu` 提供权限来源资源契约
- `SystemRole` 提供授权主体资源契约
- `system/permission` 作为复杂分析页消费这些资源契约
- 后续如需抽象，应进入 `ComplexResourcePage` / `MatrixResourcePage` 范畴，而不是普通 CRUD 资源页

### 30.4 验证

已通过：

- `frontend npm run build`

### 30.5 下一步

1. 以 `system/permission` 为样本，整理矩阵型资源页面的抽象边界
2. 进入 P2 前，补一轮资源动作与审计/导出/批量任务的技术设计
3. 将当前复杂页面混合模式收敛为可复用规范，避免后续页面各自发明接入方式

## 31. P2 平台增强联动完成记录

### 31.1 本轮目标

本轮目标是完成 P2 阶段的资源层平台增强闭环：

- 导入导出能力接入自动资源层
- 自动资源动作写入系统审计日志
- 批量动作与后台任务视图建立连接
- 字段元数据补齐关联字段信息，为远程选择器打基础

### 31.2 已完成

已增强：

- `backend/app/platform/admin/registry.py`
- `backend/app/platform/admin/auto_crud.py`
- `backend/app/plugins/monitor/__init__.py`
- `backend/tests/unit/test_auto_crud.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`
- `frontend/src/api/admin/resources.ts`
- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- `AdminFieldConfig` 支持 `relation_resource`、`relation_label_field`、`relation_value_field`、`remote_options_path`
- registry 字段元数据新增 `relation`，并可根据 SQLAlchemy FK 自动推导 `kind=fk`
- `GET /api/v1/auto/{resource}/export?format=json|csv` 支持按当前查询条件导出
- `POST /api/v1/auto/{resource}/import` 支持 JSON 数组或 `{ items: [] }` 导入
- `POST /api/v1/auto/{resource}/bulk-delete` 支持通用批量删除
- 自动资源 create / update / delete / export / import / bulk-delete 统一记录审计日志
- 批量删除结果通过 `task_queue` 写入后台任务视图，返回 `task_id`
- `monitor/device-type` 与 `monitor/datasource` 首批开启 `importable` / `exportable`
- 前端通用 `ResourcePage` 增加导出、JSON 导入、批量选择和批量删除入口

### 31.3 设计取舍

本轮没有把所有资源都默认开启导入、导出或批量删除，而是采用能力显式开启策略：

- 导入导出只在 `AdminConfig.importable/exportable=True` 时挂载入口
- 批量删除只在资源具备 delete 权限时可见并可调用
- `DeviceType` / `Datasource` 暂不新增 delete 权限，因此前端不会对这两个试点暴露破坏性批量删除
- 批量动作先使用现有内存任务队列记录结果，不引入额外持久化任务系统
- 关联字段本轮先完成后端元数据和前端类型契约，远程选项加载与表单选择器 UI 留给后续增强

### 31.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

验证结果：

- 后端相关测试 `24 passed`
- 前端 `tsc --noEmit && vite build` 通过

### 31.5 P2 阶段结论

P2 阶段已完成资源层导入导出、审计、批量动作和关联字段元数据的可实施闭环。

后续建议进入 P3 前先补两类增强：

1. 为导入流程增加预检 / dry-run 和字段级错误定位，提升批量导入的可运营性
2. 基于 `relation.remote_options_path` 在 `SchemaForm` 中实现远程选择器，让 FK 字段从元数据真正渲染为选择控件

## 32. P3 导入预检与关联选择器增强记录

### 32.1 本轮目标

本轮目标是在 P2 平台能力之上继续提升可运营性：

- 导入流程支持 dry-run 预检，避免文件错误时直接写库
- 前端通用资源表单消费 `relation.remote_options_path`
- FK / relation 字段自动渲染为远程选项选择框

### 32.2 已完成

已增强：

- `backend/app/platform/admin/auto_crud.py`
- `backend/tests/unit/test_auto_crud.py`
- `frontend/src/api/admin/resources.ts`
- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/resourceAdapters.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- `POST /api/v1/auto/{resource}/import?dry_run=true` 仅校验，不提交最终数据
- 导入响应新增 `dry_run` 与 `valid`，用于区分预检通过数和真实创建数
- dry-run 与真实导入均使用逐行 savepoint，支持部分失败统计
- 前端导入 JSON 文件时先执行 dry-run，预检失败则阻止真实导入并展示首条错误
- `resourceAdapters` 将 `fk` / `relation` 字段映射为 `select`
- `ResourcePage` 根据 `relation.remote_options_path` 拉取远程选项，并合并到表单 sections

### 32.3 设计取舍

本轮保持小步增强，不引入新的导入任务表或异步导入队列：

- dry-run 复用现有 import endpoint 的查询参数，保持旧调用兼容
- 远程选择器先在通用 `ResourcePage` 层补齐 options，不改动底层 `SchemaForm` 的基础契约
- relation 选项默认拉取前 200 条，后续如资源量变大，再扩展为搜索型远程选择器

### 32.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

验证结果：

- 后端相关测试 `25 passed`
- 前端 `tsc --noEmit && vite build` 通过

### 32.5 下一步

1. 将 relation 远程选择器升级为可搜索 / 分页加载，避免选项过多时一次性加载
2. 为导入预检增加字段级错误结构，减少前端只显示错误字符串的问题
3. 评估批量导入是否需要接入后台任务队列，用于处理大文件导入

## 33. P1-6 收口确认记录

### 33.1 本轮目标

本轮目标是确认并收口任务台账中唯一剩余的 `P1-6`：

- 确认 `system/config` 是否已经进入资源元数据混合模式
- 若代码已完成，则同步任务台账状态
- 保持 `system/config` 的平台工作台特化区不被通用资源页替换

### 33.2 复核结果

经复核，`frontend/src/views/system/config/index.vue` 已具备混合资源模式：

- 页面保留平台配置工作台、预设卡片和结构化 JSON 编辑区
- 页面通过 `useAdminResourceMetadata` 加载 `SystemConfigEntry`
- 筛选栏优先通过 `buildResourceFilterFields` 从资源元数据生成
- 摘要卡片通过 `buildResourceSummaryItems` 复用通用资源摘要能力
- 表单的 `value_type` 选项优先读取资源字段元数据中的 `choices`
- 元数据不可用时会回退到兼容模式筛选字段

因此本轮将 `P1-6` 从 `pending` 更新为 `done`，不再额外改动页面逻辑。

### 33.3 验证

已通过：

- `frontend npm run build`

## 34. P3 资源注册表运行时一致性修复记录

### 34.1 本轮目标

本轮目标是处理页面仍提示“资源元数据未注册，页面已切换为兼容模式”的运行时问题：

- 确认后端 `/api/v1/auto/registry` 是否真实返回 system 资源
- 修复运行时进程与当前代码不一致导致的注册表缺失
- 为前端 registry 缓存增加自愈，避免旧缓存持续触发兼容模式误报

### 34.2 根因定位

运行时 8000 端口曾由本机系统 Python 启动的旧 uvicorn 进程占用，接口只返回 `DeviceType` / `Datasource` 两个 monitor 资源，未返回 `SystemConfigEntry`、`SystemDictType`、`SystemDictData`、`SystemDepartment`、`SystemMenu`、`SystemRole`、`SystemUser`。

代码层实际已经注册 system 插件资源，因此问题不是页面接入缺失，而是运行中的后端进程没有加载当前项目代码。

### 34.3 已完成

已处理：

- 停止旧 uvicorn 进程
- 使用 `backend/.venv/Scripts/python.exe` 在 `backend` 工作目录重新启动 `app.main:app`
- 验证 `/api/v1/auto/registry` 已返回 monitor 与 system 共 9 个资源
- 增强 `frontend/src/features/admin/useAdminResourceMetadata.ts`
- 新增 `frontend/src/features/admin/__tests__/useAdminResourceMetadata.spec.ts`

能力变化：

- 页面首次从 registry 缓存中找不到目标模型时，会自动强制刷新一次 registry
- 刷新后仍找不到资源时，才展示兼容模式提示
- 可覆盖后端刚重启、插件刚恢复、SPA 缓存仍停留在旧注册表的误报场景

### 34.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/useAdminResourceMetadata.spec.ts`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

运行时接口验证：

- `/api/v1/auto/registry` 已返回 `DeviceType`、`Datasource`、`SystemConfigEntry`、`SystemDictType`、`SystemDictData`、`SystemDepartment`、`SystemMenu`、`SystemRole`、`SystemUser`

验证结果：

- 前端新增缓存自愈单测 `1 passed`
- 后端 admin 主链路测试 `25 passed`
- 前端 `tsc --noEmit && vite build` 通过

### 34.5 下一步

1. 完整执行后端 admin 主链路测试
2. 完整执行前端生产构建
3. 若后续仍出现兼容模式提示，优先检查对应模型是否确实未进入 registry，而不是直接判断页面改造未完成

## 35. P3 API 文档 OpenAPI 生成稳定性修复记录

### 35.1 本轮目标

本轮目标是修复 API 文档页中 Swagger UI 提示 `Failed to load API definition` 的问题：

- 定位 `/openapi.json` 500 的后端根因
- 修复 auto CRUD 动态路由对 OpenAPI schema 生成的影响
- 补充回归测试，防止 API 文档页再次被动态资源路由打挂

### 35.2 根因定位

`backend/app/platform/admin/auto_crud.py` 使用动态生成的 `CreateSchema` / `UpdateSchema` 作为请求体类型，同时文件启用了 `from __future__ import annotations`。

这会让嵌套 endpoint 函数中的 `payload: CreateSchema` 在 FastAPI 收集 OpenAPI schema 时变成局部前向引用字符串。普通接口调用可以工作，但 `/openapi.json` 生成阶段 Pydantic 无法解析 `ForwardRef('CreateSchema')`，最终返回 500。

### 35.3 已完成

已增强：

- `backend/app/platform/admin/auto_crud.py`
- `backend/tests/unit/test_auto_crud_main_chain.py`

能力变化：

- 移除 auto CRUD 模块的延迟注解，使动态 schema 在路由注册时保持为实际 Pydantic model 类
- 处理 SQLAlchemy callable default，避免 `default=dict` 这类函数对象进入 JSON Schema
- 新增 `/openapi.json` 回归测试，确认自动资源路由不会破坏 API 文档端点

### 35.4 验证

已通过：

- 本地 `app.openapi()` 生成 OpenAPI `3.1.0`，共 `102` 个 paths
- 运行时 `GET http://127.0.0.1:8000/openapi.json` 返回 `200`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`

验证结果：

- 后端 admin 主链路测试 `26 passed`
- 前端 `tsc --noEmit && vite build` 通过

## 36. P4 完善核查阶段启动记录

### 36.1 阶段目标

P4 不再继续扩大 fastapi-admin 借鉴改造范围，而是进入质量收口：

- 给运行时状态增加可观测护栏
- 固化资源覆盖边界，避免误判“兼容模式”或“未改造”
- 将 OpenAPI、registry、插件加载纳入长期回归检查
- 为后续导入、远程选择器、安全审计等增强建立清晰入口

### 36.2 P4-1 运行时诊断健康检查

已新增：

- `GET /api/v1/health/admin-resources`

返回内容：

- `plugins.count`
- `plugins.names`
- `admin_resources.count`
- `admin_resources.models`
- `admin_resources.missing_required_models`
- `openapi.ok`
- `openapi.path_count`
- `openapi.error`

该端点用于快速判断：

- 当前进程是否加载了 `system` / `monitor` 插件
- 当前进程是否注册了首批必需 admin resource
- 当前动态路由是否仍能生成 OpenAPI schema

### 36.3 P4-2 页面资源化覆盖矩阵

当前页面按资源化形态分为 4 类：

| 页面 | 类型 | 资源依赖 | 当前结论 |
| --- | --- | --- | --- |
| `monitor/device-type` | 纯资源页 | `DeviceType` | 已接入 `ResourcePage` |
| `monitor/datasource` | 纯资源页 | `Datasource` | 已接入 `ResourcePage` |
| `system/config` | 混合资源页 | `SystemConfigEntry` | 保留配置工作台，列表/筛选/摘要消费资源元数据 |
| `system/dept` | 树表混合页 | `SystemDepartment` | 复用树资源状态与展示组件，保留业务写 API |
| `system/menu` | 树表混合页 | `SystemMenu` | 复用树资源能力，保留菜单业务写 API 和上下文刷新 |
| `system/dict` | 主从混合页 | `SystemDictType` / `SystemDictData` | 复用主从资源状态与展示组件，保留字典业务写 API |
| `system/role` | 复杂混合页 | `SystemRole` | 消费资源元数据，保留授权矩阵与角色业务写 API |
| `system/user` | 复杂混合页 | `SystemUser` | 消费安全字段元数据，保留密码/角色分配业务 API |
| `system/permission` | 特殊分析页 | `SystemMenu` / `SystemRole` | 作为矩阵页消费依赖资源，不定义独立 CRUD 资源 |

暂不纳入普通资源页的页面：

- `system/session`：会话治理页，涉及撤销、批量撤销、审计联动，不是普通 CRUD
- `system/audit-log`：审计查询页，偏只读追踪与 diff 展示
- `system/api-key`：密钥生命周期页，包含敏感值一次性展示与权限边界
- `system/notification` / `system/notification-channel`：通知中心与渠道测试页，包含发送、测试和脱敏逻辑
- `system/scheduled-job`：任务调度页，包含调度器状态和执行控制
- `system/workflow`：工作流编排页，包含状态机定义、实例流转和校验
- `platform/plugin-management`：插件治理页，属于平台运行态控制面
- `platform/theme-settings`：主题配置页，属于体验配置工作台
- `dashboard/*`、`workbench/*`：看板和工作台 surface，不按 CRUD 资源页衡量

### 36.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_auto_crud_main_chain.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run test:unit -- src/features/admin/__tests__/useAdminResourceMetadata.spec.ts`
- `frontend npm run build`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

运行时接口验证：

- `/api/v1/health/admin-resources` 返回 `healthy`
- 插件为 `monitor, system`
- admin resource 数量为 `9`
- `missing_required_models` 为空
- `openapi.ok` 为 `true`

验证结果：

- P4-1 诊断端点测试通过
- auto CRUD 主链路与 OpenAPI 回归测试继续通过
- P4-3 E2E 冒烟测试 `2 passed`
- 后端 P4 相关完整批次 `31 passed`
- 前端 registry 缓存自愈单测 `1 passed`
- 前端生产构建通过

### 36.5 下一步

1. 将 P4-1 纳入完整后端主链路测试批次
2. 增加前端 API 文档页和资源页的 E2E 冒烟测试
3. 为导入 dry-run 增加字段级错误结构
4. 将 relation 远程选择器升级为搜索 / 分页加载
5. 对敏感资源做一轮字段暴露和权限边界复核

## 37. P4 导入预检字段级错误增强记录

### 37.1 本轮目标

本轮目标是让导入 dry-run 的错误反馈从“错误字符串”升级为可运营的字段级结构：

- 保留原有 `index` 和 `message`，保持前端旧逻辑兼容
- 新增 `errors[].fields`，描述具体字段、错误类型和错误消息
- 前端导入预检失败时优先展示“第几行、哪个字段、什么错误”

### 37.2 已完成

已增强：

- `backend/app/platform/admin/auto_crud.py`
- `backend/tests/unit/test_auto_crud.py`
- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- 新增 `AutoCrudImportFieldError`
- 新增 `AutoCrudImportError`
- Pydantic 校验错误会被转换为字段级错误结构
- 非校验型运行时错误仍保留为行级 `message`
- `ResourcePage` 导入预检失败时展示首条字段级错误摘要

### 37.3 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端 auto CRUD 相关测试 `14 passed`
- 后端 P4 相关完整批次 `32 passed`
- 前端 `tsc --noEmit && vite build` 通过
- P4 E2E 冒烟测试 `2 passed`

### 37.4 下一步

1. 将 relation 远程选择器升级为搜索 / 分页加载
2. 为 ResourcePage 增加导入结果详情面板，展示多条行级/字段级错误
3. 对敏感资源做字段暴露与权限边界复核

## 38. P4 relation 远程选择器搜索与分页增强记录

### 38.1 本轮目标

本轮目标是把 P3 中“relation 远程选择器默认拉取前 200 条”的临时方案收口为可持续能力：

- 避免大资源一次性加载过多关联选项
- 支持通过关键词搜索远程关联资源
- 在表单层沉淀通用远程 select 契约，而不是只写死在单个资源页
- 对普通静态 select 保持完全兼容

### 38.2 已完成

已增强：

- `frontend/src/components/common/formSchema.ts`
- `frontend/src/components/common/SchemaForm.vue`
- `frontend/src/styles/utilities.css`
- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/components/common/__tests__/SchemaForm.spec.ts`

能力变化：

- `SchemaFormField` 新增 `remoteOptions` 配置
- `SchemaForm` 对远程 select 渲染搜索输入框、加载/截断提示和原有 `BaseSelect`
- `ResourcePage` 对带 `relation.remote_options_path` 的字段注入远程搜索能力
- relation 选项默认改为首屏 `page_size=50`
- 搜索时通过 `q` 参数请求远程资源列表
- 搜索输入增加 250ms 防抖，避免每次按键都立即请求
- 远程请求增加请求序号保护，避免旧响应覆盖新搜索结果
- 编辑已有记录时，如果当前值不在本次搜索结果中，会保留“当前值”选项，避免表单展示空白
- 组件卸载时清理搜索防抖计时器

### 38.3 设计取舍

本轮没有替换底层 `BaseSelect` 为完整 combobox，原因是：

- 当前组件库的选择控件仍是原生 select，风险低、兼容面广
- 本阶段目标是质量收口，不适合引入大体量交互组件重构
- 搜索输入 + 原生 select 已可解决“选项过多一次性加载”的核心问题
- 后续如需要键盘导航、远程分页追加、虚拟滚动，可在同一个 `remoteOptions` 契约上继续演进

### 38.4 验证

已通过：

- `frontend npm run test:unit -- src/components/common/__tests__/SchemaForm.spec.ts`
- `frontend npm run build`

验证结果：

- 新增 SchemaForm 远程 select 单测 `1 passed`
- 前端 `tsc --noEmit && vite build` 通过

### 38.5 下一步

1. 为 ResourcePage 增加导入结果详情面板，展示多条行级/字段级错误
2. 对敏感资源做字段暴露与权限边界复核
3. 视实际数据量评估是否需要把远程 select 演进为 combobox / 虚拟滚动选择器

## 39. P4 导入结果详情面板增强记录

### 39.1 本轮目标

本轮目标是把导入错误反馈从“列表页首条摘要”升级为可复查的结果面板：

- dry-run 失败时自动展示所有行级错误
- 字段级错误以字段名、错误消息、错误类型展示
- 导入成功或部分成功后保留“导入结果”入口，便于运营复核最近一次结果
- 将导入结果摘要构造抽成可测试工具，避免 UI 与统计规则耦合过深

### 39.2 已完成

已增强：

- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/features/admin/importResult.ts`
- `frontend/src/features/admin/__tests__/importResult.spec.ts`
- `frontend/src/styles/utilities.css`

能力变化：

- `ResourcePage` 新增最近一次导入结果状态
- 页面工具栏在导入后显示“导入结果”按钮
- dry-run 或 commit 失败时自动打开导入结果面板
- 导入结果面板展示文件记录数、通过/新增数、失败数、执行模式
- 错误表格展示行号、错误摘要和字段级明细
- `buildImportResultView` 统一生成导入结果标题、提示、统计项和错误列表
- `formatImportErrorSummary` 从页面内联逻辑抽取为可复用工具

### 39.3 设计取舍

本轮没有把导入错误详情做成独立路由或持久化历史，原因是：

- 当前后端导入接口仍是同步响应，结果只代表最近一次操作
- P4 目标是质量收口，优先补齐可见性和可复查性
- 持久化导入批次、下载错误文件、异步导入队列更适合进入后续“批量导入运营化”专题

因此本轮采用轻量状态面板：

- 不改变现有导入 API
- 不改变 dry-run / commit 两段式流程
- 不增加新的后端表结构
- 为后续异步导入批次页预留清晰的前端展示模型

### 39.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts src/components/common/__tests__/SchemaForm.spec.ts`
- `frontend npm run build`

验证结果：

- 前端新增/相关单测 `3 passed`
- 前端 `tsc --noEmit && vite build` 通过

### 39.5 下一步

1. 对敏感资源做字段暴露与权限边界复核
2. 评估是否需要为导入结果增加“下载错误报告 JSON/CSV”
3. 视数据规模评估异步导入队列和导入批次历史

## 40. P4 敏感资源字段暴露与权限边界复核记录

### 40.1 本轮目标

本轮目标是对自动资源层做安全收口，避免后续新增资源时因为配置疏漏暴露敏感字段：

- 复核系统模型中可能存在的敏感字段
- 为 `AdminConfig` 增加默认敏感字段排除规则
- 确保 registry、schema、list/detail/export/import 不默认包含敏感字段
- 对 `SystemConfigEntry.is_secret=true` 的行级敏感配置值做脱敏
- 避免配置关键词搜索通过 `value` 字段探测敏感配置内容

### 40.2 已完成

已增强：

- `backend/app/platform/admin/registry.py`
- `backend/app/platform/admin/auto_crud.py`
- `backend/app/plugins/system/__init__.py`
- `backend/app/repositories/system/operations.py`
- `backend/tests/unit/test_admin_registry.py`
- `backend/tests/unit/test_auto_crud.py`

能力变化：

- `AdminConfig` 新增 `sensitive_fields`
- 平台默认识别并排除 `password_hash`、`key_hash`、`token_jti`、`session_key`、`secret`、`api_key`、`api_token`、`private_key` 等高风险字段
- 敏感字段会从 `list_fields`、`detail_fields`、`form_fields`、`filter_fields`、`search_fields`、`sort_fields` 和 registry 字段元数据中剔除
- `generate_schemas()` 通过 `get_all_field_names()` 生成 schema，因此 create/update/read/import/export 不再默认包含敏感字段
- auto CRUD 序列化对 `SystemConfigEntry.is_secret=true` 的 `value` 返回 `******`
- 系统配置资源的 `value` 字段补充说明：敏感配置在自动资源接口中仅返回脱敏值
- 手写系统配置查询不再对 `value` 执行关键词搜索，避免通过搜索探测敏感值
- 新增注册资源整体安全测试，确保运行时已注册资源不暴露敏感字段

### 40.3 设计取舍

本轮没有把 `SystemConfigEntry.value` 从资源契约中彻底移除，原因是：

- 非敏感配置仍需要在配置中心正常展示和维护
- `is_secret=true` 是行级语义，不能只靠字段名完成判断
- 彻底移除 `value` 会削弱普通配置资源页能力

因此当前策略是：

- 字段名级敏感项默认剔除
- 行级敏感配置值返回脱敏文本
- 业务 API 如需编辑敏感配置，仍应走专门的业务表单和权限校验
- 后续如做 secret 专用编辑体验，应避免把 `******` 当作真实值回写

### 40.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run build`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端敏感字段相关单测批次 `25 passed`
- 后端 P4/admin 完整批次 `35 passed`
- 前端 `tsc --noEmit && vite build` 通过
- P4 E2E 冒烟测试 `2 passed`

### 40.5 下一步

1. 评估是否需要为导入结果增加“下载错误报告 JSON/CSV”
2. 视数据规模评估异步导入队列和导入批次历史
3. 后续若开放 secret 编辑，需要增加“保留原值 / 替换新值”的专用交互，避免脱敏占位符被误写回数据库

## 41. P4 导入错误报告下载增强记录

### 41.1 本轮目标

本轮目标是在导入结果详情面板之上继续增强运营闭环：

- 支持把最近一次导入错误导出为 JSON
- 支持把最近一次导入错误导出为 CSV
- JSON 保留完整机器可读结构
- CSV 便于用 Excel 打开、分派修正和回填问题清单

### 41.2 已完成

已增强：

- `frontend/src/features/admin/importResult.ts`
- `frontend/src/features/admin/__tests__/importResult.spec.ts`
- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/e2e/admin-resource-quality.spec.ts`

能力变化：

- 新增 `buildImportErrorReportJson`
- 新增 `buildImportErrorReportCsv`
- CSV 报告包含 `row_number`、`message`、`field_errors`
- CSV 生成支持逗号、换行、引号转义
- 导入结果面板在存在错误时展示“下载 JSON 报告”和“下载 CSV 报告”
- 下载文件名包含资源路径和时间戳
- API 文档 E2E 冒烟改为 API 登录后注入 `monitor_access_token`，减少登录页 UI 跳转抖动对质量门的干扰

### 41.3 设计取舍

本轮没有新增后端下载接口，原因是：

- 当前导入结果已经完整返回到前端
- 错误报告只基于最近一次同步导入响应生成
- 前端 Blob 下载即可满足 P4 质量收口目标
- 后续如果进入异步导入批次历史，再考虑后端持久化报告与批次级下载

### 41.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts src/components/common/__tests__/SchemaForm.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 前端导入结果与远程选择器相关单测 `4 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin 完整批次 `35 passed`
- P4 E2E 冒烟测试 `2 passed`

### 41.5 下一步

1. 视数据规模评估异步导入队列和导入批次历史
2. 后续若开放 secret 编辑，需要增加“保留原值 / 替换新值”的专用交互
3. 若继续增强导入体验，可支持把错误报告中的行号映射回原始导入文件片段

## 42. P4 secret 配置脱敏占位符误写保护记录

### 42.1 本轮目标

本轮目标是承接 P4-7 的敏感配置脱敏能力，补齐保存链路保护：

- 避免用户或前端把 `******` / `********` 当作真实 secret 值提交
- 后端服务层必须兜底保留原值
- 前端系统配置页应尽量不提交脱敏占位符，减少误写和审计噪音

### 42.2 已完成

已增强：

- `backend/app/services/system/operations.py`
- `backend/tests/unit/test_system_operations.py`
- `frontend/src/views/system/config/index.vue`

能力变化：

- 后端新增 `MASKED_SECRET_VALUE = "******"`
- 更新 `SystemConfigEntry` 时，如果原配置是 `is_secret=true` 且提交值为 `******`，后端会移除 `value` 更新并保留数据库原值
- 若同时提交 `value_type` 变更，后端会用原值按新类型重新规范化，避免值类型不一致
- 系统配置页新增 update payload 构造逻辑
- 编辑敏感配置时，如果表单值仍是 `******` 或 `********`，前端不会提交 `value` 字段
- 新增 API 测试覆盖“提交脱敏占位符仍保留真实值”

### 42.3 设计取舍

当前手写系统配置 API 仍返回真实 `value`，自动资源接口会对 `is_secret=true` 的 `value` 脱敏。两条链路并存期间采用双层保护：

- 业务配置页：前端不主动提交占位符
- 后端服务层：即使提交占位符也保留原值

后续如果系统配置业务 API 也改为默认脱敏返回，需要进一步增加“替换 secret”专用交互，例如：

- 保留原值
- 输入新值
- 清空 secret

避免普通编辑表单承载 secret 生命周期管理。

### 42.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_system_operations.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端相关批次 `30 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `40 passed`
- P4 E2E 冒烟测试 `2 passed`

### 42.5 下一步

1. 视数据规模评估异步导入队列和导入批次历史
2. 若继续增强导入体验，可支持把错误报告中的行号映射回原始导入文件片段
3. 未来将 secret 配置编辑升级为专用交互，明确“保留 / 替换 / 清空”三种意图

## 43. P4 导入错误报告原始行映射增强记录

### 43.1 本轮目标

本轮目标是完成 P4 导入体验的最后一段运营可用性收口：

- 导入失败后不仅看到行号和字段错误，也能看到该行原始导入记录片段
- JSON 错误报告保留机器可读的 `source_item`
- CSV 错误报告新增 `source_item` 列，方便运营在表格中直接对照源文件
- 导入结果详情面板展示原始记录预览，减少反复切换源文件定位问题的成本

### 43.2 已完成

已增强：

- `frontend/src/features/admin/importResult.ts`
- `frontend/src/features/admin/__tests__/importResult.spec.ts`
- `frontend/src/features/admin/ResourcePage.vue`
- `frontend/src/styles/utilities.css`

能力变化：

- `buildImportResultView` 新增原始导入项入参，并建立 `index -> source_item` 映射
- `AdminImportResultView` 新增 `sourceItems`
- `AdminImportErrorReport.errors[]` 新增 `source_item`
- `buildImportErrorReportJson` 输出每条错误对应的原始记录片段
- `buildImportErrorReportCsv` 新增 `source_item` 列，并复用 CSV 转义逻辑
- 导入 dry-run 和 commit 两个阶段都会把本次导入的原始 `items` 传入结果视图
- 导入结果弹窗新增“原始记录”列，展示经过压缩的 JSON 片段

### 43.3 设计取舍

本轮选择在前端保存并映射最近一次导入的原始 `items`，没有改后端导入响应，原因是：

- 当前 JSON/CSV 导入文件已经在前端被解析为 `items`
- 后端错误响应返回的 `index` 足够稳定，可直接映射回原始数组
- 不增加后端响应体体积，避免把完整源数据在接口间重复回传
- 后续如果升级为异步导入批次，再由后端保存批次源文件摘要和错误报告快照

原始记录展示采用压缩 JSON 字符串，优先保证信息完整和可复制；样式上通过小号等宽块和横向换行控制，避免长字段撑破弹窗。

### 43.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts src/components/common/__tests__/SchemaForm.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 前端导入结果与表单相关单测 `4 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `40 passed`
- P4 E2E 冒烟测试 `2 passed`

### 43.5 下一步

1. P4 导入同步链路已具备字段错误、结果面板、报告下载和原始行映射，后续重点转向批次化能力
2. 视数据规模评估异步导入队列、导入批次历史和服务端报告持久化
3. 继续保留 API 文档页、OpenAPI、admin resource 诊断和关键导入工具函数作为质量门

## 44. P4 导入批次元数据基础契约增强记录

### 44.1 本轮目标

本轮目标是在不贸然切换异步导入执行模型的前提下，先补齐导入批次化能力的基础契约：

- 每次通用导入响应返回稳定的 `batch_id`
- 每次导入摘要进入现有任务队列视图，并返回 `task_id`
- 导入响应暴露 `status` 和 `total`
- 前端导入结果面板展示批次状态、批次号和任务号
- 为后续“导入批次历史 / 服务端报告持久化 / 异步导入队列”保留可演进接口

### 44.2 已完成

已增强：

- `backend/app/platform/admin/auto_crud.py`
- `backend/tests/unit/test_auto_crud.py`
- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/importResult.ts`
- `frontend/src/features/admin/__tests__/importResult.spec.ts`

能力变化：

- `AutoCrudImportResponse` 新增 `batch_id`
- `AutoCrudImportResponse` 新增 `task_id`
- `AutoCrudImportResponse` 新增 `status`
- `AutoCrudImportResponse` 新增 `total`
- 新增导入状态映射：`validated`、`failed`、`completed`、`completed_with_errors`
- 新增 `admin.resource.import.completed` 任务队列记录器，用于保存最近一次导入摘要
- 导入审计详情新增 `batch_id`、`task_id`、`status`、`total`
- 前端导入结果摘要区在新响应存在时展示批次状态、批次号、任务号
- 前端类型保持向后兼容，旧响应缺少新增字段时仍可正常渲染

### 44.3 设计取舍

本轮没有直接把导入执行切换为真正异步，原因是：

- 当前 P4 目标是质量收口和可演进基础，不是引入新运行时复杂度
- 同步导入已经具备 dry-run、字段级错误、结果面板、报告下载和原始行映射
- 贸然异步化会引入事务边界、进度查询、取消、重试和报告持久化等成组问题
- 先稳定响应契约和任务摘要记录，可以让后续批次历史页有明确数据形状

当前 `task_queue` 仍为进程内内存队列，仅适合作为轻量任务视图和演进占位；生产级异步导入仍需要数据库批次表或 Redis/Celery/arq 等后端持久化支撑。

### 44.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_auto_crud.py`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 前端导入结果单测 `3 passed`
- 后端 auto CRUD 单测 `11 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `41 passed`
- P4 E2E 冒烟测试 `2 passed`

### 44.5 下一步

1. 若继续批次化方向，优先设计 `AdminImportBatch` 持久化模型，记录资源、状态、总数、成功数、失败数、报告摘要和操作者
2. 在持久化模型落地后，再提供批次列表、批次详情、错误报告下载和任务状态查询 API
3. 真实异步导入应在批次模型稳定后推进，避免先引入队列执行再补状态持久化导致回滚困难

## 45. P4 导入批次持久化模型增强记录

### 45.1 本轮目标

本轮目标是承接 P4-11 的批次元数据契约，把导入批次从进程内任务视图推进到数据库持久化：

- 新增 `AdminImportBatch` 持久化模型
- 新增 Alembic 迁移创建 `admin_import_batches`
- 通用导入接口执行后写入批次摘要
- 批次记录包含资源、状态、总数、成功数、失败数、操作者、任务号和错误摘要
- 为后续批次列表、批次详情和服务端报告下载 API 提供稳定数据源

### 45.2 已完成

已增强：

- `backend/app/models/system/admin_import_batch.py`
- `backend/app/models/system/__init__.py`
- `backend/app/models/__init__.py`
- `backend/migrations/versions/20260505_000015_add_admin_import_batches.py`
- `backend/app/services/system/operations.py`
- `backend/app/platform/admin/auto_crud.py`
- `backend/tests/unit/test_system_operations.py`

能力变化：

- 新增 `AdminImportBatch` 模型
- 新增 `admin_import_batches` 表迁移
- 表字段覆盖 `batch_id`、`task_id`、`resource`、`path`、`status`、`dry_run`、`total`、`valid`、`created`、`failed`
- 表字段覆盖 `actor_user_id`、`actor_username`、`error_summary`、`report_snapshot`、`message`
- 为 `batch_id`、`task_id`、`resource`、`path`、`status`、`dry_run`、操作者和 `resource + created_at` 增加索引
- 新增 `record_admin_import_batch` 服务函数
- 通用导入接口在生成响应和任务号后写入批次记录
- 错误摘要最多保存前 50 条错误，每条错误最多保留前 5 个字段错误，避免批次表承载完整源文件

### 45.3 设计取舍

本轮只持久化“批次摘要”和“错误摘要”，没有保存完整原始导入文件，原因是：

- 完整源文件可能包含敏感字段或体积较大，不适合默认落入批次表
- 前端 P4-10 已能在最近一次导入面板和下载报告中映射原始记录
- 服务端批次表先承担审计、追踪、列表和问题定位职责
- 后续若确实需要服务端长期保存错误报告，应单独设计文件存储、脱敏和保留周期

当前批次表是同步导入后的持久化记录，不代表导入已真正异步执行。真实异步导入仍应在批次列表/详情 API 完成后再推进。

### 45.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_system_operations.py tests/unit/test_auto_crud.py`
- `backend .venv/Scripts/python.exe -m compileall app/platform/admin/auto_crud.py app/services/system/operations.py app/models/system/admin_import_batch.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run build`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端相关批次 `17 passed`
- 后端编译检查通过
- 后端 P4/admin/system 完整批次 `42 passed`
- 前端 `tsc --noEmit && vite build` 通过
- P4 E2E 冒烟测试 `2 passed`

### 45.5 下一步

1. 基于 `AdminImportBatch` 增加批次列表和详情 API
2. 将批次历史 API 接入前端通用资源页或独立导入历史面板
3. 在批次 API 稳定后，再评估异步导入执行、进度查询、取消和重试能力

## 46. P4 导入批次列表与详情 API 增强记录

### 46.1 本轮目标

本轮目标是在 `AdminImportBatch` 已持久化的基础上，补齐服务端查询能力：

- 提供导入批次列表 API
- 提供按 `batch_id` 查询批次详情 API
- 列表支持按资源、状态、dry-run、操作者和关键词过滤
- 沿用 system 审计日志的分页响应风格
- 让前端后续可以接入真实批次历史，而不是只依赖最近一次导入结果弹窗

### 46.2 已完成

已增强：

- `backend/app/schemas/system/operations.py`
- `backend/app/repositories/system/operations.py`
- `backend/app/services/system/operations.py`
- `backend/app/api/v1/system_import_batches.py`
- `backend/app/api/v1/router.py`
- `backend/tests/unit/test_system_operations.py`

能力变化：

- 新增 `AdminImportBatchRead`
- 新增 `AdminImportBatchListResponse`
- 新增 `list_admin_import_batches` repository 查询
- 新增 `get_admin_import_batch_by_batch_id` repository 查询
- 新增 `list_admin_import_batches` service 封装
- 新增 `get_admin_import_batch` service 封装
- 新增 `GET /api/v1/system/import-batches`
- 新增 `GET /api/v1/system/import-batches/{batch_id}`
- 路由复用 `system:audit-log:view` 权限，保持批次历史与审计查看的安全边界一致

### 46.3 设计取舍

本轮详情接口使用 `batch_id` 而不是数据库 UUID 作为路径参数，原因是：

- `batch_id` 已经作为导入响应的一部分返回给前端
- 用户排查和运营协作更容易围绕批次号沟通
- 前端导入结果面板可直接跳转到详情，无需先通过列表反查 UUID

权限暂时复用 `system:audit-log:view`，因为导入批次包含操作者、资源路径和错误摘要，敏感程度接近审计日志。后续如果需要更细粒度权限，可新增 `system:import-batch:view` 并在菜单/角色权限矩阵中注册。

### 46.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_system_operations.py`
- `backend .venv/Scripts/python.exe -m compileall app/api/v1/system_import_batches.py app/api/v1/router.py app/schemas/system/operations.py app/repositories/system/operations.py app/services/system/operations.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run build`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端 system operations 单测 `8 passed`
- 后端编译检查通过
- 后端 P4/admin/system 完整批次 `44 passed`
- 前端 `tsc --noEmit && vite build` 通过
- P4 E2E 冒烟测试 `2 passed`

### 46.5 下一步

1. 前端新增导入批次历史 API client 与类型定义
2. 在通用资源页导入结果入口旁增加“导入历史”入口，按当前资源过滤批次
3. 批次详情面板展示错误摘要、报告快照和任务号，为后续服务端报告下载做准备

## 47. P4 前端导入批次历史入口增强记录

### 47.1 本轮目标

本轮目标是把 P4-13 的导入批次 API 接入前端通用资源页：

- 新增导入批次历史 API client 与类型定义
- 在通用资源页提供“导入历史”入口
- 按当前资源路径过滤批次记录
- 展示批次状态、模式、统计、操作者、时间、任务号和首条错误摘要
- 为后续批次详情面板和服务端报告下载留出入口

### 47.2 已完成

已增强：

- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/api/admin/resources.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- 新增 `AdminImportBatch`
- 新增 `AdminImportBatchListResponse`
- 新增 `AdminImportBatchQuery`
- 新增 `fetchAdminImportBatches`
- 新增 `fetchAdminImportBatch`
- 通用资源页顶部操作区新增“导入历史”按钮
- 新增导入历史弹窗
- 弹窗默认按 `resource.path` 拉取最近 20 条批次
- 批次表展示 `batch_id`、`task_id`、状态、dry-run/commit、总数、通过数、新增数、失败数、操作者、创建时间和错误摘要

### 47.3 设计取舍

本轮先做轻量历史面板，没有引入完整分页器和详情抽屉，原因是：

- P4 仍处于质量收口阶段，目标是让导入历史能力从后端真正出现在运营入口
- 后端列表 API 已支持分页，前端后续可在同一面板上扩展分页控件
- 当前资源页只需展示最近 20 条即可覆盖常见排查场景
- 批次详情和服务端报告下载应在交互形态明确后单独推进，避免一次性堆叠过多 UI 状态

历史入口仅在资源支持导入且用户具备创建权限时展示，与导入 JSON 能力保持一致。

### 47.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 前端导入结果单测 `3 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `44 passed`
- P4 E2E 冒烟测试 `2 passed`

### 47.5 下一步

1. 为导入历史弹窗增加分页与状态筛选
2. 增加批次详情面板，展示完整错误摘要和 `report_snapshot`
3. 在批次详情稳定后，补服务端错误报告下载接口

## 48. P4 导入历史分页筛选与批次详情增强记录

### 48.1 本轮目标

本轮目标是在 P4-14 的轻量导入历史入口之上，补齐可运营排查所需的历史浏览和详情查看能力：

- 导入历史支持状态筛选
- 导入历史支持分页和页大小切换
- 支持点击批次查看详情
- 批次详情展示完整错误摘要
- 批次详情展示 `report_snapshot`

### 48.2 已完成

已增强：

- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- 导入历史弹窗新增状态筛选下拉
- 状态筛选支持全部、预检通过、预检失败、已完成、部分完成
- 导入历史弹窗接入 `BasePagination`
- 列表查询使用当前页、页大小和状态过滤参数
- 点击“查看详情”调用 `fetchAdminImportBatch`
- 批次详情展示状态、总数、通过数和失败数
- 批次详情展示错误摘要列表，包含行号、错误消息和字段错误
- 批次详情展示报告快照 JSON
- 切换状态或翻页时，如果当前选中批次不在当前页，会自动清空详情区

### 48.3 设计取舍

本轮将批次详情放在导入历史弹窗内，而不是新建独立页面，原因是：

- 导入批次历史目前是资源页的辅助运营能力，不需要打断当前资源管理上下文
- 批次详情信息量可控，适合在同一宽弹窗内完成 drill-down
- 后续如果增加服务端报告下载、批次重试、异步进度等重操作，再考虑独立页面或抽屉式详情

分页复用现有 `BasePagination`，状态筛选复用 `BaseSelect`，避免为 P4 收口新增重复基础组件。

### 48.4 验证

已通过：

- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 前端导入结果单测 `3 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `44 passed`
- P4 E2E 冒烟测试 `2 passed`

### 48.5 下一步

1. 增加服务端批次错误报告下载接口
2. 前端在批次详情中提供下载 JSON/CSV 报告入口
3. 批次报告下载稳定后，再评估异步导入执行、进度查询、取消和重试

## 49. P4 服务端导入批次报告下载增强记录

### 49.1 本轮目标

本轮目标是在导入批次详情稳定后，补齐服务端批次报告下载闭环：

- 后端支持按 `batch_id` 下载批次报告
- 报告支持 JSON 与 CSV 两种格式
- JSON 报告包含批次详情、错误摘要和报告快照
- CSV 报告便于运营用表格工具查看错误摘要
- 前端批次详情提供 JSON/CSV 下载入口

### 49.2 已完成

已增强：

- `backend/app/services/system/operations.py`
- `backend/app/api/v1/system_import_batches.py`
- `backend/tests/unit/test_system_operations.py`
- `frontend/src/api/admin/resources.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- 新增 `build_admin_import_batch_report`
- 新增 `GET /api/v1/system/import-batches/{batch_id}/report?format=json`
- 新增 `GET /api/v1/system/import-batches/{batch_id}/report?format=csv`
- JSON 报告输出 `batch`、`errors`、`report_snapshot`
- CSV 报告输出 `row_number`、`message`、`field_errors`、`batch_id`、`resource`、`status`
- 前端新增 `downloadAdminImportBatchReport`
- 批次详情新增“下载批次 JSON 报告”和“下载批次 CSV 报告”

### 49.3 设计取舍

服务端批次报告基于持久化的 `error_summary` 和 `report_snapshot` 生成，不包含完整原始导入行。原因是：

- P4-12 的批次表只持久化摘要，避免默认保存完整源文件造成敏感数据和容量风险
- P4-10 的前端最近一次导入报告仍负责“原始导入行映射”的即时下载场景
- 服务端批次报告负责长期追踪、审计和运营复盘
- 后续如果确需长期保存完整源文件或完整错误报告，应单独设计文件存储、脱敏策略和保留周期

### 49.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_system_operations.py`
- `backend .venv/Scripts/python.exe -m compileall app/api/v1/system_import_batches.py app/services/system/operations.py`
- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端 system operations 单测 `10 passed`
- 后端编译检查通过
- 前端导入结果单测 `3 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `46 passed`
- P4 E2E 冒烟测试 `2 passed`

### 49.5 下一步

1. 批次历史和报告下载闭环已具备，后续可进入异步导入执行设计
2. 异步导入前需先明确进度状态、取消、重试和失败补偿策略
3. 如需保存完整源文件，应优先补文件存储、脱敏、保留周期与权限策略

## 50. P4 导入批次异步进度契约增强记录

### 50.1 本轮目标

本轮目标是在不贸然切换真实异步执行模型的前提下，先把导入批次进度契约落到数据库、API 和前端：

- 批次表补齐已处理数和进度百分比
- 批次表补齐可取消、可重试能力位
- 通用导入响应同步返回进度与后续动作能力
- 批次历史列表和详情展示进度信息
- JSON/CSV 批次报告同步输出进度与能力位

### 50.2 已完成

已增强：

- `backend/app/models/system/admin_import_batch.py`
- `backend/migrations/versions/20260505_000016_add_admin_import_batch_progress.py`
- `backend/app/platform/admin/auto_crud.py`
- `backend/app/schemas/system/operations.py`
- `backend/app/services/system/operations.py`
- `backend/tests/unit/test_system_operations.py`
- `frontend/src/features/admin/resourceTypes.ts`
- `frontend/src/features/admin/ResourcePage.vue`

能力变化：

- `AdminImportBatch` 新增 `processed`
- `AdminImportBatch` 新增 `progress`
- `AdminImportBatch` 新增 `can_cancel`
- `AdminImportBatch` 新增 `can_retry`
- 通用导入响应新增 `processed/progress/can_cancel/can_retry`
- 同步导入完成后默认 `processed=total`、`progress=100`
- `failed` 和 `completed_with_errors` 批次默认标记 `can_retry=true`
- 批次详情 API 和列表 API 自动返回进度字段
- 批次 JSON 报告包含进度字段
- 批次 CSV 报告新增 `processed/progress/can_cancel/can_retry` 列
- 前端导入历史列表新增进度展示
- 前端批次详情新增进度、已处理和后续动作展示
- 前端状态筛选预留排队中、处理中、取消中/已取消等异步状态展示文案

### 50.3 设计取舍

本轮仍保持同步导入执行模型，不引入后台 worker、取消接口或重试接口。原因是：

- P4 当前目标是质量收口和契约稳定，不适合一次性引入新的运行时复杂度
- 真实异步导入需要同时处理源文件保存、任务恢复、取消幂等、重试策略、失败补偿和保留周期
- 先把批次进度字段落库，可以让历史 API、报告下载和前端展示提前稳定
- 后续切换为队列执行时，只需要让执行器分阶段更新 `processed/progress/status/can_cancel/can_retry`

当前 `can_cancel` 仅是能力位，默认同步导入为 `false`；当前 `can_retry` 仅表达“该批次适合重试”，不代表已经提供服务端重试执行接口。

### 50.4 验证

已通过：

- `backend .venv/Scripts/python.exe -m compileall app/models/system/admin_import_batch.py app/platform/admin/auto_crud.py app/schemas/system/operations.py app/services/system/operations.py`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_system_operations.py`
- `frontend npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`
- `frontend npm run build`
- `backend .venv/Scripts/python.exe -m pytest tests/unit/test_health_extended.py tests/unit/test_admin_registry.py tests/unit/test_auto_crud.py tests/unit/test_auto_crud_main_chain.py tests/unit/test_system_operations.py`
- `frontend npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`

验证结果：

- 后端编译检查通过
- 后端 system operations 单测 `10 passed`
- 前端导入结果单测 `3 passed`
- 前端 `tsc --noEmit && vite build` 通过
- 后端 P4/admin/system 完整批次 `46 passed`
- P4 E2E 冒烟测试 `2 passed`

### 50.5 下一步

1. 如继续异步导入方向，优先设计源文件保存、脱敏、保留周期与下载权限
2. 在文件存储策略明确后，再新增真实异步导入创建/查询/取消/重试 API
3. 若短期不进入真实异步执行，可继续做导入批次历史的运营体验收口，如批次关键词搜索、按操作者过滤和异常批次快捷复导

## 51. 后续专题交接

P0-P4 的 Admin Resource 改造、完善核查与质量收口任务已全部完成。生产级异步导入、文件持久化、取消、重试、清理和跨资源运营中心不再继续追加到本文档中，避免已完成台账无限膨胀。

后续增强主题已独立落地到：

- `docs/27-production-async-import-batch-operations-plan.md`

该专题从 A0 开始重新维护任务台账，当前边界为：

- P4-17 已完成进度契约
- A0 负责异步导入专题设计落地
- A1-A4 负责后续模型、worker、取消重试、清理和前端运营中心实现
