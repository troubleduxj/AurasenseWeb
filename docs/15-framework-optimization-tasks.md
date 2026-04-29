# 框架优化可执行任务清单

> 本文档将路线图分解为可独立执行的具体任务，每项任务包含：目标文件、技术要点、预估工时、验收标准、依赖项。

---

## 任务总览

| 任务编号 | 任务名称 | 优先级 | 预估工时 | 所属 Phase | 状态 |
|----------|----------|--------|----------|------------|------|
| B-01 | 创建平台级异常体系 | P0 | 4h | Phase 1 | ✅ 已完成 |
| B-02 | 注册全局异常处理器 | P0 | 3h | Phase 1 | ✅ 已完成 |
| B-03 | 统一 API 响应包装格式 | P0 | 6h | Phase 1 | ✅ 已完成 |
| B-04 | 移除 Endpoint 重复异常处理 | P0 | 8h | Phase 1 | ✅ 已完成 |
| B-05 | 请求日志中间件 | P1 | 4h | Phase 1 | ✅ 已完成 |
| B-06 | 速率限制中间件 | P1 | 4h | Phase 1 | ✅ 已完成 |
| B-07 | 请求 ID 与链路追踪 | P1 | 3h | Phase 1 | ✅ 已完成 |
| B-08 | 结构化日志配置 | P1 | 3h | Phase 1 | ✅ 已完成 |
| B-09 | CORS 配置集中化 | P2 | 1h | Phase 1 | ✅ 已完成 |
| B-10 | 异常处理器单元测试 | P1 | 4h | Phase 1 | ✅ 已完成 |
| F-01 | 封装 httpClient（fetch 增强） | P0 | 6h | Phase 1 | ✅ 已完成 |
| F-02 | 统一错误处理与状态码映射 | P1 | 3h | Phase 1 | ✅ 已完成 |
| F-03 | 前端网络层单元测试 | P2 | 4h | Phase 1 | ✅ 已完成 |
| B-11 | 后端目录重构（platform/plugins） | P0 | 8h | Phase 2 | ✅ 已完成 |
| B-12 | 定义 Plugin 协议接口 | P0 | 4h | Phase 2 | ✅ 已完成 |
| B-13 | 实现插件扫描与挂载机制 | P0 | 6h | Phase 2 | ✅ 已完成 |
| B-14 | 迁移 monitor 业务到 plugins/monitor/ | P0 | 12h | Phase 2 | ✅ 已完成 |
| F-04 | 前端路由动态注册机制 | P0 | 6h | Phase 2 | ✅ 已完成 |
| F-05 | 权限码运行时获取 | P1 | 4h | Phase 2 | ✅ 已完成 |
| F-06 | 菜单配置动态化 | P1 | 4h | Phase 2 | ✅ 已完成 |
| B-15 | Admin 注册装饰器 | P1 | 8h | Phase 3 | ✅ 已完成 |
| B-16 | 自动 CRUD Endpoint 生成 | P1 | 10h | Phase 3 | ✅ 已完成 |
| B-17 | 插件权限码自动注册 | P2 | 4h | Phase 3 | ✅ 已完成 |
| F-07 | CRUD 页面 CLI 生成器 | P1 | 12h | Phase 3 | ✅ 已完成 |
| F-08 | Schema 模板库 | P2 | 6h | Phase 3 | ✅ 已完成 |
| B-18 | Dockerfile + docker-compose | P1 | 6h | Phase 4 | ✅ 已完成 |
| B-19 | GitHub Actions CI/CD | P1 | 8h | Phase 4 | ✅ 已完成 |
| B-20 | Prometheus 指标中间件 | P2 | 4h | Phase 4 | ✅ 已完成 |
| B-21 | 健康检查扩展 | P2 | 2h | Phase 4 | ✅ 已完成 |
| F-09 | Storybook 组件文档 | P2 | 8h | Phase 4 | ✅ 已完成 |
| F-10 | Playwright E2E 测试补齐 | P2 | 8h | Phase 4 | ✅ 已完成 |

---

## Phase 1：基础健壮性加固

### B-01 创建平台级异常体系

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/exceptions.py` |
| **技术要点** | 定义 `PlatformError(Exception)` 基类，子类：`NotFoundError`、`ConflictError`、`ValidationError`、`UnauthorizedError`、`ForbiddenError`。每个异常携带 `code`（机器可读）、`message`（用户可读）、`detail`（调试信息）。 |
| **预估工时** | 4h |
| **验收标准** | ① 所有异常继承自 `PlatformError`；② 异常可序列化为 `{code, message, detail}`；③ 与现有 `SystemNotFoundError`/`MonitorConflictError` 兼容或替换。 |
| **依赖项** | 无 |

### B-02 注册全局异常处理器

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/main.py`、`backend/app/core/handlers.py` |
| **技术要点** | 在 `create_app()` 中注册 `@app.exception_handler(PlatformError)`、`@app.exception_handler(RequestValidationError)`、`@app.exception_handler(Exception)`。统一返回 HTTP 状态码映射。 |
| **预估工时** | 3h |
| **验收标准** | ① 任意 `PlatformError` 返回结构化 JSON；② `RequestValidationError` 返回字段级错误信息；③ 未预期异常返回 500 且不暴露堆栈（debug 模式除外）。 |
| **依赖项** | B-01 |

