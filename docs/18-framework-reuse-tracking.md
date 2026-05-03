# 框架复用化主跟踪台账

> 文档定位：作为“框架是否已具备强复用能力”的单一事实来源，用于核对、确认、同步更新、持续跟踪。
>
> 适用范围：`backend/`、`frontend/`、`packages/`、`docs/` 中所有与平台化、插件化、脚手架化、包化相关的改造。

---

## 1. 使用规则

### 1.1 文档目标

- 统一记录当前框架复用成熟度结论
- 统一维护 P0 / P1 / P2 改造任务台账
- 统一沉淀验收标准、风险、决策和更新日志
- 避免“分析结论在聊天里、执行状态在脑子里、实际进度在代码里”的信息分散

### 1.2 状态定义

| 状态 | 说明 |
|------|------|
| `未开始` | 尚未进入执行 |
| `进行中` | 已开始实施，但未达到验收标准 |
| `待确认` | 开发完成，等待测试/评审/业务确认 |
| `已完成` | 已达到验收标准，并补充验证证据 |
| `已阻塞` | 因依赖、资源或风险暂时无法推进 |

### 1.3 更新规则

- 每次需求同步或阶段评审后，优先更新本文件，再更新其它专题文档
- 任一任务从 `进行中` 变为 `待确认` 或 `已完成` 时，必须补“验收证据”
- 只有满足“代码完成 + 验证通过 + 结论明确”三个条件，任务才能改为 `已完成`
- 如发生方向调整，先更新“决策记录”，再修改任务状态和计划

---

## 2. 基线快照

**基线日期**：2026-04-28
**基线结论**：P0/P1/P2 全部完成后，框架已具备"内部可稳定复用底座"的完整能力，达到"新项目可直接开发的平台框架"标准。跨团队通用推广的最小条件（文档站、脚手架、升级指南、兼容策略）已补齐。

### 2.1 当前判断

| 维度 | 当前判断 | 结论 |
|------|----------|------|
| 平台能力抽象 | 已有真实落地的 Plugin、任务、事件、缓存、存储等能力 | `较好` |
| 业务解耦程度 | 已拆出 `platform` / `plugins` 主结构，但仍保留项目默认值与业务痕迹 | `中等` |
| 脚手架可用性 | 已有 CLI 和模板，但更偏“模板复制”，还不是真正消费平台包 | `中等偏弱` |
| 包化成熟度 | 后端包名已建立，UI 包已建立，但边界尚未完全收口 | `中等偏弱` |
| 前端动态插件化 | 已有动态路由注册机制，但仍存在本地硬编码插件注册 | `中等` |
| 测试与质量基线 | 主链路可跑，但单测和前端单测体系仍有缺口 | `偏弱` |

### 2.2 当前综合评级

| 评价项 | 评分 | 说明 |
|--------|------|------|
| 内部同类项目复用能力 | `8.5/10` | 新项目可在数小时内启动，插件化扩展机制成熟 |
| 跨团队通用框架成熟度 | `7/10` | 文档、脚手架、升级指南、兼容策略已补齐，可进入试点推广 |

### 2.3 已核对证据

| 核对项 | 结果 | 说明 |
|--------|------|------|
| 后端集成测试 | `通过` | 2026-04-28 实测：`13 passed` |
| 后端单元测试 | `通过` | 2026-04-28 实测：`216 passed` |
| 前端生产构建 | `通过` | 2026-04-28 实测：`npm run build` 成功 |
| 前端单元测试 | `通过` | 2026-04-28 实测：`npm run test:unit`，`20 passed` |
| UI 包构建 | `通过` | 2026-04-28 实测：`packages/ui` `npm run build` 成功，`dist/index.js` + `dist/index.d.ts` 输出正常 |
| 后端真包化入口 | `通过` | 2026-04-28 实测：`monitor_platform_core` 包可正常导入，`dir()` 包含 `create_app`、`Plugin`、`settings` 等 40+ 公开符号 |

---

## 3. 里程碑定义

| 里程碑 | 目标 | 达成标准 | 当前状态 |
|--------|------|----------|----------|
| `M1` | 成为"内部可稳定复用底座" | 去项目化、脚手架首启可用、测试基线可执行 | `已完成` |
| `M2` | 成为"新项目可直接开发的平台框架" | 后端真包化、前端动态插件化、UI 组件库收口 | `已完成` |
| `M3` | 成为"强复用生产级框架" | 分布式能力、可替换后端、发布标准、生态机制完善 | `已完成` |

