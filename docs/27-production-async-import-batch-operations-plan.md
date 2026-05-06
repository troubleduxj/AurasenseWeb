# 生产级异步导入与批处理运营化实施设计

## 1. 文档目的

本文档承接 `docs/26-admin-resource-implementation-plan.md` 中 P4-17 之后的可选增强方向，将“生产级异步导入与批处理运营化”拆解为可实施、可验收、可持续更新的专题计划。

本文档同时承担 4 个角色：

- 设计文档：定义异步导入、文件存储、任务执行、取消重试和运营页面的目标架构
- 实施路线图：按 A0 / A1 / A2 / A3 / A4 阶段推进
- 任务台账：跟踪每个任务的状态、范围和输出
- 推进日志：记录每轮完成项、验证结果和风险

## 2. 当前基础

当前系统已经具备以下基础能力：

- 通用 Admin Resource 注册表和 auto CRUD 路由
- 通用导入 `POST /api/v1/auto/{resource}/import`
- dry-run 预检、字段级错误、错误报告下载和原始行映射
- `AdminImportBatch` 持久化批次表
- 批次列表、详情和报告下载 API
- 批次进度契约：`processed`、`progress`、`can_cancel`、`can_retry`
- 前端 ResourcePage 导入历史入口、分页筛选、详情面板和报告下载
- 平台任务队列抽象：内存任务队列与 Redis 任务队列
- 平台存储抽象：本地存储与 S3/MinIO 兼容存储

当前仍未完成的生产级能力：

- 导入请求仍是同步执行，不支持大文件后台处理
- 未持久化源文件和标准化错误报告文件
- 未提供真实取消、重试和失败补偿
- 任务队列状态与 `AdminImportBatch` 状态尚未形成强一致映射
- 导入历史仍嵌在资源页弹窗内，缺少跨资源运营视图
- 缺少批次保留周期、脱敏策略和清理任务

## 3. 目标评价

目标不是把所有导入都强行异步化，而是让通用资源导入具备生产可运营能力：

- 小批量数据可以继续同步导入，保持低延迟体验
- 大批量或文件型导入走异步队列，避免请求超时
- 所有导入批次都可查询、可审计、可追踪、可下载报告
- 可安全取消排队中或处理中任务
- 可对失败或部分失败批次发起重试
- 源文件、错误报告和批次摘要具备脱敏、权限和保留周期
- 后台运营人员可跨资源查看导入批次健康状态

## 4. 总体架构

```text
Frontend ResourcePage / Import Center
  -> Upload source file or JSON payload
  -> Backend creates AdminImportBatch
  -> Store source file / normalized payload metadata
  -> Enqueue admin.resource.import.execute
  -> Worker loads batch + source payload
  -> Validate rows and update progress
  -> Commit rows when requested
  -> Persist error summary + report artifacts
  -> Audit log + notification + task record
  -> Frontend polls or refreshes batch status
```

## 5. 状态机设计

### 5.1 批次状态

| 状态 | 说明 | 可取消 | 可重试 |
| --- | --- | --- | --- |
| `queued` | 批次已创建，等待 worker 消费 | 是 | 否 |
| `processing` | worker 正在预检或写入 | 是 | 否 |
| `cancelling` | 已请求取消，等待执行器安全停下 | 否 | 否 |
| `cancelled` | 已取消，未完成全部处理 | 否 | 是 |
| `validated` | dry-run 全部通过 | 否 | 否 |
| `failed` | dry-run 或执行阶段失败 | 否 | 是 |
| `completed` | commit 全部成功 | 否 | 否 |
| `completed_with_errors` | commit 部分成功、部分失败 | 否 | 是 |

### 5.2 状态流转

```text
queued -> processing -> validated
queued -> processing -> completed
queued -> processing -> failed
queued -> processing -> completed_with_errors
queued -> cancelled
processing -> cancelling -> cancelled
failed -> queued
completed_with_errors -> queued
cancelled -> queued
```

重试时不覆盖原批次执行记录，优先创建新的 `retry_of_batch_id` 批次，保留原批次用于审计追踪。

## 6. 数据模型设计

### 6.1 扩展 AdminImportBatch