### B-03 统一 API 响应包装格式

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/response.py`、所有 API Endpoint |
| **技术要点** | 创建 `ApiResponse[T]` 泛型模型：`{success: bool, code: str, message: str, data: T | None}`。成功响应 code="ok"，错误响应 code 为异常类型标识。提供 `success_response(data)` 和 `error_response(code, message)` 辅助函数。 |
| **预估工时** | 6h |
| **验收标准** | ① 所有 API 返回 `ApiResponse` 包装；② OpenAPI 文档正确显示响应 Schema；③ 前端适配新格式。 |
| **依赖项** | B-02 |

### B-04 移除 Endpoint 重复异常处理

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/api/v1/*.py` |
| **技术要点** | 删除所有 Endpoint 中的 `try/except SystemConflictError/SystemNotFoundError` 块，让异常冒泡至全局处理器。保留特定业务逻辑（如 `IntegrityError` 回滚）。 |
| **预估工时** | 8h |
| **验收标准** | ① `grep -r "except System" app/api/v1/` 返回空；② 所有错误场景单元测试通过。 |
| **依赖项** | B-02、B-03 |

### B-05 请求日志中间件

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/middleware.py` |
| **技术要点** | 实现 ASGI 中间件，记录：`timestamp`、`request_id`、`method`、`path`、`query`、`status_code`、`duration_ms`、`client_ip`、`user_agent`。使用 `structlog` 或标准 `logging` 输出 JSON 格式。 |
| **预估工时** | 4h |
| **验收标准** | ① 每条请求生成一条日志；② 包含 request_id；③ 错误请求（>=400）自动提升日志级别为 WARNING。 |
| **依赖项** | B-07 |

### B-06 速率限制中间件

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/middleware.py`、`backend/app/core/rate_limit.py` |
| **技术要点** | 基于 Redis 的滑动窗口限流。配置：`RATE_LIMIT_DEFAULT=100/minute`，`RATE_LIMIT_AUTH=5/minute`。超限返回 429 + `Retry-After` 头。白名单路径（/health）排除。 |
| **预估工时** | 4h |
| **验收标准** | ① 连续请求 6 次 /api/v1/auth/login 第 6 次返回 429；② 白名单路径不受限。 |
| **依赖项** | 无 |

### B-07 请求 ID 与链路追踪

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/middleware.py`、`backend/app/core/logging.py` |
| **技术要点** | 中间件生成 UUID 作为 `X-Request-ID`，注入 response header 和 logging context。后端调用下游服务时透传。 |
| **预估工时** | 3h |
| **验收标准** | ① 每次请求响应头包含 X-Request-ID；② 同一条请求的所有日志携带相同 request_id。 |
| **依赖项** | 无 |

### B-08 结构化日志配置

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/logging.py` |
| **技术要点** | 引入 `structlog` 或配置标准 logging 为 JSON 格式。按环境输出：dev=控制台彩色，prod=JSON。包含字段：`timestamp`、`level`、`logger`、`message`、`request_id`。 |
| **预估工时** | 3h |
| **验收标准** | ① 生产环境日志为单行 JSON；② 支持日志轮转（按天/大小）。 |
| **依赖项** | B-07 |

### B-09 CORS 配置集中化

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/config.py`、`backend/app/main.py` |
| **技术要点** | 将 CORS origins 从硬编码改为 `settings.cors_origins`（逗号分隔字符串）。生产环境禁止 `*`。 |
| **预估工时** | 1h |
| **验收标准** | ① CORS 配置通过环境变量注入；② 生产环境拒绝未配置 origin。 |
| **依赖项** | 无 |

### B-10 异常处理器单元测试

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/tests/unit/test_exceptions.py`、`backend/tests/unit/test_middleware.py` |
| **技术要点** | 测试各种异常类型的序列化和状态码。测试中间件的请求日志和 request_id 注入。 |
| **预估工时** | 4h |
| **验收标准** | ① 所有异常场景覆盖；② 中间件测试覆盖正常/异常请求。 |
| **依赖项** | B-01~B-08 |

### F-01 封装 httpClient（fetch 增强）

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/api/httpClient.ts`（新建）、`frontend/src/api/http.ts`（重构） |
| **技术要点** | 封装类 `HttpClient`：① `request<T>(method, url, options)` 基础方法；② 默认 timeout=10s；③ 指数退避重试（delay=1s, 2s, 4s），仅对 5xx/网络错误重试；④ 支持 AbortController 取消；⑤ 拦截器链（request/response/error）。 |
| **预估工时** | 6h |
| **验收标准** | ① 所有现有 API 调用迁移至 httpClient；② 模拟 503 响应，验证重试 3 次后抛错；③ 超时测试验证 AbortError。 |
| **依赖项** | 无 |

### F-02 统一错误处理与状态码映射

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/api/errorHandler.ts`（新建） |
| **技术要点** | 映射后端错误 code 到前端行为：`auth_invalid` → 触发登出跳转；`session_revoked` → 提示会话已过期；`rate_limited` → 显示倒计时；`not_found` → 路由至 404 页面。 |
| **预估工时** | 3h |
| **验收标准** | ① 每种错误码有对应的用户提示；② 不重复弹窗。 |
| **依赖项** | F-01、B-03 |

### F-03 前端网络层单元测试

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/api/__tests__/httpClient.spec.ts` |
| **技术要点** | 使用 MSW（Mock Service Worker）模拟 API 响应。测试：正常请求、超时、重试、取消、401 处理。 |
| **预估工时** | 4h |
| **验收标准** | ① 测试覆盖率 ≥80%；② CI 中自动运行。 |
| **依赖项** | F-01 |

---

## Phase 2：平台/业务解耦

### B-11 后端目录重构（platform/plugins）

| 属性 | 内容 |
|------|------|
| **目标文件** | 整个 `backend/app/` 目录 |
| **技术要点** | ① 创建 `app/platform/` 移入 core/system/api；② 创建 `app/plugins/` 目录；③ 更新所有 import 路径；④ 确保 `pytest` 和 `alembic` 配置同步更新。 |
| **预估工时** | 8h |
| **验收标准** | ① `pytest` 全部通过；② `alembic upgrade head` 正常；③ 无循环导入。 |
| **依赖项** | Phase 1 完成 |

### B-12 定义 Plugin 协议接口

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/plugin.py` |
| **技术要点** | 定义抽象基类 `Plugin`，方法：`register_routes(router)`、`register_models()`、`register_permissions() → list[str]`、`register_menus() → list[dict]`。属性：`name: str`、`version: str`、`dependencies: list[str]`。 |
| **预估工时** | 4h |
| **验收标准** | ① 接口有类型注解和文档字符串；② 提供示例实现。 |
| **依赖项** | B-11 |

