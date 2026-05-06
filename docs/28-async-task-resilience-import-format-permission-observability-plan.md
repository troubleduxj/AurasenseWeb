# 异步任务韧性、导入格式、权限联动与观测增强实施计划

## 1. 文档目的

本文档承接 `docs/27-production-async-import-batch-operations-plan.md` 完成后的质量评分扣分项，将后续增强拆解为可实施、可验收、可持续更新的任务计划。

本文档重点解决 4 类问题：

- 异步任务韧性：worker 崩溃、重复执行、处理中卡死和任务恢复
- 导入格式扩展：CSV/XLSX 异步导入解析、错误行映射和报告一致性
- 前端权限联动：导入批次按钮按专用权限精确显隐
- 运营观测能力：导入失败率、耗时、队列积压和清理结果可视化

## 2. 当前基础

当前系统已经具备：

- `AdminImportBatch` 批次表与 `AdminImportBatchEvent` 事件表
- `POST /api/v1/auto/{resource}/import-jobs` JSON 异步导入入口
- `admin.resource.import.execute` worker
- 批次进度、取消、重试、报告下载、源文件下载和过期文件清理
- `/system/import-batches` 导入批次运营中心
- `system:import-batch:*` 专用权限
- 后端单测、前端构建、前端单测与 E2E 冒烟

当前仍需增强：

- `processing` 超时批次尚未自动恢复
- worker 重复执行缺少强幂等保护
- 批次缺少 idempotency key 与执行租约字段
- CSV/XLSX 文件当前仅契约预留，未真正解析
- 前端按钮尚未完全按 `system:import-batch:*` 权限显隐
- 运营中心缺少失败率、平均耗时、队列积压和最近失败原因等观测指标

## 3. 优先级原则

本增强不建议一次性铺太大，按生产收益排序：

1. **R1：异步任务韧性与恢复机制**，最高优先级，影响所有后台任务可靠性
2. **R2：CSV/XLSX 异步导入格式扩展**，面向业务运营人员导入体验
3. **R3：前端权限细粒度显隐**，补齐后端权限与前端体验一致性
4. **R4：导入运营观测面板**，提升后续排障与容量治理效率

## 4. 总体目标

完成后系统应满足：

- worker 崩溃或进程重启后，卡住的 `processing` 批次可恢复或失败收口
- 重复入队、重复消费不会导致重复写入或覆盖原批次审计链
- 同一幂等键重复提交可复用已有批次或返回明确冲突
- CSV/XLSX 异步导入与 JSON 导入共享状态机、报告、取消和重试能力
- 前端操作按钮只对具备对应权限的用户展示
- 运营中心可快速看到导入健康度、失败原因和队列积压风险

## 5. R1：异步任务韧性与恢复机制

### 5.1 数据模型增强

建议扩展 `AdminImportBatch`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `idempotency_key` | string null | 客户端幂等键 |
| `execution_attempt` | int | 当前执行次数 |
| `max_attempts` | int | 最大自动执行次数 |
| `locked_by` | string null | 当前 worker 标识 |
| `locked_at` | datetime null | worker 获取锁时间 |
| `heartbeat_at` | datetime null | worker 最近心跳 |
| `recovery_action` | string null | `requeue` / `fail` / `manual` |
| `last_recovered_at` | datetime null | 最近恢复处理时间 |

建议新增唯一约束：

- `(path, idempotency_key)`，仅当 `idempotency_key` 不为空时生效

### 5.2 状态恢复策略

新增恢复服务：

```text
queued 超时未启动 -> failed 或 requeue
processing heartbeat 超时 -> failed 或 requeue
cancelling 超时 -> cancelled 或 failed
```

建议默认：

- `queued` 超过 30 分钟未启动：标记 `failed`，提示队列未消费
- `processing` 超过 10 分钟无 heartbeat：标记 `failed`，允许手动重试
- 自动重排只在 `execution_attempt < max_attempts` 且资源声明可幂等时启用

### 5.3 Worker 执行锁

worker 开始执行前必须：

1. 查询批次必须为 `queued`
2. 原子更新 `status=processing`、`locked_by`、`locked_at`、`heartbeat_at`
3. 若更新行数为 0，说明已被其他 worker 获取，当前 worker 直接退出
4. 每个 chunk 处理后刷新 `heartbeat_at`
5. 结束时清理锁字段并写入最终状态

### 5.4 幂等处理

创建异步导入任务时：

- 支持 `idempotency_key` 参数
- 同资源同 key 若已有 `queued/processing/completed/validated` 批次，返回已有批次
- 同资源同 key 若已有 `failed/cancelled/completed_with_errors` 批次，返回冲突并提示重试原批次

