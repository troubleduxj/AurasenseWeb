# AurasenseWeb

可复用的设备监控平台框架（微内核 + Plugin 架构），支持多项目快速克隆与业务扩展。

> **框架定位**：内部可复用底座，支持同类新项目在数小时内启动，无需从零搭建后端/前端基础设施。

## 项目结构

```
├── backend/                  # FastAPI + SQLAlchemy 2.0 后端
│   ├── app/
│   │   ├── platform/         # 平台核心能力（事件总线、任务队列、缓存、存储等）
│   │   ├── api/v1/           # REST API 路由
│   │   ├── models/           # SQLAlchemy 数据模型
│   │   ├── schemas/          # Pydantic 序列化模式
│   │   ├── services/         # 业务服务层
│   │   ├── core/             # 配置、安全、中间件、异常处理
│   │   └── plugins/          # Plugin 目录（monitor 等）
│   ├── monitor_platform_core/# 公开包入口（pip install monitor-platform-core）
│   └── tests/                # 单元测试 + 集成测试
├── frontend/                 # Vue 3 + TypeScript + Vite 前端
│   ├── src/
│   │   ├── components/common/# Schema 驱动通用组件
│   │   ├── views/system/     # 系统管理页面
│   │   ├── views/monitor/    # 监控业务页面
│   │   ├── api/              # API 请求封装
│   │   └── features/         # 业务特性模块（插件化）
│   └── e2e/                  # Playwright 端到端测试
├── docs/                     # 架构文档与路线图
├── packages/                 # 平台工具包
│   ├── create-monitor-platform/  # 项目脚手架 CLI
│   └── ui/                   # 通用 UI 组件库（@monitor-platform/ui）
└── backup/legacy-system/     # 旧系统快照
```

## 核心能力

### 后端平台能力（B-CAP）

| 能力 | 模块 | 说明 |
|------|------|------|
| 事件总线 | `app/platform/events.py` | Plugin 间异步 pub/sub，支持内存或 **Redis Pub/Sub** 分布式 |
| 任务队列 | `app/platform/tasks.py` | 异步任务队列，支持内存或 **Redis LIST + HASH** 分布式 |
| 文件存储 | `app/platform/storage.py` | StorageBackend 抽象，本地/S3/Minio **配置驱动切换** |
| 缓存层 | `app/platform/cache.py` | CacheBackend 抽象，内存/Redis **配置驱动切换** |
| 数据权限 | `app/platform/data_permission.py` | 行级 + 字段级数据权限引擎 |
| 导入导出 | `app/platform/import_export.py` | Excel/CSV 通用导入导出引擎 |
| 通知中心 | `app/platform/notifications.py` | 多通道通知（站内信/邮件/短信/Webhook）**配置驱动切换** |
| Webhook | `app/platform/webhooks.py` | HMAC-SHA256 签名 + 指数退避重试，支持 **同步/异步队列** 切换 |
| API Key | `app/platform/api_keys.py` | 密钥生成、哈希存储、权限范围、限流 |
| 审计日志 | `app/platform/audit.py` | 变更 Diff + 软回放引擎 |
| 调度器 | `app/platform/scheduler.py` | APScheduler + 数据库持久化 |
| 工作流 | `app/platform/workflow.py` | 有限状态机引擎 |
| 插件生态 | `app/platform/plugin_registry.py` | 自动发现、拓扑排序、**启停管理、数据迁移** |
| 自动 CRUD | `app/platform/admin/auto_crud.py` | 基于 AdminConfig 自动生成 CRUD 路由 |

### 前端平台组件（F-CAP）

| 组件 | 路径 | 说明 |
|------|------|------|
| BaseUploader | `components/common/BaseUploader.vue` | 拖拽上传、文件列表、进度条 |
| NotificationBell | `components/common/NotificationBell.vue` | 消息铃铛、未读角标、下拉列表 |
| SchemaImportModal | `components/common/SchemaImportModal.vue` | 导入弹窗（上传→预览→校验→确认） |
| AuditDiffViewer | `components/common/AuditDiffViewer.vue` | 审计变更红绿对比 |
| 任务中心页 | `views/system/task/index.vue` | 任务状态、进度、详情、取消 |
| API Key 页 | `views/system/api-key/index.vue` | 密钥生成、吊销、权限范围管理 |

### 系统管理页面