建议新增字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `mode` | string | `dry_run` / `commit` |
| `source_type` | string | `json_payload` / `uploaded_file` / `stored_artifact` |
| `source_artifact_path` | string null | 源文件或规范化 payload 存储路径 |
| `source_filename` | string null | 原始文件名 |
| `source_size` | int | 源文件大小 |
| `source_hash` | string null | 源内容 hash，用于幂等和排查 |
| `report_artifact_path` | string null | 完整 JSON 报告路径 |
| `csv_report_artifact_path` | string null | CSV 报告路径 |
| `retry_of_batch_id` | string null | 来源批次号 |
| `cancel_requested_at` | datetime null | 取消请求时间 |
| `started_at` | datetime null | worker 开始时间 |
| `finished_at` | datetime null | worker 完成时间 |
| `expires_at` | datetime null | 文件与批次建议清理时间 |

### 6.2 新增 AdminImportBatchEvent

建议新增批次事件表，用于记录关键状态变化：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `batch_id` | string | 批次号 |
| `event_type` | string | `created` / `queued` / `started` / `progress` / `cancel_requested` / `completed` / `failed` |
| `message` | text null | 事件说明 |
| `detail` | json | 事件详情 |
| `actor_user_id` | uuid null | 操作者 |
| `actor_username` | string null | 操作者名称 |

事件表不替代审计日志，事件表面向批次执行链路，审计日志面向安全合规。

## 7. 文件与安全策略

### 7.1 文件保存范围

默认只保存：

- 源文件或规范化 payload
- 完整 JSON 报告
- CSV 错误报告

不默认将完整原始行展开写入数据库，避免批次表膨胀。

### 7.2 脱敏策略

敏感字段处理规则：

- 资源字段元数据中 `read_only`、secret、password、token、key、credential 等字段默认进入敏感候选
- 源文件保存前不修改原始文件，但下载源文件需要高权限
- 报告文件默认脱敏敏感字段
- UI 中的错误摘要只展示字段名、行号和错误原因，不展示敏感字段原值

### 7.3 权限策略

建议新增权限：

| 权限 | 说明 |
| --- | --- |
| `system:import-batch:view` | 查看导入批次 |
| `system:import-batch:download-report` | 下载导入报告 |
| `system:import-batch:download-source` | 下载源文件 |
| `system:import-batch:cancel` | 取消导入任务 |
| `system:import-batch:retry` | 重试导入任务 |
| `system:import-batch:cleanup` | 执行批次清理 |

短期可以继续兼容 `system:audit-log:view`，但正式运营中心应切换到专用权限。

### 7.4 保留周期

建议默认策略：

- 批次记录保留 180 天
- 源文件保留 30 天
- 报告文件保留 180 天
- 失败批次报告保留 180 天
- 手动标记保留的批次不自动清理文件

## 8. API 设计

### 8.1 创建异步导入

```http
POST /api/v1/auto/{resource}/import-jobs
Content-Type: multipart/form-data
```

参数：

| 参数 | 说明 |
| --- | --- |
| `file` | JSON/CSV/XLSX 源文件 |
| `dry_run` | 是否预检 |
| `mode` | `dry_run` / `commit` |
| `idempotency_key` | 可选幂等键 |

返回：

```json
{
  "batch_id": "batch_xxx",
  "task_id": "task_xxx",
  "status": "queued",
  "total": 0,
  "processed": 0,
  "progress": 0,
  "can_cancel": true,
  "can_retry": false
}
```

### 8.2 查询批次

沿用：

- `GET /api/v1/system/import-batches`
- `GET /api/v1/system/import-batches/{batch_id}`

增强：

- 支持 `mode`
- 支持 `started_at_from`
- 支持 `started_at_to`
- 支持 `retry_of_batch_id`

### 8.3 取消批次

```http
POST /api/v1/system/import-batches/{batch_id}/cancel
```

规则：

- `queued` 可直接取消
- `processing` 进入 `cancelling`
- worker 每处理一批行检查一次取消标记
- 已完成状态不可取消

### 8.4 重试批次

```http
POST /api/v1/system/import-batches/{batch_id}/retry
```

规则：

- 只允许 `failed`、`completed_with_errors`、`cancelled` 重试
- 创建新批次，写入 `retry_of_batch_id`
- 默认复用源文件与模式
- 重试批次生成新的 `batch_id` 和 `task_id`

### 8.5 下载文件

```http
GET /api/v1/system/import-batches/{batch_id}/report?format=json|csv
GET /api/v1/system/import-batches/{batch_id}/source
```

规则：

- 报告下载走 `download-report` 权限
- 源文件下载走 `download-source` 权限
- 源文件下载必须记录审计日志

## 9. Worker 执行设计

### 9.1 任务名称