### B-13 实现插件扫描与挂载机制

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/plugin_registry.py`、`backend/app/main.py` |
| **技术要点** | ① 启动时读取 `settings.plugins` 列表；② 动态 import `plugins.{name}`；③ 校验 Plugin 接口；④ 按依赖拓扑排序；⑤ 依次调用 register_* 方法。 |
| **预估工时** | 6h |
| **验收标准** | ① 配置 `PLUGINS=["monitor"]` 正常加载；② 配置 `PLUGINS=[]` 仅加载平台核心；③ 缺失依赖插件时启动失败并提示。 |
| **依赖项** | B-12 |

### B-14 迁移 monitor 业务到 plugins/monitor/

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/plugins/monitor/`（新建） |
| **技术要点** | 将 `api/monitor/`、`models/monitor/`、`services/monitor/`、`repositories/monitor/` 整体迁移。创建 `MonitorPlugin` 实现 Plugin 接口。更新 alembic 的 model 扫描路径。 |
| **预估工时** | 12h |
| **验收标准** | ① monitor 所有 API 测试通过；② 平台核心无 monitor import；③ 插件卸载后平台正常启动。 |
| **依赖项** | B-11、B-13 |

### F-04 前端路由动态注册机制

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/router/index.ts`、`frontend/src/router/pluginLoader.ts`（新建） |
| **技术要点** | ① 路由不再静态 import monitor/system 模块；② 启动时调用 `/api/v1/platform/plugins` 获取激活插件列表；③ 根据插件名称动态 import(`./modules/${pluginName}.ts`)；④ 404 fallback 处理。 |
| **预估工时** | 6h |
| **验收标准** | ① 后端未启用 monitor 插件时，前端不显示监控菜单和路由；② 动态加载失败时显示友好错误页面。 |
| **依赖项** | B-13 |

### F-05 权限码运行时获取

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/features/system/access.ts`、`frontend/src/store/access.ts` |
| **技术要点** | ① 后端新增 `/api/v1/platform/permissions` 返回当前用户所有权限码；② 前端 `accessStore` 从运行时获取替代硬编码列表；③ `hasPermission` 逻辑不变。 |
| **预估工时** | 4h |
| **验收标准** | ① 前端 `features/system/access.ts` 中无硬编码权限码；② 权限变更后刷新即生效。 |
| **依赖项** | F-04 |

### F-06 菜单配置动态化

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/features/system/navigation.ts`、`frontend/src/layouts/AppLayout.vue` |
| **技术要点** | ① 后端 `/api/v1/platform/menus` 返回菜单树（含插件贡献的菜单）；② 前端菜单渲染改为动态获取；③ 保留本地缓存，登录时刷新。 |
| **预估工时** | 4h |
| **验收标准** | ① 新增插件的菜单自动出现在侧边栏；② 菜单排序和可见性由后端控制。 |
| **依赖项** | F-04 |

---

## Phase 3：框架抽象与代码生成

> Phase 2 已于 2026-04-23 完成（B-11~B-14、F-04~F-06）。

### B-15 Admin 注册装饰器

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/admin/registry.py` |
| **技术要点** | 实现 `@register_admin(model=..., list_fields=..., filter_fields=..., permissions=...)`。装饰器收集元数据到 `AdminRegistry`。支持自定义 `AdminConfig` 覆盖默认行为。 |
| **预估工时** | 8h |
| **验收标准** | ① 装饰器可正确注册到 Registry；② 支持继承覆盖；③ 元数据可序列化。 |
| **依赖项** | Phase 2 完成 |

### B-16 自动 CRUD Endpoint 生成

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/admin/auto_api.py` |
| **技术要点** | 遍历 `AdminRegistry`，为每个注册项自动生成：`GET /`（列表）、`GET /{id}`（详情）、`POST /`（创建）、`PUT /{id}`（更新）、`DELETE /{id}`（删除）。自动生成 Pydantic Schema（基于 SQLAlchemy Model）。 |
| **预估工时** | 10h |
| **验收标准** | ① 为一个 Model 添加 `@register_admin` 后自动获得 5 个 Endpoint；② OpenAPI 文档自动生成；③ 权限校验自动挂载。 |
| **依赖项** | B-15 |

### B-17 插件权限码自动注册

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/admin/registry.py` |
| **技术要点** | Admin 注册时自动推导权限码（`{domain}:{model}:view/create/update/delete`），写入数据库权限表（若不存在）。支持自定义权限码覆盖。 |
| **预估工时** | 4h |
| **验收标准** | ① 新 Model 注册后权限码自动可用；② 超级用户默认拥有所有权限。 |
| **依赖项** | B-16 |

### F-07 CRUD 页面 CLI 生成器

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/scripts/generate-crud.ts`、`frontend/package.json` |
| **技术要点** | Node.js CLI 脚本，参数：`--model`、`--api-path`、`--fields`、`--output`。生成：Vue 页面、API 文件、Schema 配置、路由配置、权限声明。使用模板引擎（Handlebars 或字符串替换）。 |
| **预估工时** | 12h |
| **验收标准** | ① `npm run generate:crud -- --model=Demo` 生成完整可编译页面；② 生成代码通过 TypeScript 检查；③ 模板可自定义覆盖。 |
| **依赖项** | Phase 2 完成 |

### F-08 Schema 模板库

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/components/common/schemaTemplates/` |
| **技术要点** | 预置常用 Schema 模板：`userFormSchema`、`roleFormSchema`、`statusFilterSchema`。CLI 生成器可引用模板减少重复配置。 |
| **预估工时** | 6h |
| **验收标准** | ① 至少 5 个常用模板；② 模板文档说明字段含义。 |
| **依赖项** | F-07 |