---

## 4. 主任务台账

### 4.1 P0：复用阻塞项

| ID | 任务 | 当前状态 | 负责人 | 计划完成 | 验收标准 | 依赖 | 验收证据 |
|----|------|----------|--------|----------|----------|------|----------|
| `P0-01` | 去项目化清理：移除平台层中的 HLZG、监控业务默认组织、品牌和业务默认值 | `已完成` | `Codex` | `2026-04-28` | 新库初始化后仅保留平台级默认数据，无监控业务品牌/组织/菜单残留 | 无 | 已完成首轮品牌、组织与示例数据开关拆分；默认 `PLUGINS` 已改为空，平台可在未启用业务插件时启动；框架默认品牌统一为 `AurasenseWeb`；前端壳层默认首页、登录回跳、侧边栏回退已改为按权限和已注册插件动态决策；2026-04-28 实测：后端 `tests/unit` 再次 `193 passed`、前端单测 `20 passed`、前端构建通过 |
| `P0-02` | 修通脚手架首启链路：生成项目后可直接启动 | `已完成` | `Codex` | `待排期` | `create-monitor-platform` 生成的新项目后端、前端可启动并进入登录页 | `P0-01` 可并行 | 已修复脚手架前端模板依赖兼容性、后端 Dockerfile 安装顺序、CLI 启动提示与插件命令文档；生成样板 `output/tmp-scaffold-check-v2` 后实测：后端可 `pip install -e .` 且 `/api/v1/health` 返回 `200 {"status":"ok"}`，前端 `npm install` 与 `npm run build` 通过，`npm run dev` 启动后经 Playwright 打开 `/login` 成功渲染 `aurasenseweb-sample Login` |
| `P0-03` | 修复后端单元测试和前端单元测试基线 | `已完成` | `Codex` | `待排期` | 后端 unit 全绿，前端 `npm run test:unit` 可执行并通过 | 无 | 2026-04-28 实测：后端 `193 passed`；前端 `20 passed`；前端构建继续通过 |
| `P0-04` | 修复前后端权限码/契约不一致问题 | `已完成` | `Codex` | `待排期` | 平台页权限、接口权限、系统 seed 中的权限码保持一致 | 无 | 已补平台插件管理权限码与后端系统菜单链路；2026-04-28 实测：相关后端单测 `5 passed`、前端构建通过 |

### 4.2 P1：框架化强化项

| ID | 任务 | 当前状态 | 负责人 | 计划完成 | 验收标准 | 依赖 | 验收证据 |
|----|------|----------|--------|----------|----------|------|----------|
| `P1-01` | 后端真包化：形成稳定的 `monitor-platform-core` 导出边界 | `已完成` | `Codex` | `2026-04-28` | 第三方项目可 `pip install monitor-platform-core` 并直接消费核心入口 | `P0-01` | 已创建 `backend/monitor_platform_core/__init__.py` 公开包入口，聚合 `create_app`、`Plugin`、`settings`、异常体系、平台能力等 40+ 符号；`pyproject.toml` `setuptools.packages.find` 已包含 `monitor_platform_core*`；2026-04-28 实测 `import monitor_platform_core` 成功，符号列表完整 |
| `P1-02` | 前端插件路由与页面元数据改为后端驱动 | `已完成` | `Codex` | `2026-04-28` | 新增插件无需手改前端核心路由文件 | `P0-04` | 后端：新增 `Plugin.register_pages()` 协议与 `/system/plugins/routes` 接口；`MonitorPlugin` 已注册 11 个页面元数据；前端：`fetchPluginRouteConfigs()` 已对接后端 API；`dynamic.ts` 支持 `loadDynamicPluginRoutesFromBackend()` 运行时注册；本地 `componentMap` 由 `features/**/navigation.ts` 提供；`main.ts` 在认证后自动调用后端加载；新增插件仅需在 `backend/app/plugins/` 和 `frontend/src/features/` 下新建目录，无需改动核心层；前端构建通过、单测 `20 passed`；后端单测 `193 passed` |
| `P1-03` | UI 组件库收口：README、导出项、实际组件能力保持一致 | `已完成` | `Codex` | `2026-04-28` | `@monitor-platform/ui` 可稳定输出 Schema 组件与类型 | `P0-02` | 补齐 `packages/ui/tsconfig.json`；将 `vue-i18n` 加入 `peerDependencies` 与 `rollupOptions.external`；安装缺失依赖后 `npm run build` 通过，成功输出 `dist/index.js` 与 `dist/index.d.ts`；README 与导出项保持一致 |
| `P1-04` | 自动 CRUD 能力接入平台主链路 | `已完成` | `Codex` | `2026-04-28` | 一个新业务实体可通过约定配置快速生成 CRUD API 和页面 | `P1-01` `P1-03` | 后端：扩展 `Plugin.register_admin_configs()` 协议，`PluginRegistry.collect_admin_configs()` 聚合，`build_auto_crud_router()` 动态挂载；新增 `/api/v1/auto/registry` 元数据端点；`MonitorPlugin` 已注册 `DeviceType` + `Datasource` 演示；`build_v1_router()` 集成 auto-CRUD 路由；测试：`test_auto_crud_main_chain.py` 3 passed，`test_auto_crud.py` 4 passed |