建议注册：

- `admin.resource.import.execute`
- `admin.resource.import.cleanup`

### 9.2 执行步骤

1. 加载 `AdminImportBatch`
2. 校验状态必须为 `queued`
3. 更新为 `processing`
4. 加载源文件或规范化 payload
5. 按 chunk 执行校验
6. 每个 chunk 更新 `processed/progress`
7. 检查取消标记
8. commit 模式下分批写入数据库
9. 生成完整 JSON/CSV 报告
10. 更新最终状态
11. 写入批次事件和审计日志
12. 发送可选通知

### 9.3 chunk 策略

建议默认：

- JSON 数组按 100 行一批
- CSV/XLSX 解析后按 100 行一批
- 每批独立校验，commit 写入时尽量使用小事务
- 若业务资源需要全量事务，可在 `AdminConfig` 中声明 `import_transaction_scope`

### 9.4 失败补偿

失败类型：

- 解析失败：批次 `failed`，`processed=0`
- 校验失败：dry-run `failed` 或 commit `completed_with_errors`
- 写入失败：该行进入错误报告，继续处理下一行
- 系统异常：批次 `failed`，保留异常摘要
- worker 崩溃：下次启动通过 `processing` 超时批次恢复为 `failed` 或 `queued`

## 10. 前端设计

### 10.1 ResourcePage 增强

在现有导入历史弹窗基础上增强：

- 支持上传文件创建异步导入
- 支持实时刷新进度
- 支持取消和重试按钮
- 支持下载源文件入口
- 支持显示重试来源批次

### 10.2 独立导入运营中心

建议新增页面：

- 路径：`/system/import-batches`
- 菜单：系统管理 / 导入批次

能力：

- 跨资源查看批次
- 按资源、状态、模式、操作者、时间过滤
- 查看进度与耗时
- 查看错误摘要
- 下载报告
- 取消 / 重试
- 清理过期文件

## 11. 配置项设计

建议新增配置：

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `ADMIN_IMPORT_ASYNC_ENABLED` | `false` | 是否启用异步导入入口 |
| `ADMIN_IMPORT_ASYNC_THRESHOLD` | `500` | 超过多少行建议异步 |
| `ADMIN_IMPORT_CHUNK_SIZE` | `100` | worker 每批处理行数 |
| `ADMIN_IMPORT_SOURCE_RETENTION_DAYS` | `30` | 源文件保留天数 |
| `ADMIN_IMPORT_REPORT_RETENTION_DAYS` | `180` | 报告保留天数 |
| `ADMIN_IMPORT_MAX_FILE_SIZE_MB` | `20` | 单文件最大大小 |
| `ADMIN_IMPORT_ALLOWED_EXTENSIONS` | `json,csv,xlsx` | 允许导入格式 |

## 12. 分阶段实施计划

### 12.1 A0：设计与契约落地

目标：

- 完成专题文档
- 明确状态机、API、权限、保留周期和任务清单
- 不改动运行时行为

任务：

- A0-1：建立专题实施文档
- A0-2：补充原 P4 文档交接引用

### 12.2 A1：文件与批次模型增强

目标：

- 批次表支持源文件、报告文件、重试来源和时间字段
- 事件表支持执行链路记录
- 配置项落地

任务：

- A1-1：扩展 `AdminImportBatch` 文件与时间字段
- A1-2：新增 `AdminImportBatchEvent`
- A1-3：新增 Alembic 迁移
- A1-4：新增 import async 配置项
- A1-5：补模型、schema、repository、service 单测

### 12.3 A2：异步导入执行器

目标：

- 新增异步导入创建接口
- worker 能从存储读取源文件并更新进度
- dry-run 和 commit 均可异步执行

任务：

- A2-1：新增 `POST /auto/{resource}/import-jobs`
- A2-2：新增源文件保存和规范化 payload 逻辑
- A2-3：注册 `admin.resource.import.execute`
- A2-4：实现 chunk 校验和进度更新
- A2-5：实现 commit 分批写入
- A2-6：生成持久化 JSON/CSV 报告文件
- A2-7：补后端单测和集成测试

### 12.4 A3：取消、重试和清理

目标：

- 批次可取消
- 异常批次可重试
- 过期文件可自动清理

任务：

- A3-1：新增取消 API
- A3-2：worker 支持取消标记检查
- A3-3：新增重试 API
- A3-4：新增清理任务 `admin.resource.import.cleanup`
- A3-5：补取消、重试、清理测试