---

## Phase 4：运维与工程化

### B-18 Dockerfile + docker-compose

| 属性 | 内容 |
|------|------|
| **目标文件** | `Dockerfile`、`docker-compose.yml`、`.dockerignore` |
| **技术要点** | 后端多阶段构建（Python slim）；前端构建产物由 Nginx alpine 托管；docker-compose 编排 PostgreSQL + Redis + Backend + Nginx；环境变量通过 `.env` 注入。 |
| **预估工时** | 6h |
| **验收标准** | ① `docker-compose up` 一键启动；② 前端静态资源正确代理；③ 数据库自动初始化。 |
| **依赖项** | Phase 2 完成 |

### B-19 GitHub Actions CI/CD

| 属性 | 内容 |
|------|------|
| **目标文件** | `.github/workflows/ci.yml`、`.github/workflows/cd.yml` |
| **技术要点** | CI：lint（ruff + tsc）→ type-check → unit-test → build。CD：merge 触发镜像构建推送；tag 触发部署。缓存 pip/node_modules。 |
| **预估工时** | 8h |
| **验收标准** | ① PR 创建自动运行 CI；② CI 失败阻断合并；③ 镜像推送到 GitHub Packages 或私有仓库。 |
| **依赖项** | B-18 |

### B-20 Prometheus 指标中间件

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/core/metrics.py` |
| **技术要点** | 暴露 `/metrics` endpoint。收集：请求总数（按 path/method/status）、请求延迟直方图、活跃数据库连接数。使用 `prometheus-client` 库。 |
| **预估工时** | 4h |
| **验收标准** | ① `/metrics` 返回 Prometheus 格式；② Grafana 可正确解析。 |
| **依赖项** | 无 |

### B-21 健康检查扩展

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/api/v1/health.py` |
| **技术要点** | `/health` 检查数据库连通性（简单 `SELECT 1`）和 Redis 连通性。返回 `{status, checks: {database: ok|fail, redis: ok|fail}}`。 |
| **预估工时** | 2h |
| **验收标准** | ① 数据库断开时返回 503；② Kubernetes / Docker healthcheck 可用。 |
| **依赖项** | 无 |

### F-09 Storybook 组件文档

| 属性 | 内容 |
|------|------|
| **目标文件** | `.storybook/`、`src/components/**/*.stories.ts` |
| **技术要点** | 初始化 Storybook（Vite + Vue 3）。为所有 Base 组件编写 Stories：展示各 props 状态和交互。配置自动文档生成。 |
| **预估工时** | 8h |
| **验收标准** | ① `npm run storybook` 正常启动；② 所有 Base 组件有 Stories；③ 文档自动部署到 GitHub Pages。 |
| **依赖项** | 无 |

### F-10 Playwright E2E 测试补齐

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/e2e/` |
| **技术要点** | 补充核心流程 E2E 测试：登录 → 访问仪表板 → CRUD 操作 → 登出。使用已有的 Playwright 基础设施。测试数据通过 API 初始化。 |
| **预估工时** | 8h |
| **验收标准** | ① 覆盖登录/登出、用户 CRUD、设备查看；② CI 中运行；③ 失败自动截图。 |
| **依赖项** | B-18 |

---

## 附录 A：工时汇总

| Phase | 后端工时 | 前端工时 | 合计 |
|-------|----------|----------|------|
| Phase 1 | 34h | 13h | **47h** |
| Phase 2 | 30h | 14h | **44h** |
| Phase 3 | 22h | 18h | **40h** |
| Phase 4 | 20h | 16h | **36h** |
| **总计** | **106h** | **61h** | **167h ≈ 42 工作日** |

> 按 1 人全职（每天 4h 有效编码），约 **10-11 周** 完成全部 4 个 Phase。建议分 2 人并行（后端+前端），缩短至 **5-6 周**。

## 附录 B：优先级说明

- **P0**：阻塞后续任务，必须首先完成
- **P1**：显著提升质量，建议当前 Phase 完成
- **P2**：锦上添花，可延后或按需实现

## 附录 C：依赖关系图

```
B-01 异常基类
  → B-02 全局处理器
    → B-03 统一响应格式
      → B-04 移除重复异常处理
        → B-10 异常测试

B-07 RequestID
  → B-05 请求日志
  → B-08 结构化日志

Phase 1 完成
  → B-11 目录重构
    → B-12 Plugin 接口
      → B-13 插件扫描
        → B-14 迁移 monitor
          → F-04 动态路由
            → F-05 动态权限
            → F-06 动态菜单

Phase 2 完成
  → B-15 Admin 注册器
    → B-16 自动 CRUD API
    → B-17 自动权限注册
    → F-07 CLI 生成器
      → F-08 Schema 模板

Phase 3 完成
  → B-18 Docker
    → B-19 CI/CD
    → F-10 E2E 测试