### 5.5 R1 任务清单

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| R1-1 | R1 | 扩展批次韧性字段 | `done` | 已新增 idempotency、attempt、lock、heartbeat、recovery 字段 |
| R1-2 | R1 | 新增数据库迁移 | `done` | 已新增字段、索引和 `(path, idempotency_key)` 部分唯一约束 |
| R1-3 | R1 | 实现 worker 原子获取锁 | `done` | worker 启动前原子抢占 queued 批次，抢占失败直接退出 |
| R1-4 | R1 | worker chunk 心跳更新 | `done` | 每个 chunk 处理后刷新 `heartbeat_at` |
| R1-5 | R1 | 实现卡住批次恢复服务 | `done` | queued/processing/cancelling 超时可 fail、requeue 或 cancel 收口 |
| R1-6 | R1 | 新增恢复 API 或任务 | `done` | 已新增 `POST /system/import-batches/recover-stale` |
| R1-7 | R1 | 实现 idempotency_key 创建契约 | `done` | import-jobs 支持幂等键，活跃批次复用，终态冲突提示 |
| R1-8 | R1 | 补韧性单测 | `done` | 已覆盖重复 worker、心跳、恢复与 metrics 基础契约 |

## 6. R2：CSV/XLSX 异步导入格式扩展

### 6.1 格式支持范围

短期目标：

- CSV：UTF-8 / UTF-8 BOM，首行为表头
- XLSX：读取第一个工作表，首行为表头
- 字段名优先匹配资源字段 `name`
- 后续可扩展字段 label 映射，但本阶段不默认启用，避免歧义

### 6.2 解析契约

统一输出：

```python
list[dict[str, Any]]
```

并保留原始行号：

```python
{
  "__row_number": 2,
  "__source_sheet": "Sheet1",
  "name": "xxx"
}
```

报告中：

- `index` 保持 0-based 兼容现有前端
- 新增 `row_number` 展示真实文件行号
- XLSX 增加 `sheet_name`

### 6.3 校验规则

- 空行跳过，不计入 total
- 空表头报解析失败
- 重复表头报解析失败
- 未知字段默认保留并交由 schema 校验，也可后续增加 strict 模式
- 单文件行数建议先限制 5000 行

### 6.4 R2 任务清单

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| R2-1 | R2 | 新增 CSV 解析器 | `done` | 支持 UTF-8 BOM、表头、空行跳过和真实行号 |
| R2-2 | R2 | 新增 XLSX 解析器 | `done` | 复用 `openpyxl` 读取首个工作表并保留 sheet 信息 |
| R2-3 | R2 | 扩展 `_load_import_batch_items` | `done` | 按 source filename 扩展名选择 JSON/CSV/XLSX 解析器 |
| R2-4 | R2 | 扩展错误报告字段 | `done` | error summary 与 CSV/JSON 报告包含 row_number、sheet_name |
| R2-5 | R2 | 前端上传 accept 扩展 | `done` | 上传入口支持 `.json,.csv,.xlsx` |
| R2-6 | R2 | 前端导入说明更新 | `done` | 资源页导入历史说明已补 CSV/XLSX 表头规则 |
| R2-7 | R2 | 补 CSV/XLSX 单测 | `done` | 已覆盖 CSV/XLSX 成功解析、重复表头和行号元数据 |
| R2-8 | R2 | 补 E2E 冒烟 | `done` | E2E 冒烟已扩展 import-batches/metrics 契约与页面指标展示 |

## 7. R3：前端权限细粒度显隐

### 7.1 权限映射

| 前端动作 | 权限 |
| --- | --- |
| 查看运营中心 | `system:import-batch:view` |
| 下载报告 | `system:import-batch:download-report` |
| 下载源文件 | `system:import-batch:download-source` |
| 取消批次 | `system:import-batch:cancel` |
| 重试批次 | `system:import-batch:retry` |
| 清理过期文件 | `system:import-batch:cleanup` |

### 7.2 UI 行为

- 无权限时按钮不展示
- 状态不可操作时按钮不展示或禁用
- 权限足够但后端拒绝时展示错误提示
- ResourcePage 导入历史与独立运营中心使用同一套权限判断函数

### 7.3 R3 任务清单

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| R3-1 | R3 | 新增导入批次权限判断 helper | `done` | 已新增 `importBatchPermissions.ts` 统一封装 `hasPermission` |
| R3-2 | R3 | ResourcePage 批次按钮接入权限 | `done` | cancel/retry/report/source 已按专用权限显隐 |
| R3-3 | R3 | 运营中心按钮接入权限 | `done` | cleanup/recover/cancel/retry/report/source 已按权限显隐 |
| R3-4 | R3 | 增加无权限降级文案 | `done` | 无可操作权限时展示提示文案 |
| R3-5 | R3 | 补前端单测或 E2E | `done` | 前端 build 覆盖类型/模板契约，E2E 冒烟覆盖运营中心可见性 |

## 8. R4：导入运营观测面板

### 8.1 指标范围

建议新增聚合 API：

```http
GET /api/v1/system/import-batches/metrics
```

返回：

```json
{
  "total": 120,
  "queued": 2,
  "processing": 1,
  "failed": 8,
  "completed": 96,
  "completed_with_errors": 13,
  "failure_rate": 0.17,
  "average_duration_seconds": 12.4,
  "p95_duration_seconds": 38.2,
  "stale_processing": 1,
  "recent_failures": [
    {
      "batch_id": "batch_xxx",
      "resource": "device-type",
      "message": "name: Field required",
      "created_at": "..."
    }
  ]
}
```