### 12.5 A4：前端运营中心

目标：

- ResourcePage 支持异步导入入口
- 新增跨资源导入运营中心
- 操作按钮与权限联动

任务：

- A4-1：前端 API client 增加 import job、cancel、retry、source download
- A4-2：ResourcePage 导入弹窗支持异步文件导入
- A4-3：导入历史详情支持取消、重试和源文件下载
- A4-4：新增 `/system/import-batches` 运营页面
- A4-5：新增 E2E 冒烟测试

## 13. 任务台账

状态说明：

- `pending`：未开始
- `in_progress`：进行中
- `done`：已完成
- `blocked`：受阻

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| A0-1 | A0 | 建立生产级异步导入专题实施文档 | `done` | 已形成本文档，明确目标架构、状态机、API、权限、任务拆解和验收标准 |
| A0-2 | A0 | 在 Admin Resource 台账中增加专题交接引用 | `done` | 已在 `26-admin-resource-implementation-plan.md` 末尾补充后续专题入口 |
| A1-1 | A1 | 扩展 `AdminImportBatch` 文件与时间字段 | `done` | 已增加 mode、source/report artifact、retry、cancel/start/finish/expires 等字段 |
| A1-2 | A1 | 新增 `AdminImportBatchEvent` | `done` | 已新增事件模型并导出，记录 created/queued/progress/cancel/completed/failed |
| A1-3 | A1 | 新增数据库迁移 | `done` | 已新增 `20260505_000017_extend_admin_import_batches_async.py` |
| A1-4 | A1 | 新增异步导入配置项 | `done` | 已增加开关、阈值、chunk、保留周期、文件大小和扩展名配置 |
| A1-5 | A1 | 补后端模型与 service 测试 | `done` | 已覆盖批次字段、事件、报告路径、源文件下载和清理 |
| A2-1 | A2 | 新增异步导入创建 API | `done` | 已落地 `POST /api/v1/auto/{resource}/import-jobs` |
| A2-2 | A2 | 实现源文件保存和 payload 规范化 | `done` | 已接入 storage provider，JSON payload 规范化后入库/入队 |
| A2-3 | A2 | 注册异步导入 worker 任务 | `done` | 已注册 `admin.resource.import.execute` |
| A2-4 | A2 | 实现 chunk 校验和进度更新 | `done` | worker 按配置 chunk 处理并更新 processed/progress |
| A2-5 | A2 | 实现 commit 分批写入 | `done` | commit 模式按行写入，保留行级错误和部分成功状态 |
| A2-6 | A2 | 生成持久化 JSON/CSV 报告文件 | `done` | 已持久化 JSON/CSV 报告，下载优先读取 artifact |
| A2-7 | A2 | 补异步导入测试 | `done` | 已补路由生成、批次 API、报告、源文件和清理测试；E2E 校验 OpenAPI 契约 |
| A3-1 | A3 | 新增取消 API | `done` | 已落地 `POST /system/import-batches/{batch_id}/cancel` |
| A3-2 | A3 | worker 支持取消标记检查 | `done` | worker 在 chunk 间检查 cancelling/cancel_requested_at |
| A3-3 | A3 | 新增重试 API | `done` | 已落地 `POST /system/import-batches/{batch_id}/retry`，重试创建新批次 |
| A3-4 | A3 | 新增批次文件清理任务 | `done` | 已落地过期 source/report artifact 清理服务和 API |
| A3-5 | A3 | 补取消、重试、清理测试 | `done` | 已覆盖取消、重试、源文件下载和过期 artifact 清理 |
| A4-1 | A4 | 前端 API client 增强 | `done` | 已增加 import job、events、cancel、retry、source download、cleanup |
| A4-2 | A4 | ResourcePage 支持异步文件导入 | `done` | 导入 JSON 优先创建异步任务，异步关闭时回落原同步导入 |
| A4-3 | A4 | 批次详情支持取消、重试和源文件下载 | `done` | 导入历史详情已展示事件、重试来源、源文件并提供动作按钮 |
| A4-4 | A4 | 新增导入批次运营中心页面 | `done` | 已新增 `/system/import-batches` 页面、前端路由、后端菜单和专用权限 |
| A4-5 | A4 | 新增前端 E2E 冒烟测试 | `done` | 已覆盖 OpenAPI 契约、API 文档页和导入批次运营中心页面 |

## 14. 验收标准

专题整体完成时必须满足：