```

---

## Phase 5：框架核心剥离与业务 Plugin 化（V2 高优先级）

### V2 任务总览

| 任务编号 | 任务名称 | 优先级 | 预估工时 | 所属 Phase | 状态 |
|----------|----------|--------|----------|------------|------|
| B-V2-01 | 创建 platform-core 仓库 | P0 | 2d | Phase 5 | [ ] 未开始 |
| B-V2-02 | 清理平台核心中的业务硬编码 | P0 | 1d | Phase 5 | ✅ 已完成 |
| B-V2-03 | 提供平台默认页面设置 | P0 | 0.5d | Phase 5 | ✅ 已完成 |
| B-V2-04 | platform-core PyPI 包 | P1 | 1d | Phase 5 | [ ] 未开始 |
| B-V2-05 | device-monitor-plugin 独立仓库 | P0 | 2d | Phase 5 | [ ] 未开始 |
| B-V2-06 | Plugin pip 加载机制 | P1 | 2d | Phase 5 | [ ] 未开始 |
| B-V2-07 | Plugin 配置与生命周期隔离 | P1 | 2d | Phase 5 | [ ] 未开始 |
| F-V2-08 | create-monitor-platform CLI 脚手架 | P0 | 3d | Phase 5 | ✅ 已完成 |
| F-V2-09 | CLI Plugin 生成器增强 | P1 | 2d | Phase 5 | [ ] 未开始 |
| F-V2-10 | 开箱即用平台页面（插件管理/系统监控/配置中心/审计查询/API 文档） | P1 | 3d | Phase 5 | [ ] 未开始 |
| F-V2-11 | UI 组件库 npm 包 | P2 | 2d | Phase 5 | [ ] 未开始 |
| B-V2-12 | 修复剩余测试失败（429/Metrics） | P0 | 0.5d | Phase 5 | [ ] 未开始 |
| B-V2-13 | 补充后端集成测试 | P1 | 3d | Phase 5 | [ ] 未开始 |
| F-V2-14 | 补充前端 E2E 测试 | P1 | 3d | Phase 5 | [ ] 未开始 |
| B-V2-15 | 性能基准测试 | P2 | 2d | Phase 5 | [ ] 未开始 |

### B-V2-01 创建 platform-core 仓库

| 属性 | 内容 |
|------|------|
| **目标文件** | 新仓库 `platform-core/` |
| **技术要点** | 从当前仓库提取框架无关代码：backend `platform/`、`core/`、`models/system/`、`schemas/system/`、`services/system/`、`api/v1/system_*.py`；frontend `components/common/`、`composables/`、`store/`（排除 monitor）、`router/`（排除 monitor 注册）、`layouts/`、`features/system/`、`views/system/`。排除所有 monitor 业务代码和设备监控专用种子数据。 |
| **预估工时** | 2d |
| **验收标准** | ① 新仓库 `pytest` 能通过 system 领域全部测试；② 无 monitor 业务残留；③ 可作为独立项目运行。 |
| **依赖项** | 无 |

### B-V2-02 清理平台核心中的业务硬编码

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/services/system/seed.py`、`backend/app/plugins/monitor/seed.py` |
| **技术要点** | ① 新增 `Plugin.seed_data(session)` 生命周期钩子；② `PluginRegistry` 增加 `seed_data()` 编排方法；③ 提取 monitor 菜单（24 项）、配置（2 项）、字典类型（4 项）、字典数据（25 项）到 `plugins/monitor/seed.py`；④ 创建 `seed_utils.py` 共享 `_upsert_by_id` / `_upsert_dict_data` 辅助函数；⑤ 更新 `main.py` 启动顺序：`ensure_system_foundation()` → `registry.seed_data(session)` → `session.commit()` → `registry.startup()`。 |
| **预估工时** | 1d |
| **验收标准** | ① `ensure_system_foundation()` 仅创建系统级数据；② monitor 数据由插件 `seed_data` 钩子创建；③ 79 个后端单元测试全部通过；④ 平台核心不再包含任何 monitor 业务硬编码。 |
| **依赖项** | B-V2-01 |

### B-V2-03 提供平台默认页面设置

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/store/system/platformSettings.ts`、`backend/app/services/system/seed.py` |
| **技术要点** | ① 修复 `normalizePageItem` / `normalizeTableItem` / `normalizeFilterItem` 的 bug：返回的对象中只包含 JSON 中实际存在的字段，不再包含 `undefined` 值；② 后端 `page.settings` 默认值从 `"pages": {...}` 改为 `"pages": {}`，让 `default` 模板决定所有页面行为。 |
| **预估工时** | 0.5d |
| **验收标准** | ① 后端 `page.settings` 数据库记录为空或不含特定页面配置时，前端所有页面使用 `default` 模板默认值；② 79 个后端测试全部通过。 |
| **依赖项** | B-V2-01 |

### B-V2-04 创建 platform-core 的 pyproject.toml

| 属性 | 内容 |
|------|------|
| **目标文件** | `platform-core/pyproject.toml` |
| **技术要点** | 包名 `monitor-platform-core`；暴露 `create_app`、`Plugin`、`AdminRegistry`；包含 alembic 迁移脚本作为包数据。 |
| **预估工时** | 1d |
| **验收标准** | `pip install monitor-platform-core` 后，可在新项目中 `from monitor_platform_core import create_app`。 |
| **依赖项** | B-V2-01 |

### B-V2-05 创建 device-monitor-plugin 独立仓库

| 属性 | 内容 |
|------|------|
| **目标文件** | 新仓库 `device-monitor-plugin/` |
| **技术要点** | 符合 `Plugin` 协议：包含 `MonitorPlugin` 类、`models/`、`schemas/`、`services/`、`api/`、`seed.py`。支持 `pip install` 后自动注册。 |
| **预估工时** | 2d |
| **验收标准** | `pip install device-monitor-plugin` 后，在主项目中注册即可使用全部 monitor API。 |
| **依赖项** | B-V2-04 |

### B-V2-06 Plugin 动态加载机制增强

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/plugin_registry.py` |
| **技术要点** | `PluginRegistry.discover()` 增加 Entry Points 扫描：`pkgutil.iter_modules()` + `importlib.metadata.entry_points(group="monitor_platform.plugins")`；支持 `pyproject.toml` 声明 `[project.entry-points."monitor_platform.plugins"]`。 |
| **预估工时** | 2d |
| **验收标准** | 安装 `device-monitor-plugin` 后，主项目无需源码修改即可自动发现并加载。 |
| **依赖项** | B-V2-05 |