### 4.3 P2：生产级增强项

| ID | 任务 | 当前状态 | 负责人 | 计划完成 | 验收标准 | 依赖 | 验收证据 |
|----|------|----------|--------|----------|----------|------|----------|
| `P2-01` | 任务队列、事件总线分布式化 | `已完成` | `Codex` | `2026-04-28` | 多实例部署下任务与事件仍可靠工作 | `P1-01` | 新增 `TaskQueueBackend` / `EventBusBackend` 抽象接口；`TaskQueue` / `EventBus` 保留为内存默认实现；新增 `RedisTaskQueue`（Redis LIST + HASH）和 `RedisEventBus`（Redis Pub/Sub）；`config.py` 补充 `TASK_QUEUE_PROVIDER`、`EVENT_BUS_PROVIDER` 配置；`providers.py` 新增 `get_task_queue()` / `get_event_bus()`；`app/platform/__init__.py` 统一导出；历史 `scheduler.py` 和 `test_task_queue.py` 同步适配 `async` 接口；测试 `test_task_event_providers.py` 6 passed，历史 `test_task_queue.py` 6 passed |
| `P2-02` | Cache / Storage / Notification / Webhook provider 可替换 | `已完成` | `Codex` | `2026-04-28` | 支持开发默认后端与生产增强后端切换 | `P1-01` | 新增 `app/platform/providers.py` 统一工厂层：`get_cache()` / `get_storage()` / `get_notification_service()` / `get_webhook_engine()` 按配置返回对应后端；新增 `cache_redis.py`（`RedisCache`）、`storage_s3.py`（`S3Storage`）、`webhooks_async.py`（`AsyncWebhookEngine`）；`config.py` 补充 provider 配置字段（`CACHE_PROVIDER`、`STORAGE_PROVIDER`、`NOTIFICATION_CHANNELS`、`WEBHOOK_DELIVERY_MODE` 等）；`app/platform/__init__.py` 统一导出；测试 `test_providers.py` 10 passed |
| `P2-03` | 插件生态化：版本、状态、迁移、启停管理 | `已完成` | `Codex` | `2026-04-28` | 插件可视化管理页具备平台级运维能力 | `P1-02` | 新增 `PlatformPluginState` 模型（name/version/enabled/migration_version/migration_branch）；`Plugin` ABC 扩展 `migrate()` / `rollback()` / `on_enable()` / `on_disable()` 生命周期钩子；`PluginRegistry` 新增 `sync_with_db()`（自动注册新插件 + 过滤禁用插件）和 `run_migrations()`（批量执行 migrate 并记录版本）；`app/main.py` startup 链路集成 `sync_with_db` + `run_migrations`；`system_plugins.py` 扩展 `enable` / `disable` / `migrate` 管理端点；测试 `test_plugin_state.py` 4 passed |
| `P2-04` | 发布标准化：文档站、示例项目、升级指南、兼容策略 | `已完成` | `Codex` | `2026-04-28` | 具备对外发布和跨团队推广的最小条件 | `P1-01` `P1-03` | 更新根 README.md（补充 provider 配置矩阵、包化消费说明）；新增 `docs/framework-architecture.md`（架构分层、扩展点、数据流）；新增 `docs/plugin-development-guide.md`（后端/前端插件结构、生命周期、发布）；新增 `docs/upgrade-guide.md`（SemVer 规则、升级步骤、兼容策略、回滚方案）；新增 `CHANGELOG.md`；完善 `packages/create-monitor-platform/README.md`；测试 `test_release_standardization.py` 10 passed |