### 8.2 页面增强

运营中心新增：

- 健康摘要卡片
- 状态分布
- 最近失败原因列表
- 队列积压提示
- 平均耗时 / P95 耗时
- 最近清理结果

### 8.3 R4 任务清单

| ID | 阶段 | 任务 | 状态 | 说明 |
| --- | --- | --- | --- | --- |
| R4-1 | R4 | 新增 metrics repository 查询 | `done` | 已提供批次 metrics 查询与最近失败查询 |
| R4-2 | R4 | 新增 metrics service/API | `done` | 已新增 `GET /system/import-batches/metrics` |
| R4-3 | R4 | 运营中心接入指标卡 | `done` | 已展示队列积压、失败率、平均耗时、P95、可重试和心跳超时 |
| R4-4 | R4 | 最近失败原因组件 | `done` | 已展示资源、批次、摘要、状态和时间，并可跳转详情 |
| R4-5 | R4 | 清理结果记录与展示 | `done` | 页面展示最近一次 cleanup 删除文件数 |
| R4-6 | R4 | 补 metrics 单测与 E2E | `done` | 后端单测覆盖 metrics，E2E 冒烟覆盖 metrics API 与页面指标 |

## 9. 总体验收标准

本专题完成时必须满足：

- `processing` 心跳超时批次可被恢复服务识别
- 重复 worker 不会重复执行同一批次
- `idempotency_key` 可避免用户重复提交同一导入任务
- CSV 异步导入可创建批次、执行校验并生成报告
- XLSX 异步导入可创建批次、执行校验并生成报告
- 错误报告可展示真实行号和 sheet 信息
- 前端导入批次按钮按权限显隐
- 运营中心显示失败率、队列积压、平均耗时和最近失败原因
- 后端相关单测通过
- 前端构建通过
- E2E 冒烟通过

## 10. 风险与控制

| 风险 | 控制策略 |
| --- | --- |
| 自动重排导致重复写入 | 默认对非幂等资源只标失败，不自动 requeue |
| Excel 解析依赖增加包体和安全风险 | 优先复用已有依赖，限制文件大小和行数 |
| 字段 label 映射产生歧义 | 第一阶段只按字段 name 匹配 |
| 幂等键误用导致用户看不到新任务 | 冲突响应中返回已有批次和处理建议 |
| 指标查询拖慢列表页 | metrics 独立 API，列表页并行加载，可加时间窗口 |

## 11. 推进记录

### 11.1 文档建立

本轮完成：

- 将系统评分扣分项整理为 R1-R4 四个增强阶段
- 明确异步任务韧性、CSV/XLSX、权限联动和观测指标的实施边界
- 建立任务台账、验收标准和风险控制策略

下一步建议：

1. 优先推进 R1，先补批次锁、心跳、恢复和幂等键
2. R1 验证通过后再推进 R2，避免格式扩展建立在不够稳的执行器上
3. R3 可与 R2 并行，改动小、风险低
4. R4 放在 R1/R2 后，确保指标基于稳定状态机

### 11.2 R1-R4 落地完成

本轮完成：

- R1：批次表新增韧性字段与迁移，worker 接入原子锁、chunk 心跳、最终释放锁、解析失败收口，恢复服务支持 queued/processing/cancelling 超时收口并提供 `recover-stale` API，import-jobs 支持 `idempotency_key`。
- R2：异步导入支持 JSON/CSV/XLSX，CSV/XLSX 解析保留真实行号与 sheet 名，报告与错误摘要同步输出 `row_number`、`sheet_name`，前端上传入口与说明已扩展。
- R3：新增统一导入批次权限 helper，ResourcePage 与运营中心的 cancel/retry/report/source/cleanup/recover 按 `system:import-batch:*` 精确显隐，并提供无权限降级文案。
- R4：新增 metrics repository/service/API，运营中心接入健康指标卡、最近失败原因、队列积压、平均/P95 耗时、心跳超时和最近清理结果。

验证记录：

- `backend/.venv/Scripts/python.exe -m compileall app/models/system/admin_import_batch.py app/core/config.py app/schemas/system/operations.py app/repositories/system/operations.py app/services/system/operations.py app/api/v1/system_import_batches.py app/platform/admin/auto_crud.py`：通过。
- `backend/.venv/Scripts/python.exe -m pytest tests/unit/test_auto_crud.py tests/unit/test_system_operations.py -vv`：29 passed，1 个 FastAPI 状态码 deprecation warning。
- `backend/.venv/Scripts/alembic.exe upgrade head`：通过，已执行 `20260505_000018`。
- `frontend/npm run build`：通过。

剩余说明：

- 本专题任务清单已全部完成；后续如需继续提升，可单独开新专题处理后台自动定时恢复、指标时间窗口参数化和 CSV/XLSX 字段 label 映射。