### B-V2-07 Plugin 配置与生命周期隔离

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/plugin.py`、`backend/app/platform/plugin_registry.py` |
| **技术要点** | Plugin 配置通过 `PLUGIN_{NAME}_*` 环境变量注入；模型迁移支持独立 Alembic branch；`on_startup` / `on_shutdown` 增加 async 支持。 |
| **预估工时** | 2d |
| **验收标准** | 两个 Plugin 同时运行时，配置互不干扰，迁移独立执行。 |
| **依赖项** | B-V2-06 |

### F-V2-08 创建 create-monitor-platform CLI 脚手架

| 属性 | 内容 |
|------|------|
| **目标文件** | `packages/create-monitor-platform/` |
| **技术要点** | ① 创建 `create-monitor-platform` npm 包（ES Module）；② 使用 `inquirer` 交互式收集配置（数据库、Docker、示例 Plugin）；③ 模板系统支持占位符替换（`{{PROJECT_NAME}}`）；④ 输出完整项目骨架：backend（FastAPI + Plugin 协议骨架）+ frontend（Vue3 + Vite + Pinia 骨架）+ docker-compose + .env.example + sample-plugin。 |
| **预估工时** | 3d |
| **验收标准** | ① `node bin/create-monitor-platform.js my-app` 成功生成项目；② 生成项目中 `backend/app/main.py` 可直接 `uvicorn` 启动；③ 生成项目中 `frontend/` 可直接 `npm run dev`；④ 79 个现有后端测试全部通过。 |
| **依赖项** | B-V2-01 |

### F-V2-09 CLI Plugin 生成器增强

| 属性 | 内容 |
|------|------|
| **目标文件** | `platform-cli/src/generator/plugin.ts` |
| **技术要点** | 一键生成前后端 Plugin 骨架：backend 模型/服务/API/Plugin 类 + frontend 列表页/表单 Schema + i18n 词条 + 基础测试。 |
| **预估工时** | 2d |
| **验收标准** | 运行生成器后，无需手写代码即可在菜单中看到新 Plugin 入口并完成基础 CRUD。 |
| **依赖项** | F-V2-08 |

### F-V2-10 提供平台级开箱即用页面

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/views/platform/`（新增目录） |
| **技术要点** | 插件管理（Plugin 列表/版本/依赖/启用禁用）、系统监控（Prometheus 指标图表/健康状态/错误日志）、配置中心（可视化编辑 `system_config_entries`）、审计查询（高级检索与导出）、API 文档（内嵌 Swagger UI 按 Plugin 分组）。 |
| **预估工时** | 3d |
| **验收标准** | 新项目初始化后，登录即可看到上述 5 个系统级页面。 |
| **依赖项** | B-V2-03 |

### F-V2-11 UI 组件库 npm 包

| 属性 | 内容 |
|------|------|
| **目标文件** | 新包 `@monitor-platform/ui` |
| **技术要点** | 包含全部 Schema 组件 + Storybook 文档 + 设计令牌（CSS Variables / SCSS / Tailwind preset）。 |
| **预估工时** | 2d |
| **验收标准** | 第三方项目 `npm install @monitor-platform/ui` 后可直接使用组件。 |
| **依赖项** | F-V2-10 |

### B-V2-12 修复剩余测试失败

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/tests/unit/test_exception_handlers.py`、`backend/tests/unit/test_health_extended.py` |
| **技术要点** | 修复 `test_rate_limit_returns_429_envelope`（429 响应体格式与异常处理器 envelope 不一致）和 `test_metrics_endpoint`（Prometheus 端点缺少 mock 或环境变量）。 |
| **预估工时** | 0.5d |
| **验收标准** | `pytest tests/unit/` 全部通过。 |
| **依赖项** | 无 |

### B-V2-13 补充后端集成测试

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/tests/integration/`（新增目录） |
| **技术要点** | 覆盖：完整认证流（注册→登录→刷新→登出）、用户 CRUD 含角色分配、Plugin 生命周期（注册→加载→卸载）、Admin 自动 CRUD 端到端、速率限制 enforcement。 |
| **预估工时** | 3d |
| **验收标准** | 集成测试覆盖率 ≥ 60%。 |
| **依赖项** | B-V2-12 |

### F-V2-14 补充前端 E2E 测试

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/e2e/` |
| **技术要点** | 覆盖：用户管理 CRUD、角色管理含菜单权限验证、Plugin 页面路由注册注销、平台设置修改后页面响应。 |
| **预估工时** | 3d |
| **验收标准** | Playwright E2E 全部通过，CI 中自动运行。 |
| **依赖项** | B-V2-13 |

### B-V2-15 性能基准测试

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/tests/performance/`（新增目录） |
| **技术要点** | 自动 CRUD list 接口在 1万/10万/100万数据量下的响应时间；Plugin 注册在 10/50/100 个 Plugin 时的启动时间；前端 Schema 渲染 1000 行数据的帧率。 |
| **预估工时** | 2d |
| **验收标准** | 生成 `PERFORMANCE.md` 基线报告。 |
| **依赖项** | B-V2-13 |

---

## Phase 6：核心基础能力补齐（能力缺口）

> 本阶段任务来自 `docs/17-framework-capability-gap.md`，是框架从"有骨架"到"有血肉"的关键补充。

### 能力任务总览