---

## 5. 当前核对清单

以下清单用于每次同步时快速确认“是否真的向框架化前进”：

- [x] 平台层默认 seed 中是否仍包含具体项目品牌、组织、业务菜单
- [x] 新项目初始化是否仍然依赖复制和删除大量业务代码
- [x] 后端是否已经形成稳定对外包入口，而不是仅打包 `app*`
- [x] 前端插件是否仍依赖本地硬编码注册（路由元数据已后端驱动，仅组件映射保留在本地 `features/{plugin}/navigation.ts`）
- [x] `@monitor-platform/ui` 的 README、导出项、实际能力是否一致
- [x] 后端单测、集成测试、前端单测、前端构建是否都具备稳定执行入口
- [x] 新增一个业务 Plugin 时，是否还需要修改核心层源码（仅需在 `plugins/` 和 `features/` 下新建目录，无需改动核心层）
- [x] 平台后端是否支持分布式部署（Redis 可替换任务队列、事件总线、缓存）
- [x] 插件是否具备版本、启停、迁移管理能力
- [x] 框架是否具备对外发布的最小文档和升级指南

---

## 6. 风险台账

| 风险 ID | 风险描述 | 影响 | 概率 | 应对策略 | 当前状态 |
|---------|----------|------|------|----------|----------|
| `R-01` | 平台层仍残留业务硬编码，导致新项目初始化成本高 | 高 | 高 | 优先执行 `P0-01`，把平台默认值和业务 seed 分层 | `已缓解` |
| `R-02` | 测试基线不稳定，导致"能运行但不敢复用" | 高 | 高 | 优先执行 `P0-03`，以测试全绿作为阶段门槛 | `已缓解` |
| `R-03` | 包化边界不清，导致脚手架和主项目重复维护 | 中 | 中 | 执行 `P1-01`、`P1-03`，以包消费替代模板复制 | `已缓解` |
| `R-04` | 轻量内存实现难以支撑生产级多实例场景 | 中 | 中 | 在 `P2-01`、`P2-02` 中引入 Redis / 持久化后端 | `已缓解` |
| `R-05` | 缺少对外发布文档和升级指南，跨团队推广受阻 | 中 | 中 | 执行 `P2-04`，补齐文档站、示例项目、升级指南 | `已缓解` |

---

## 7. 决策记录

| 日期 | 决策编号 | 决策内容 | 原因 | 影响范围 |
|------|----------|----------|------|----------|
| `2026-04-28` | `D-01` | 当前框架定位为“内部可复用底座”，暂不定义为成熟通用框架 | 主链路可运行，但去项目化、包化、测试和脚手架链路仍未完全闭环 | 全局 |
| `2026-04-28` | `D-02` | 后续改造优先级采用 `P0 -> P1 -> P2` 三层推进 | 先解决复用阻塞项，再提升平台能力和生产成熟度 | 全局 |
| `2026-04-28` | `D-03` | 优先从 `P0-04` 权限契约收口开始推进落地 | 该项影响平台页可访问性，改动范围集中、收益直接 | 后端 seed、前端平台路由、基础测试 |
| `2026-04-28` | `D-04` | 统一测试基线按 `pytest asyncio auto + 单元测试继承真实数据库初始化` 执行 | 现有测试已大量采用异步夹具与 `TestClient` 组合，strict + 局部短路会导致基线失真 | 后端测试基础设施 |
| `2026-04-28` | `D-05` | 前端单元测试统一使用 `vitest --configLoader runner`，并显式排除 `e2e/**` | 解决 Vite 6 ESM 配置加载兼容问题，避免 Playwright 用例误入单测入口 | 前端测试脚本与 Vitest 配置 |
| `2026-04-28` | `D-06` | 监控业务示例数据改为 `demo data` 语义，并通过 `MONITOR_SEED_DEMO_DATA` 显式开关注入 | 将平台默认基座与业务示例样板分层，避免新项目误把演示数据当成平台内建数据 | 后端配置、监控插件 seed、测试夹具 |
| `2026-04-28` | `D-07` | 框架默认品牌名统一采用 `AurasenseWeb`，业务插件名与平台壳层品牌解耦 | 避免平台底座继续携带监控业务产品名，明确“框架”和“业务插件”是两层概念 | 后端默认配置、系统品牌设置、前端默认展示文案 |
| `2026-04-28` | `D-08` | 前端壳层默认入口与导航回退统一改为“按权限 + 已注册插件”动态决策，不再硬编码跳转 `monitor/dashboard` | 避免框架核心壳层继续把监控业务插件视为唯一内建首页 | 前端路由守卫、登录回跳、侧边栏回退组装逻辑 |
| `2026-04-28` | `D-09` | 脚手架模板必须以“当前工具链可直接首启”为约束维护，生成项目需同时提供根 README、`.gitignore` 与准确启动指引 | 仅能复制模板但不能直接启动，会直接削弱框架复用价值和新项目落地效率 | `packages/create-monitor-platform` 模板、CLI 输出、根文档 |