- 部门管理 `/system/dept`
- 用户管理 `/system/user`
- 角色管理 `/system/role`
- 权限管理 `/system/permission`
- 菜单管理 `/system/menu`
- 数据字典 `/system/dict`
- 系统配置 `/system/config`
- 会话管理 `/system/session`
- 审计日志 `/system/audit-log`
- 任务中心 `/system/task`
- API Key 管理 `/system/api-key`
- **插件管理 `/platform/plugin`**（查看、启用/禁用、迁移）

## 快速启动

### 环境要求

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+（可选，用于分布式后端）

### 首次初始化

1. 创建 PostgreSQL 数据库（默认名称 `device_monitor`）
2. 复制环境变量模板：
   ```bash
   cp backend/.env.example backend/.env
   # 编辑 backend/.env，填写数据库连接信息
   ```
3. 运行数据库迁移：
   ```bash
   cd backend
   uv run alembic upgrade head
   ```

### 后端

推荐使用 [`uv`](https://github.com/astral-sh/uv) 运行：

```bash
cd backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

或使用传统 pip 安装后启动：

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

后端启动后会自动：
- 初始化系统基础数据（菜单、角色、配置项等）
- 同步并运行已启用插件的迁移脚本
- 加载调度器任务

当前启动链路已按阶段拆分：

- `system_bootstrap`
- `plugin_sync`
- `plugin_migrations`
- `plugin_seed`
- `plugin_startup`
- `scheduler_startup`

并且每个阶段都会根据对应环境变量解析“启用 / 跳过”状态，便于在开发、测试、生产环境下获得一致且可审计的生命周期行为。

默认访问地址：
- API 根路径：[`http://localhost:8000/api/v1`](http://localhost:8000/api/v1)
- Swagger UI：[`http://localhost:8000/docs`](http://localhost:8000/docs)

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 [`http://localhost:3100`](http://localhost:3100)。开发模式下 API 请求通过 Vite 代理到 [`http://localhost:8000`](http://localhost:8000)，代理规则已配置在 [`frontend/vite.config.mjs`](frontend/vite.config.mjs) 中。

### 启动顺序

1. 先启动后端服务（端口 8000）
2. 再启动前端开发服务器（端口 3100）
3. 浏览器访问 [`http://localhost:3100`](http://localhost:3100)

默认管理员账号：`admin` / `admin123`

### 关键环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `POSTGRES_HOST` / `POSTGRES_PORT` / `POSTGRES_DB` / `POSTGRES_USER` / `POSTGRES_PASSWORD` | 数据库连接 | `127.0.0.1:5432/device_monitor` |
| `POSTGRES_SCHEMA` | PostgreSQL schema | `public` |
| `PLUGINS` | 启用的插件，逗号分隔 | `monitor` |
| `MONITOR_SEED_DEMO_DATA` | 是否生成监控示例数据 | `false` |
| `CORS_ORIGINS` | 允许跨域来源，逗号分隔 | `http://localhost:5173` |
| `CORS_ALLOW_CREDENTIALS` / `CORS_ALLOW_METHODS` / `CORS_ALLOW_HEADERS` | CORS 细粒度控制 | 见 `backend/app/core/config.py` |
| `RATE_LIMIT_DEFAULT` / `RATE_LIMIT_AUTH` | 通用限流 / 登录限流 | `100/minute` / `5/minute` |
| `CACHE_PROVIDER` | 缓存后端：`memory` / `redis` | `memory` |
| `CACHE_REDIS_URL` | Redis 缓存连接串 | 继承 `REDIS_URL` 语义 |
| `STORAGE_PROVIDER` | 存储后端：`local` / `s3` | `local` |
| `STORAGE_LOCAL_DIR` / `STORAGE_LOCAL_URL` | 本地存储目录与访问路径 | `uploads` / `/uploads` |
| `STORAGE_S3_ENDPOINT` / `STORAGE_S3_BUCKET` / `STORAGE_S3_ACCESS_KEY` / `STORAGE_S3_SECRET_KEY` / `STORAGE_S3_REGION` / `STORAGE_S3_PUBLIC_URL` | S3 / Minio 存储配置 | 见 `backend/app/core/config.py` |
| `TASK_QUEUE_PROVIDER` | 任务队列后端：`memory` / `redis` | `memory` |
| `TASK_QUEUE_REDIS_URL` | Redis 任务队列连接串 | 可选 |
| `EVENT_BUS_PROVIDER` | 事件总线后端：`memory` / `redis` | `memory` |
| `EVENT_BUS_REDIS_URL` | Redis 事件总线连接串 | 可选 |
| `WEBHOOK_DELIVERY_MODE` | Webhook 投递：`sync` / `async` | `sync` |
| `NOTIFICATION_CHANNELS` | 通知通道：`in_app,email,sms,webhook` | `in_app` |
| `DISABLE_SYSTEM_BOOTSTRAP` | 跳过系统基础数据引导 | `false` |
| `DISABLE_PLUGIN_SYNC` / `DISABLE_PLUGIN_MIGRATIONS` / `DISABLE_PLUGIN_SEED` / `DISABLE_PLUGIN_STARTUP` | 分阶段关闭插件同步、迁移、种子、启动 | `false` |
| `DISABLE_SCHEDULER` | 禁用调度器启动与同步 | `false` |
| `AUTH_SECRET_KEY` / `AUTH_ACCESS_TOKEN_EXPIRE_MINUTES` / `AUTH_PASSWORD_ITERATIONS` | 认证密钥、令牌时长、密码哈希轮次 | 见 `backend/app/core/config.py` |
| `BOOTSTRAP_ADMIN_USERNAME` / `BOOTSTRAP_ADMIN_PASSWORD` / `BOOTSTRAP_ADMIN_DISPLAY_NAME` | 初始管理员账户配置 | `admin` / `Admin123!` / `System Administrator` |

更完整的发布、部署与接入矩阵请参考：

- `docs/23-framework-release-and-deployment-guide.md`
- `docs/24-framework-example-matrix.md`
- `docs/upgrade-guide.md`

## 测试

```bash
# 后端单元测试
cd backend
pytest tests/unit/ -q

# 后端集成测试
pytest tests/integration/ -q

# 前端构建验证
cd frontend
npm run build

# 前端单元测试
npm run test:unit

# 端到端测试
npx playwright test

# 框架壳层冒烟（Chromium）
npm run test:e2e:smoke

# 仓库级框架回归入口（PowerShell）
cd ..
powershell -ExecutionPolicy Bypass -File scripts/run-framework-regression.ps1

# 仓库级框架回归入口（跨平台）
node scripts/run-framework-regression.mjs

# 关键框架文档门禁
python scripts/check-framework-docs.py
```

默认 Playwright 仅启用 Chromium 项目；如果本机已安装 Firefox 浏览器运行时，可通过 `PLAYWRIGHT_INCLUDE_FIREFOX=true npx playwright test` 额外启用 Firefox 回归。

如果只想跳过某一段回归，可使用：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run-framework-regression.ps1 -SkipFrontendBuild
powershell -ExecutionPolicy Bypass -File scripts/run-framework-regression.ps1 -SkipScaffold
```

```bash
node scripts/run-framework-regression.mjs --skip-frontend-build
node scripts/run-framework-regression.mjs --skip-scaffold
```

## 插件开发

使用 CLI 脚手架快速创建插件：

```bash
npx create-monitor-platform plugin:create my-plugin
```

Plugin 需继承 `app.platform.plugin.Plugin`，实现 `register_routes`、`register_models`、`register_permissions`、`register_menus` 等方法。详见 [docs/plugin-development-guide.md](docs/plugin-development-guide.md)。

## 包化消费

框架核心已发布为 `monitor-platform-core` Python 包：

```python
from monitor_platform_core import create_app, Plugin, settings
```

UI 组件库发布为 `@monitor-platform/ui`：

```bash
npm install @monitor-platform/ui
```

## 文档

- `docs/00-rebuild-overview.md` — 重建总览
- `docs/01-architecture-plan.md` — 架构规划
- `docs/framework-architecture.md` — 框架架构总览（能力分层、扩展点、数据流）
- `docs/plugin-development-guide.md` — 插件开发指南
- `docs/upgrade-guide.md` — 升级指南与兼容策略
- `docs/17-framework-capability-gap.md` — 框架能力缺口分析与完成状态
- `docs/18-framework-reuse-tracking.md` — 框架复用化主跟踪台账
- `docs/21-framework-maturity-assessment.md` — 当前框架成熟度评估与收口任务清单
- `docs/23-framework-release-and-deployment-guide.md` — 发布、部署与新项目接入检查表
- `docs/24-framework-example-matrix.md` — 框架级示例接入矩阵
- `docs/25-shared-component-showcase-guide.md` — 共享组件可视化演示页说明

## 许可证

MIT