| 任务编号 | 任务名称 | 优先级 | 预估工时 | 所属 Phase | 状态 |
|----------|----------|--------|----------|------------|------|
| B-CAP-01 | Plugin 间事件总线（Event Bus） | P0 | 2d | Phase 6 | [ ] 未开始 |
| B-CAP-02 | 异步任务队列（Task Queue） | P0 | 3d | Phase 6 | [ ] 未开始 |
| B-CAP-03 | 文件存储抽象（Storage Backend） | P0 | 3d | Phase 6 | [ ] 未开始 |
| B-CAP-04 | 缓存抽象层（Cache Layer） | P1 | 2d | Phase 6 | [ ] 未开始 |
| B-CAP-05 | 数据权限（行级+字段级） | P1 | 3d | Phase 6 | [ ] 未开始 |
| B-CAP-06 | 通用导入导出引擎 | P1 | 2d | Phase 6 | [ ] 未开始 |
| B-CAP-07 | 通知中心（Notification Hub） | P1 | 3d | Phase 6 | [ ] 未开始 |
| B-CAP-08 | Webhook 引擎 | P1 | 2d | Phase 6 | [ ] 未开始 |
| B-CAP-09 | API Key 与第三方接入管理 | P1 | 2d | Phase 6 | [ ] 未开始 |
| B-CAP-10 | 操作日志增强（变更 Diff + 回放） | P1 | 2d | Phase 6 | [ ] 未开始 |
| F-CAP-01 | 前端文件上传/管理组件 | P1 | 1d | Phase 6 | [ ] 未开始 |
| F-CAP-02 | 前端任务中心页面 | P1 | 1d | Phase 6 | [ ] 未开始 |
| F-CAP-03 | 前端通知铃铛组件 | P1 | 1d | Phase 6 | [ ] 未开始 |
| F-CAP-04 | 前端导入/导出弹窗组件 | P1 | 1d | Phase 6 | [ ] 未开始 |
| F-CAP-05 | 前端 API Key 管理页面 | P1 | 0.5d | Phase 6 | [ ] 未开始 |
| F-CAP-06 | 前端审计日志 Diff 对比 | P1 | 0.5d | Phase 6 | [ ] 未开始 |

### B-CAP-01 Plugin 间事件总线

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/event_bus.py`（新增） |
| **技术要点** | 定义 `EventBus` 类：`subscribe(event_type, handler)`、`publish(event_type, payload)`、`publish_async`。支持同步和异步 handler。前端对应 `platformEvents.emit/on`。 |
| **预估工时** | 2d |
| **验收标准** | Plugin A 发布事件后，Plugin B 能在 100ms 内收到并处理。 |
| **依赖项** | B-V2-01 |

### B-CAP-02 异步任务队列

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/tasks.py`（新增） |
| **技术要点** | 基于 `arq` + Redis 或 Celery。`TaskRegistry.register(name, func)`、`TaskRegistry.delay(name, *args)` 返回 `task_id`。Plugin 通过 `register_tasks()` 声明定时/普通任务。 |
| **预估工时** | 3d |
| **验收标准** | 10000 条数据批量导入后台执行，前端可实时查看进度。 |
| **依赖项** | B-V2-01 |

### B-CAP-03 文件存储抽象

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/storage.py`（新增） |
| **技术要点** | `StorageBackend` ABC：`upload`/`download`/`delete`/`get_url`。实现 `LocalStorage`、`S3Storage`、`MinioStorage`。统一 `FileRecord` 元数据表（原文件名、存储路径、后端类型、MIME、大小、owner、关联实体）。 |
| **预估工时** | 3d |
| **验收标准** | 支持 100MB+ 文件分片上传，切换存储后端只需改环境变量。 |
| **依赖项** | B-V2-01 |

### B-CAP-04 缓存抽象层

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/cache.py`（新增） |
| **技术要点** | `CacheBackend` ABC：`get`/`set`/`delete`/`delete_pattern`。实现 `RedisCache`、`MemoryCache`。提供 `@cached(ttl, key_prefix)` 装饰器。支持缓存失效广播。 |
| **预估工时** | 2d |
| **验收标准** | 热点配置接口 QPS 提升 10 倍以上，缓存失效后数据一致性延迟 < 1s。 |
| **依赖项** | B-V2-01 |

### B-CAP-05 数据权限（行级+字段级）

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/data_permission.py`（新增） |
| **技术要点** | `DataPermissionRule` 模型：entity_type、row_filter（`{"department_id": "${current_user.department_id}"}`）、visible_fields、hidden_fields、role_ids。Admin 自动 CRUD 中自动注入 `apply_row_filter` 和 `apply_field_filter`。 |
| **预估工时** | 3d |
| **验收标准** | 角色 A 只能看到本部门用户，看不到其他部门用户的手机号。 |
| **依赖项** | B-V2-01 |

### B-CAP-06 通用导入导出引擎

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/import_export.py`（新增） |
| **技术要点** | `ImportEngine.parse_excel/validate_rows/import_async`；`ExportEngine.export_excel/export_csv/export_large_async`。Admin 自动 CRUD 默认集成 `/import` 和 `/export` 端点。 |
| **预估工时** | 2d |
| **验收标准** | 10 万条数据导出到 Excel 不超过 30 秒，支持异步后台导出。 |
| **依赖项** | B-V2-01、B-CAP-02 |

