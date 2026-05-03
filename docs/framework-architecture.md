# 框架架构总览

> 本文档描述 AurasenseWeb 框架的整体分层、核心扩展点与数据流，帮助开发者和架构师理解框架的边界与扩展方式。

## 1. 架构分层

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend Layer                          │
│  Vue 3 + TypeScript + Vite                                  │
│  ├─ packages/ui            (通用 UI 组件库)                  │
│  ├─ features/{plugin}/     (插件前端代码)                    │
│  └─ views/system/          (系统管理页)                      │
├─────────────────────────────────────────────────────────────┤
│                     API Gateway                             │
│  FastAPI Router                                              │
│  ├─ api/v1/system/*        (系统管理接口)                    │
│  ├─ api/v1/auto/*          (自动 CRUD 接口)                  │
│  └─ plugins/{name}/*       (插件业务接口)                    │
├─────────────────────────────────────────────────────────────┤
│                     Platform Core                           │
│  ├─ PluginRegistry         (插件发现、加载、生命周期)         │
│  ├─ TaskQueueBackend       (任务队列抽象 + Redis/Memory)      │
│  ├─ EventBusBackend        (事件总线抽象 + Redis/Memory)      │
│  ├─ CacheBackend           (缓存抽象 + Redis/Memory)          │
│  ├─ StorageBackend         (存储抽象 + S3/Local)              │
│  ├─ NotificationChannel    (通知通道抽象)                     │
│  ├─ WebhookEngine          (Webhook 投递抽象)                 │
│  ├─ SchedulerEngine        (定时调度)                         │
│  ├─ StateMachineEngine     (工作流/状态机)                    │
│  └─ providers.py           (统一工厂层，配置驱动后端切换)      │
├─────────────────────────────────────────────────────────────┤
│                     Business Plugins                        │
│  ├─ plugins/monitor/       (监控业务插件)                    │
│  └─ plugins/...            (更多业务插件)                    │
├─────────────────────────────────────────────────────────────┤
│                     Data & Infrastructure                   │
│  ├─ PostgreSQL             (主数据库)                        │
│  ├─ Redis                  (可选：缓存/队列/事件分布式后端)    │
│  └─ S3/MinIO               (可选：对象存储后端)                │
└─────────────────────────────────────────────────────────────┘
```

## 2. 核心扩展点

框架通过以下抽象类/协议对外暴露扩展点：

| 扩展点 | 基类/接口 | 说明 |
|--------|-----------|------|
| 插件 | `Plugin` (ABC) | 业务插件必须继承的基类 |
| 缓存 | `CacheBackend` (ABC) | `InMemoryCache` / `RedisCache` |
| 存储 | `StorageBackend` (ABC) | `LocalStorage` / `S3Storage` |
| 任务队列 | `TaskQueueBackend` (ABC) | `TaskQueue` / `RedisTaskQueue` |
| 事件总线 | `EventBusBackend` (ABC) | `EventBus` / `RedisEventBus` |
| 通知通道 | `NotificationChannel` (ABC) | `InAppChannel` / `EmailChannel` / `SmsChannel` / `WebhookChannel` |
| Webhook 投递 | `WebhookEngine` (ABC) | `WebhookEngine` / `AsyncWebhookEngine` |

所有后端切换通过环境变量配置，无需改动代码。见 [upgrade-guide.md](upgrade-guide.md)。

## 3. 插件生命周期

```
Discover ──► Load ──► sync_with_db ──► run_migrations ──► seed_data
                                              │
                                              ▼
                                        mount_routes / collect_models
                                              │
                                              ▼
                                        startup (on_startup)
                                              │
                                              ▼
                                        Shutdown (on_shutdown)
```

## 4. 配置驱动后端切换

通过 `app/platform/providers.py` 统一工厂函数，按 `Settings` 中的 provider 字段返回对应后端：

```python
from app.platform.providers import get_cache, get_storage, get_task_queue, get_event_bus

cache = get_cache()          # CACHE_PROVIDER=memory/redis
storage = get_storage()      # STORAGE_PROVIDER=local/s3
queue = get_task_queue()     # TASK_QUEUE_PROVIDER=memory/redis
bus = get_event_bus()        # EVENT_BUS_PROVIDER=memory/redis
```

## 5. 数据流示例

### 5.1 前端动态路由加载

```
Frontend login ──► fetch /api/v1/system/plugins/routes
                       │
                       ▼
              PluginRegistry.collect_pages()
                       │
                       ▼
              dynamic.ts registerPluginRoutes()
```

### 5.2 自动 CRUD 生成

```
Plugin.register_admin_configs() ──► PluginRegistry.collect_admin_configs()
                                          │
                                          ▼
                                    build_auto_crud_router()
                                          │
                                          ▼
                                    /api/v1/auto/{model_path}
```

## 6. 发布边界

| 产物 | 路径 | 说明 |
|------|------|------|
| 后端核心包 | `backend/monitor_platform_core/` | `pip install monitor-platform-core` |
| UI 组件库 | `packages/ui/` | `npm install @monitor-platform/ui` |
| 脚手架 | `packages/create-monitor-platform/` | `npx create-monitor-platform` |

## 7. 框架边界约束

为避免平台核心再次混入业务默认实现，后续扩展统一按下面边界执行。

### 7.1 平台层职责

平台层仅承载“所有项目都应复用”的基础能力，包括：

- 前端壳层：布局、Header、菜单、标签页、面包屑、主题、多语言、权限守卫、动态路由装配
- 后端核心：认证、RBAC、菜单、插件注册、任务、调度、工作流、审计、配置、provider 工厂
- 共享基础设施：`packages/ui`、共享样式令牌、Schema/List/Modal 等公共组件
- 框架级页面：系统管理、平台管理、主题配置、工作流、插件治理、任务与调度中心

平台层禁止直接承载某个业务域的默认品牌、默认菜单、默认首页内容和示例业务数据，除非该内容明确被标记为可关闭的 demo 能力。

### 7.2 插件层职责

业务插件负责承载“并非所有项目都必需”的领域能力，包括：

- 业务 API、业务模型、业务数据迁移与 seed
- 业务权限码、业务菜单、业务页面元数据
- 前端 feature 的 `pluginRouteConfig`、`componentMap`、本地 `locales/*.ts`
- 业务工作台卡片、业务统计组件、业务 CRUD 与流程页面

插件层不得直接改动前端核心路由注册逻辑，也不得绕过后端 `register_permissions / register_menus / register_pages` 契约私自注入导航。

### 7.3 页面层职责

页面实现默认遵循“共享基座优先”原则：

- 列表页优先复用共享页面容器、筛选栏、表格、标签统计、弹窗表单骨架
- 新增/编辑优先走 Modal / Drawer 等统一交互外壳，避免在页面底部直接堆表单
- 复杂可视化页面允许自定义布局，但仍需复用统一 token、卡片、状态色、交互密度体系

只有当共享组件无法覆盖业务场景时，页面层才允许局部自定义；即便如此，也不能绕开平台主题 token 和权限链路。

### 7.4 契约与禁止项

新增业务模块时默认遵守以下契约：

- 后端插件至少实现 `register_permissions()`、`register_menus()`、`register_pages()`
- `register_pages()` 中的 `permission_code` 必须已出现在 `register_permissions()` 中
- 前端 feature 应自带 `locales/zh-CN.ts` 与 `locales/en-US.ts`，不再默认手改全局消息文件
- 新页面路由应通过“后端页面元数据 + 前端本地组件映射”完成接入

以下做法视为破坏框架边界，应避免继续新增：

- 把业务默认数据直接写入平台核心 seed
- 在插件外部手改核心静态菜单或硬编码首页跳转到某个业务页
- 在业务页面中大量使用 scoped 覆写替代共享组件体系
- 模块文案直接堆入全局 i18n 文件，而不通过 feature-locale 合并

### 7.5 当前轻量自动边界审计

为避免边界规则只停留在文档层，当前仓库已加入轻量自动审计：

- `backend/tests/unit/test_framework_boundaries.py`

当前已自动覆盖的规则包括：

- feature 模块不得直接引用全局 `frontend/src/i18n/messages/*`
- `home` surface 不得注册 `area: "business"` 的 widget

后续若边界规则继续固化，可在这组测试上逐步增加更多低误报检查。

## 8. 首页 / Dashboard Surface 治理规则

为避免首页再次回到“个人工作台 + 业务看板混合体”的状态，当前 workbench widget 统一按 `surface` 治理。

### 8.1 当前 surface 定义

| surface | 归属 | 用途 |
|---------|------|------|
| `home` | 框架首页 | 个人工作台、轻量入口、与当前登录用户强相关的信息 |
| `dashboard-system` | 平台系统看板 | 系统运行状态、平台健康、系统级监测与治理指标 |
| `dashboard-device` | 业务/设备看板域 | 设备态势、业务图表、领域统计与趋势分析 |

### 8.2 首页允许注入的内容

`home` surface 只允许放入以下类型：

- 欢迎卡片
- 最近访问、收藏入口、快捷入口
- 通知、待办、我的任务
- 与“当前登录用户”直接相关的轻量摘要

### 8.3 首页禁止继续注入的内容

`home` surface 不应继续承载以下内容：

- 大体量趋势图、饼图、监测曲线
- 设备总览、业务统计总览、系统运行大屏式看板
- 与某一个业务域强绑定的大面积可视化模块

### 8.4 Dashboard 扩展原则

插件如需提供业务看板，优先选择：

- 作为 `Dashboard` 体系下的独立页面
- 或注册到非 `home` 的 dashboard surface

框架不鼓励插件直接改首页结构本身，而是鼓励插件：

- 向 Dashboard 追加新的看板页
- 在首页仅追加轻量入口型 / 提醒型模块

### 8.5 当前代码层约束

当前前端已补充最小约束：

- `WorkbenchWidgetSurface` 已明确注释首页与 Dashboard 的职责边界
- workbench registry 会对 `home + business` 组合给出开发期警告

这不是强制阻断，而是第一层防线，目的是防止后续开发者再次把业务看板塞回首页。
