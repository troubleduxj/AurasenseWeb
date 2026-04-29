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