### B-CAP-07 通知中心

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/notifications.py`（新增） |
| **技术要点** | `NotificationChannel` ABC（InApp/Email/Sms/Webhook/Push）。`NotificationService.send(template_code, recipients, variables, channels, priority)`。`NotificationTemplate` 表管理模板内容。 |
| **预估工时** | 3d |
| **验收标准** | 发送 1000 条站内信 < 5 秒，支持按优先级分级推送。 |
| **依赖项** | B-V2-01 |

### B-CAP-08 Webhook 引擎

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/webhooks.py`（新增） |
| **技术要点** | `WebhookSubscription` 表：url、events、secret（HMAC-SHA256）、retry_count。`WebhookEngine.dispatch` 并发发送 HTTP POST（带 `X-Webhook-Signature`），记录响应状态，失败按指数退避重试。 |
| **预估工时** | 2d |
| **验收标准** | 事件发生后 3 秒内推送到所有订阅方，失败自动重试 3 次。 |
| **依赖项** | B-CAP-01、B-V2-01 |

### B-CAP-09 API Key 与第三方接入管理

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/api_keys.py`（新增） |
| **技术要点** | `ApiKey` 模型：name、key_hash、key_prefix、owner_id、scopes、rate_limit、expires_at、last_used_at。支持 API Key + JWT 双认证。认证中间件 `api_key_auth` 注入 `request.state.current_user`。 |
| **预估工时** | 2d |
| **验收标准** | API Key 可独立设置权限范围和限流，支持通过 Swagger 调试。 |
| **依赖项** | B-V2-01 |

### B-CAP-10 操作日志增强（变更 Diff + 回放）

| 属性 | 内容 |
|------|------|
| **目标文件** | `backend/app/platform/audit.py`（重构） |
| **技术要点** | `AuditLogEntry` 增加 `before_value`、`after_value`、`diff` 字段。自动 Diff 生成器 `compute_diff(before, after)`。软恢复能力 `replay_action(audit_log_id)` 将数据恢复到变更前状态。 |
| **预估工时** | 2d |
| **验收标准** | 任意更新操作可查看字段级 Diff，管理员可一键回滚到变更前状态。 |
| **依赖项** | B-V2-01 |

### F-CAP-01 前端文件上传/管理组件

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/components/common/BaseUploader.vue`（新增） |
| **技术要点** | 拖拽上传、分片上传、图片预览、进度条。配套文件管理器页面。 |
| **预估工时** | 1d |
| **验收标准** | 支持 100MB+ 文件分片上传，上传进度实时展示。 |
| **依赖项** | B-CAP-03 |

### F-CAP-02 前端任务中心页面

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/views/platform/tasks/index.vue`（新增） |
| **技术要点** | 任务列表（运行中/已完成/失败）、进度条、取消任务按钮。支持 SSE 实时推送进度。 |
| **预估工时** | 1d |
| **验收标准** | 可查看后台任务状态，支持取消运行中任务。 |
| **依赖项** | B-CAP-02 |

### F-CAP-03 前端通知铃铛组件

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/components/common/NotificationBell.vue`（新增） |
| **技术要点** | 未读数角标、下拉消息列表、标记已读、跳转详情。通知设置页面。 |
| **预估工时** | 1d |
| **验收标准** | 新消息到达时角标实时更新，点击可查看详情并标记已读。 |
| **依赖项** | B-CAP-07 |

### F-CAP-04 前端导入/导出弹窗组件

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/components/common/SchemaImportModal.vue`、`SchemaExportButton.vue`（新增） |
| **技术要点** | 导入：上传 → 预览 → 校验错误提示 → 确认导入。导出：选择字段 → 选择格式 → 下载/异步导出。 |
| **预估工时** | 1d |
| **验收标准** | 10 万条数据异步导出可查看进度，导入错误行可单独下载。 |
| **依赖项** | B-CAP-06 |

### F-CAP-05 前端 API Key 管理页面

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/views/platform/api-keys/index.vue`（新增） |
| **技术要点** | 生成/复制/吊销 API Key，查看调用统计和最后使用时间。 |
| **预估工时** | 0.5d |
| **验收标准** | 可创建带权限范围的 API Key，复制后仅显示一次。 |
| **依赖项** | B-CAP-09 |

### F-CAP-06 前端审计日志 Diff 对比

| 属性 | 内容 |
|------|------|
| **目标文件** | `frontend/src/views/system/audit-log/index.vue`（重构） |
| **技术要点** | 审计详情页展示变更前后对比（红绿高亮），管理员可点击"撤销此操作"。 |
| **预估工时** | 0.5d |
| **验收标准** | 字段级 Diff 可视化展示，撤销操作后数据恢复到变更前。 |
| **依赖项** | B-CAP-10 |

---

## 更新后的依赖关系图

```text
Phase 1-4 完成 (B-01 ~ F-10)
  → B-V2-01 创建 platform-core
    → B-V2-02 清理硬编码
    → B-V2-03 默认页面设置
    → B-V2-04 PyPI 包
    → F-V2-08 CLI 脚手架
      → F-V2-09 Plugin 生成器
      → F-V2-10 平台页面
      → F-V2-11 UI npm 包
    → B-V2-12 修复测试
      → B-V2-13 集成测试
        → F-V2-14 E2E 测试
        → B-V2-15 性能基准
    → B-CAP-01 事件总线
      → B-CAP-08 Webhook 引擎
    → B-CAP-02 任务队列
      → F-CAP-02 任务中心
      → B-CAP-06 导入导出
        → F-CAP-04 导入导出组件
    → B-CAP-03 文件存储
      → F-CAP-01 文件上传组件
    → B-CAP-04 缓存层
    → B-CAP-05 数据权限
    → B-CAP-07 通知中心
      → F-CAP-03 通知铃铛
    → B-CAP-09 API Key
      → F-CAP-05 API Key 页面
    → B-CAP-10 审计增强
      → F-CAP-06 审计 Diff
```

---

> **文档维护说明**：本文档为滚动更新版本。新增任务时，在对应 Phase 末尾追加；任务完成后，将状态列 `[ ] 未开始` 改为 `[x] 已完成`，并在依赖关系图中标注完成节点。