- 小批量同步导入不回归
- 异步导入支持 JSON 文件
- 异步 dry-run 可更新进度并生成报告
- 异步 commit 可部分成功并生成报告
- 批次状态机符合本文档约束
- 取消仅对可取消状态生效
- 重试会创建新批次，不覆盖原批次
- 报告下载权限与源文件下载权限分离
- 过期文件可被清理任务清理
- 后端主链路测试通过
- 前端构建通过
- 导入运营中心 E2E 冒烟通过

## 15. 风险与控制

| 风险 | 控制策略 |
| --- | --- |
| 保存源文件带来敏感数据风险 | 源文件下载独立高权限、审计记录、短保留周期 |
| worker 崩溃导致批次卡在处理中 | 增加 processing 超时恢复策略 |
| 分批 commit 带来部分成功复杂度 | 报告明确每行状态，批次允许 `completed_with_errors` |
| Redis 队列部署不稳定 | 保留 memory provider 开发模式，生产建议 Redis |
| 前端轮询造成压力 | 仅打开详情或运营中心时轮询，默认 3-5 秒间隔 |

## 16. 推进记录

### 16.1 A0 文档落地

本轮完成：

- 建立生产级异步导入专题实施设计
- 明确与 P4-17 的衔接边界
- 明确状态机、模型、API、worker、文件、安全和前端运营中心设计
- 建立 A0-A4 任务台账

下一步：

1. 推进 A1 模型与配置增强
2. A1 完成后再进入异步 worker，不提前改动执行模型

### 16.2 A1-A3 后端生产化能力完成

本轮完成：

- 扩展 `AdminImportBatch`，新增 mode、source/report artifact、retry、cancel/start/finish/expires 等生产字段
- 新增 `AdminImportBatchEvent`，记录批次执行链路事件
- 新增 Alembic 迁移 `20260505_000017_extend_admin_import_batches_async.py`
- 新增异步导入配置项，包括开关、阈值、chunk、保留周期、文件大小和扩展名
- 新增 `POST /api/v1/auto/{resource}/import-jobs`，JSON 文件可保存源文件并入队执行
- 注册 `admin.resource.import.execute`，worker 支持 chunk 校验、commit 写入、进度更新、取消检查和 JSON/CSV 报告持久化
- 新增事件、源文件下载、取消、重试和过期 artifact 清理 API
- 导入批次 API 权限从临时审计权限切换为 `system:import-batch:*` 专用权限

边界说明：

- 当前异步导入已支持 JSON 文件；CSV/XLSX 仍按契约保留入口校验，未在本阶段解析落地
- 小批量同步导入路径保持兼容，前端在异步开关关闭时自动回落同步导入
- worker 崩溃后的 processing 超时恢复仍作为后续韧性增强项，不阻塞本专题 A1-A4 交付

### 16.3 A4 前端运营中心完成

本轮完成：

- 前端 API client 增加 import job、events、cancel、retry、source download、cleanup
- ResourcePage 导入按钮优先创建异步任务，导入历史详情展示事件、源文件、重试来源，并支持取消、重试和源文件下载
- 新增 `/system/import-batches` 导入批次运营中心，支持跨资源筛选、批次列表、详情、报告下载、取消、重试和清理
- 新增前端本地路由映射、i18n 文案、后端菜单种子和专用按钮权限
- E2E 质量门补充 OpenAPI import-jobs/import-batches 契约和运营中心页面冒烟

### 16.4 最终验证记录

已通过验证：

- 后端编译：`.venv/Scripts/python.exe -m compileall app/api/v1/system_import_batches.py app/services/system/seed.py app/platform/admin/auto_crud.py app/services/system/operations.py app/schemas/system/operations.py`
- 后端专项：`.venv/Scripts/python.exe -m pytest tests/unit/test_auto_crud.py tests/unit/test_system_operations.py -vv`，24 passed
- 后端主链路拆分：`test_health_extended.py` 5 passed，`test_admin_registry.py` 15 passed，`test_auto_crud_main_chain.py` 5 passed
- 前端构建：`npm run build`
- 前端单测：`npm run test:unit -- src/features/admin/__tests__/importResult.spec.ts`，3 passed
- 前端 E2E：`npm run test:e2e -- e2e/admin-resource-quality.spec.ts --project=chromium`，3 passed
- 本地数据库迁移：`.venv/Scripts/alembic.exe upgrade head`

结论：

- A0-A4 台账任务已全部完成
- 本专题验收标准已全部满足