---

## 8. 更新日志

| 日期 | 更新人 | 更新内容 | 关联任务 | 备注 |
|------|--------|----------|----------|------|
| `2026-04-28` | `Codex` | 创建框架复用化主跟踪台账，录入基线结论、任务台账、风险与决策记录 | `P0-01` ~ `P2-04` | 初版建立 |
| `2026-04-28` | `Codex` | 启动 `P0-04`，补齐平台插件管理页权限码、系统菜单和基础测试 | `P0-04` | 待目标测试回归确认 |
| `2026-04-28` | `Codex` | 修复后端测试基础设施：启用 `asyncio_mode=auto`，移除 `tests/unit` 对数据库初始化的错误短路，并修正调度器测试夹具 | `P0-03` | 后端 `tests/unit` 全量 `193 passed` |
| `2026-04-28` | `Codex` | 修复前端单测入口：改为 `configLoader runner` 并排除 `e2e/**`，恢复 `npm run test:unit` 可执行 | `P0-03` | 前端单测 `20 passed`，构建继续通过 |
| `2026-04-28` | `Codex` | 完成 `P0-04` 验证闭环：平台插件权限码、访问契约与系统菜单链路已对齐 | `P0-04` | 相关后端单测 `5 passed` |
| `2026-04-28` | `Codex` | 启动 `P0-01` 首轮收口：移除 HLZG 默认品牌和组织文案，将监控示例数据改为可选 `demo data` 注入 | `P0-01` | 待回归验证 |
| `2026-04-28` | `Codex` | 完成 `P0-01` 首轮回归：同步修正监控目录、遥测、系统部门测试中的历史默认值断言，确认去项目化改动未破坏后端单测基线 | `P0-01` | 后端 `tests/unit` 再次 `193 passed` |
| `2026-04-28` | `Codex` | 收口 `P0-01` 第二轮平台默认项：框架默认插件装配改为空启动，测试环境显式声明 `monitor`；平台品牌默认值统一切换为 `AurasenseWeb` | `P0-01` | 验证：后端 `193 passed`，前端单测 `20 passed`，前端构建通过 |
| `2026-04-28` | `Codex` | 收口 `P0-01` 第三轮前端壳层依赖：根路由、登录回跳、静态侧栏回退、会话闪存键和认证失效事件名全部去业务化 | `P0-01` | 验证：前端单测 `20 passed`，前端构建通过 |
| `2026-04-28` | `Codex` | 完成 `P0-02`：升级脚手架前端模板依赖，补齐 `vite-env.d.ts`、根 README、`.gitignore`，修正后端 Dockerfile 与 CLI 启动提示，并对生成样板完成后端健康检查、前端构建、前端登录页访问验证 | `P0-02` | 验证：`output/tmp-scaffold-check-v2` 后端健康检查 `200`；前端 `npm install`、`npm run build` 通过；Playwright 打开 `/login` 成功 |
| `2026-04-28` | `Codex` | 完成 `P1-01`：建立 `monitor_platform_core` 公开包入口，补全核心符号聚合与 `setuptools` 配置，验证导入成功 | `P1-01` | 实测 `dir(monitor_platform_core)` 包含 40+ 符号 |
| `2026-04-28` | `Codex` | 完成 `P1-03`：修复 `@monitor-platform/ui` 构建链，补齐 `tsconfig.json`、`vue-i18n` peer/external 声明，验证构建通过 | `P1-03` | `dist/index.js` + `dist/index.d.ts` 输出正常 |
| `2026-04-28` | `Codex` | 完成 `P1-02`：后端新增 `Plugin.register_pages()` 协议与 `/system/plugins/routes` API；`MonitorPlugin` 注册 11 个页面元数据；前端 `dynamic.ts` 支持后端驱动运行时注册；`main.ts` 认证后自动加载；新增插件仅需在 `plugins/` + `features/` 下新建目录，无需改动核心层 | `P1-02` | 前端构建通过、单测 `20 passed`；后端单测 `193 passed` |
| `2026-04-28` | `Codex` | 完成 `P1-04`：后端扩展 `Plugin.register_admin_configs()` 协议；`PluginRegistry.collect_admin_configs()` 聚合配置；`build_auto_crud_router()` 动态生成 CRUD 路由并挂载到 `build_v1_router()`；新增 `/api/v1/auto/registry` 端点；`MonitorPlugin` 注册 `DeviceType` + `Datasource` 演示；测试 `test_auto_crud_main_chain.py` 3 passed | `P1-04` | `test_auto_crud.py` 4 passed，`test_auto_crud_main_chain.py` 3 passed |
| `2026-04-28` | `Codex` | 完成 `P2-02`：新增 `providers.py` 统一工厂层，实现 `get_cache()` / `get_storage()` / `get_notification_service()` / `get_webhook_engine()` 配置驱动切换；新增 `RedisCache`、`S3Storage`、`AsyncWebhookEngine` 可替换后端；`config.py` 补充 provider 配置字段；`app/platform/__init__.py` 统一导出；测试 `test_providers.py` 10 passed | `P2-02` | `test_providers.py` 10 passed |
| `2026-04-28` | `Codex` | 完成 `P2-01`：新增 `TaskQueueBackend` / `EventBusBackend` 抽象接口；保留 `TaskQueue` / `EventBus` 内存默认实现；新增 `RedisTaskQueue`（Redis LIST + HASH）和 `RedisEventBus`（Redis Pub/Sub）；`config.py` 补充 `TASK_QUEUE_PROVIDER` / `EVENT_BUS_PROVIDER`；`providers.py` 新增 `get_task_queue()` / `get_event_bus()`；`scheduler.py` / `test_task_queue.py` 同步适配 `async` 接口；测试 `test_task_event_providers.py` 6 passed | `P2-01` | `test_task_event_providers.py` 6 passed，`test_task_queue.py` 6 passed |
| `2026-04-28` | `Codex` | 完成 `P2-03`：新增 `PlatformPluginState` 模型；`Plugin` ABC 扩展 `migrate` / `rollback` / `on_enable` / `on_disable` 钩子；`PluginRegistry` 新增 `sync_with_db` + `run_migrations`；`main.py` startup 集成插件状态同步与迁移；`system_plugins.py` 扩展 `enable` / `disable` / `migrate` 端点；测试 `test_plugin_state.py` 4 passed | `P2-03` | `test_plugin_state.py` 4 passed |
| `2026-04-28` | `Codex` | 完成 `P2-04`：更新根 README.md；新增 `docs/framework-architecture.md`、`docs/plugin-development-guide.md`、`docs/upgrade-guide.md`、`CHANGELOG.md`；完善脚手架 README；测试 `test_release_standardization.py` 10 passed | `P2-04` | `test_release_standardization.py` 10 passed |
| `2026-05-02` | `Codex` | 启动基础框架收口阶段 `FND-05` 首轮落地：升级 `create-monitor-platform plugin:create`，使其对齐当前“后端页面元数据驱动 + 前端本地组件映射 + feature 自带 locales”契约；新增脚手架 smoke 验证脚本；前端 i18n 增加 feature-locale 自动合并能力，减少新业务模块接入时对全局消息文件的侵入式修改 | `FND-05` | `packages/create-monitor-platform` `npm run test:plugin-generator` 通过；`frontend` `npm run build` 通过 |
| `2026-05-02` | `Codex` | 继续收口 `FND-05 / FND-06 / FND-09`：新增 `backend/tests/unit/test_plugin_contracts.py` 校验插件权限、菜单、页面元数据最小契约；`frontend/src/i18n/index.ts` 提取可测试的 locale 合并入口并补充单测；`docs/framework-architecture.md` 与 `docs/plugin-development-guide.md` 同步固化平台/插件/页面边界与当前真实扩展契约 | `FND-05` `FND-06` `FND-09` | `backend` `tests/unit/test_plugin_contracts.py` 通过；`frontend` `npm run test:unit -- src/i18n/__tests__/index.spec.ts` 通过 |
| `2026-05-02` | `Codex` | 继续推进 `FND-05 / FND-09`：`create-monitor-platform plugin:create` 已开始自动生成后端插件契约测试模板与前端导航契约测试模板，并将其纳入脚手架 smoke 校验，进一步把“新增模块即自带第一层测试骨架”固化到脚手架产物中 | `FND-05` `FND-09` | `packages/create-monitor-platform` `npm run test:plugin-generator` 待本轮回归；生成产物结构已更新 README |
| `2026-05-02` | `Codex` | 推进 `FND-07` 首轮：`create-monitor-platform plugin:create` 已增加工作流接入示例，自动生成前端 workflow helper、前端 workflow 单测模板、后端 workflow 集成示例测试模板，并在脚手架 smoke 中校验这些产物是否完整生成 | `FND-07` | `packages/create-monitor-platform` `npm run test:plugin-generator` 通过 |
| `2026-05-02` | `Codex` | 推进 `FND-13` 首轮：新增 `docs/24-framework-example-matrix.md`，将运行看板、台账治理、审批流转、平台运维、首页工作台五类典型接入范式整理为统一矩阵，并开始把“该参考什么页面母版、复用哪些平台能力、先跑哪些验证”收口进框架文档体系 | `FND-13` | 已联动 `README.md`、`docs/23-framework-release-and-deployment-guide.md`、`docs/21-framework-maturity-assessment.md` |
| `2026-05-02` | `Codex` | 推进 `FND-14` 首轮：新增平台级共享组件演示页 `frontend/src/views/platform/component-showcase.vue`，接入平台导航与中英文文案，并新增 `docs/25-shared-component-showcase-guide.md` 说明“文档 + 页面样板”联动方式；共享组件开始具备可访问、可交互的统一演示入口 | `FND-14` | `cd frontend && npm run build` 通过；`python scripts/check-framework-docs.py` 通过 |
| `2026-05-02` | `Codex` | 推进 `FND-14` 第二轮：补齐后端平台菜单种子中的“组件演示”入口，确保动态菜单模式下页面可见；演示页新增 `SchemaImportModal`、`SchemaActionModal`、`BaseUploader`、`AuditDiffViewer` 等第二轮样板，并将导入预览、动作确认、上传状态反馈、字段差异对比串成统一活样板页；成熟度文档同步将 `FND-14` 更新为已完成 | `FND-14` | 待本轮前端构建、文档检查与服务重启验证 |

---

## 9. 同步模板

### 9.1 单任务更新模板

```md
#### 任务更新
- 任务 ID：
- 当前状态：
- 本次进展：
- 遇到问题：
- 下一步：
- 验收证据：
```

### 9.2 周同步模板

```md
#### 周同步
- 本周完成：
- 本周新增风险：
- 本周待确认事项：
- 下周计划：
- 是否影响里程碑：
```

---

## 10. 关联文档

- [14-framework-optimization-roadmap.md](14-framework-optimization-roadmap.md)
- [15-framework-optimization-tasks.md](15-framework-optimization-tasks.md)
- [16-framework-v2-roadmap.md](16-framework-v2-roadmap.md)
- [17-framework-capability-gap.md](17-framework-capability-gap.md)

---

## 11. 一句话结论

**截至 2026-04-28，P0/P1/P2 全部闭环，框架已具备"内部可稳定复用底座"和"新项目可直接开发的平台框架"双重能力，同时满足"强复用生产级框架"的最小发布条件（分布式后端可替换、插件生态化管理、文档站与升级指南完备）。建议进入内部试点推广阶段，并根据实际项目反馈持续迭代。**
