# 框架平台能力缺口分析：标准框架应有的基础扩展功能

> 本文档从"标准可复用框架"的视角，系统梳理当前平台已具备的能力与业界企业级框架（Django、Spring Boot、Odoo、NocoBase 等）的基准差距，明确下一阶段必须补齐的基础功能模块。

---

## 1. 评估框架：当前能力 vs 标准框架基线

### 1.1 当前已具备的能力

| 能力域 | 状态 | 说明 |
|--------|------|------|
| 用户认证（JWT） | ✅ | 登录/登出/token 刷新 |
| RBAC 权限 | ✅ | 用户-角色-菜单-权限码 |
| Plugin 协议 | ✅ | ABC + 生命周期 + 拓扑排序 |
| Admin 自动 CRUD | ✅ | `@register_admin` + 自动生成 API |
| Schema 驱动 UI | ✅ | FilterBar/DataTable/Form/Detail |
| 系统配置中心 | ✅ | `system_config_entries` |
| 数据字典 | ✅ | 字典类型 + 字典数据 |
| 审计日志 | ✅ | 操作记录 |
| 会话管理 | ✅ | token 黑名单 + 多会话 |
| 健康检查 | ✅ | /health/ready + /health/live |
| Prometheus 指标 | ✅ | /metrics |
| 容器化部署 | ✅ | Dockerfile + docker-compose |

### 1.2 标准框架基线（缺失的能力）

| 能力域 | 状态 | 重要性 | 说明 |
|--------|------|--------|------|
| Plugin 间事件通信 | ✅ | 🔴 核心 | `backend/app/platform/events.py` + 8 单元测试 |
| 异步任务队列 | ✅ | 🔴 核心 | `backend/app/platform/tasks.py` + 8 单元测试 |
| 文件存储抽象 | ✅ | 🔴 核心 | `backend/app/platform/storage.py` + 6 单元测试 |
| 缓存抽象层 | ✅ | 🟡 重要 | `backend/app/platform/cache.py` + 8 单元测试 |
| 数据权限（行级） | ✅ | 🟡 重要 | `backend/app/platform/data_permission.py` + 8 单元测试 |
| 通用导入导出 | ✅ | 🟡 重要 | `backend/app/platform/import_export.py` + 6 单元测试 |
| 通知中心 | ✅ | 🟡 重要 | `backend/app/platform/notifications.py` + 15 单元测试 |
| Webhook 引擎 | ✅ | 🟡 重要 | `backend/app/platform/webhooks.py` + 9 单元测试 |
| 全文搜索 | ❌ | 🟢 增强 | 无 Elasticsearch/FTS 集成 |
| 工作流/状态机 | ❌ | 🟢 增强 | 无审批流/业务流程编排 |
| API Key 管理 | ✅ | 🟡 重要 | `backend/app/platform/api_keys.py` + 10 单元测试 |
| 多语言（业务数据） | ❌ | 🟢 增强 | 仅前端 UI 国际化 |
| 操作日志 Diff | ✅ | 🟡 重要 | `backend/app/platform/audit.py` + 12 单元测试 |
| 数据库连接池监控 | ❌ | 🟢 增强 | 无 SQL 性能分析 |
| API 版本控制 | ❌ | 🟢 增强 | 无 /v1 /v2 路由策略 |
| 限流增强 | ⚠️ | 🟡 重要 | 仅 IP 级，无用户级/API Key 级 |

> **注**：10 项核心后端能力（B-CAP-01 ~ B-CAP-10）与 6 项前端能力（F-CAP-01 ~ F-CAP-06）已全部实现，对应代码与测试均已入库。前端生产构建通过 `npm run build` 验证。

---

## 2. 核心缺失能力详解与实现方案

### 2.1 Plugin 间事件总线（Event Bus）

**为什么必须**：微内核架构的核心是解耦。当前 Plugin 只能自己注册路由，无法响应其他 Plugin 的事件。例如："用户创建"后，monitor Plugin 可能需要自动创建默认设备偏好。

**设计方案**：

```python
# backend/app/platform/event_bus.py
class EventBus:
    def subscribe(self, event_type: str, handler: Callable) -> None: ...
    def publish(self, event_type: str, payload: dict) -> None: ...
    async def publish_async(self, event_type: str, payload: dict) -> None: ...

# Plugin 中使用
class MonitorPlugin(Plugin):
    def on_startup(self):
        event_bus.subscribe("user.created", self._on_user_created)
    
    def _on_user_created(self, payload: dict):
        user_id = payload["user_id"]
        # 自动创建 monitor 默认配置
```

**前端对应**：
```typescript
// frontend/src/platform/eventBus.ts
export const platformEvents = {
  emit: (event: string, payload: unknown) => { ... },
  on: (event: string, handler: (payload: unknown) => void) => { ... },
};
```

**验收标准**：Plugin A 发布事件后，Plugin B 能在 100ms 内收到并处理。

---

### 2.2 异步任务队列（Task Queue）

**为什么必须**：批量导入、数据同步、定时报表、邮件发送等都需要后台执行。当前所有操作都是同步 HTTP 请求，大数据量时会阻塞。

**设计方案**：

```python
# backend/app/platform/tasks.py
from celery import Celery
# 或轻量级方案：arq + redis

class TaskRegistry:
    def register(self, name: str, func: Callable) -> None: ...
    def delay(self, name: str, *args, **kwargs) -> str: ...  # 返回 task_id
    def get_status(self, task_id: str) -> TaskStatus: ...

# Plugin 中定义任务
class MonitorPlugin(Plugin):
    def register_tasks(self) -> list[TaskDef]:
        return [
            TaskDef(name="telemetry.archive", func=self._archive_old_data, cron="0 2 * * *"),
            TaskDef(name="device.health_check", func=self._check_devices),
        ]
```

**前端对应**：
- 任务中心页面：查看运行中/已完成/失败任务列表
- 进度条组件：支持 SSE/WebSocket 推送任务进度

**验收标准**：10000 条数据批量导入能在后台执行，前端可实时查看进度。

---

### 2.3 文件存储抽象（Storage Backend）

**为什么必须**：几乎所有系统都需要头像上传、附件管理、报表导出文件暂存。当前框架完全无此能力。

**设计方案**：

```python
# backend/app/platform/storage.py
class StorageBackend(ABC):
    @abstractmethod
    async def upload(self, file: UploadFile, path: str) -> StorageObject: ...
    @abstractmethod
    async def download(self, path: str) -> bytes: ...
    @abstractmethod
    async def delete(self, path: str) -> None: ...
    @abstractmethod
    def get_url(self, path: str, expires: int = 3600) -> str: ...

class LocalStorage(StorageBackend): ...
class S3Storage(StorageBackend): ...
class MinioStorage(StorageBackend): ...

# 统一文件元数据表
class FileRecord(Base):
    __tablename__ = "platform_files"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    original_name: Mapped[str]
    storage_path: Mapped[str]
    storage_backend: Mapped[str]  # "local" / "s3" / "minio"
    mime_type: Mapped[str]
    size_bytes: Mapped[int]
    owner_id: Mapped[UUID | None]  # 上传者
    entity_type: Mapped[str | None]  # 关联业务对象类型
    entity_id: Mapped[UUID | None]   # 关联业务对象 ID
    created_at: Mapped[datetime]
```

**前端对应**：
- `BaseUploader` 组件：拖拽上传、分片上传、图片预览、进度条
- 文件管理器页面：列表/搜索/删除/下载

**验收标准**：支持 100MB+ 文件分片上传，切换存储后端只需改环境变量。

---

### 2.4 缓存抽象层（Cache Layer）

**为什么必须**：配置读取、字典数据、菜单树、权限码等热点数据需要缓存，否则每次请求都查数据库。

**设计方案**：

```python
# backend/app/platform/cache.py
class CacheBackend(ABC):
    async def get(self, key: str) -> Any | None: ...
    async def set(self, key: str, value: Any, ttl: int = 300) -> None: ...
    async def delete(self, key: str) -> None: ...
    async def delete_pattern(self, pattern: str) -> None: ...

class RedisCache(CacheBackend): ...
class MemoryCache(CacheBackend): ...

# 装饰器自动缓存
@cached(ttl=60, key_prefix="system_config")
async def get_system_configs() -> list[SystemConfigEntry]: ...

# 缓存失效广播
await cache.invalidate("system_config:*")
```

**前端对应**：
- HTTP 缓存策略：ETag / Cache-Control 头自动处理
- 本地状态缓存：Pinia store 持久化（localStorage/indexedDB）

**验收标准**：热点配置接口 QPS 提升 10 倍以上，缓存失效后数据一致性延迟 < 1s。

---

### 2.5 数据权限（行级 + 字段级）

**为什么必须**：当前 RBAC 只能控制"能不能进页面/点按钮"，无法控制"能看到哪些数据"。企业级场景必须支持"只能看自己部门的数据""不能看敏感字段"。

**设计方案**：

```python
# backend/app/platform/data_permission.py
class DataPermissionRule(Base):
    __tablename__ = "platform_data_permissions"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str]
    entity_type: Mapped[str]  # "system_users", "monitor_devices", ...
    # 行级规则
    row_filter: Mapped[dict | None]  # {"department_id": "${current_user.department_id}"}
    # 字段级规则
    visible_fields: Mapped[list[str] | None]  # ["id", "username", "display_name"]
    hidden_fields: Mapped[list[str] | None]   # ["password_hash", "salary"]
    # 作用对象
    role_ids: Mapped[list[UUID]]  # 对哪些角色生效

# Admin 自动 CRUD 中集成
@router.get("")
async def list_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user: CurrentUser = Depends(get_current_user),
):
    query = select(model)
    # 自动注入行级过滤
    query = await data_permission_service.apply_row_filter(
        query, entity_type="system_users", user=current_user
    )
    result = await session.execute(query)
    items = list(result.scalars().all())
    # 自动过滤字段
    return [data_permission_service.apply_field_filter(item, user=current_user) for item in items]
```

**前端对应**：
- 列表中敏感字段自动脱敏显示（如手机号 `138****8888`）
- 表单中无权限字段自动隐藏或置灰

**验收标准**：角色 A 只能看到本部门用户，看不到其他部门用户的手机号。

---

### 2.6 通用导入导出引擎

**为什么必须**：后台管理系统的标配功能。当前需要每个页面手写导入导出逻辑。

**设计方案**：

```python
# backend/app/platform/import_export.py
class ImportEngine:
    async def parse_excel(self, file: bytes, schema: type[BaseModel]) -> ImportResult: ...
    async def validate_rows(self, rows: list[dict], validators: list[Callable]) -> ValidationReport: ...
    async def import_async(self, rows: list[dict], model: type[Base], task_id: str) -> None: ...

class ExportEngine:
    async def export_excel(self, queryset: Select, columns: list[str], filename: str) -> FileRecord: ...
    async def export_csv(self, queryset: Select, columns: list[str], filename: str) -> FileRecord: ...
    # 大数据量异步导出
    async def export_large_async(self, queryset: Select, columns: list[str], filename: str, task_id: str) -> None: ...

# Admin 自动 CRUD 中默认集成
@router.post("/import")
async def import_endpoint(file: UploadFile): ...

@router.get("/export")
async def export_endpoint(format: Literal["xlsx", "csv"] = "xlsx"): ...
```

**前端对应**：
- `SchemaImportModal`：上传 → 预览 → 校验错误提示 → 确认导入
- `ExportButton`：选择字段 → 选择格式 → 下载/异步导出到文件中心

**验收标准**：10 万条数据导出到 Excel 不超过 30 秒，支持异步后台导出。

---

### 2.7 通知中心（Notification Hub）

**为什么必须**：系统需要向用户推送各类消息（操作结果、审批提醒、系统公告）。

**设计方案**：

```python
# backend/app/platform/notifications.py
class NotificationChannel(ABC):
    @abstractmethod
    async def send(self, recipient: str, content: NotificationContent) -> None: ...

class InAppChannel(NotificationChannel): ...      # 站内信
class EmailChannel(NotificationChannel): ...       # SMTP
class SmsChannel(NotificationChannel): ...         # 阿里云/腾讯云短信
class WebhookChannel(NotificationChannel): ...     # 钉钉/企微/飞书
class PushChannel(NotificationChannel): ...        # 极光/个推

class NotificationService:
    async def send(
        self,
        template_code: str,           # 通知模板编码
        recipients: list[str],        # 接收者标识（用户ID/手机号/邮箱）
        variables: dict[str, str],    # 模板变量
        channels: list[str] | None = None,  # 默认按用户偏好
        priority: str = "normal",     # low / normal / high / urgent
    ) -> None: ...

# 通知模板表
class NotificationTemplate(Base):
    code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    content: Mapped[str]  # "您的订单 {order_no} 已发货，快递单号 {tracking_no}"
    channels: Mapped[list[str]]  # ["in_app", "email", "sms"]
```

**前端对应**：
- 消息铃铛组件：未读数角标 → 下拉列表 → 标记已读 → 跳转详情
- 通知设置页面：用户自定义各类型通知的接收渠道

**验收标准**：发送 1000 条站内信 < 5 秒，支持按优先级分级推送。

---

### 2.8 Webhook 引擎

**为什么必须**：第三方系统需要订阅本平台的事件（如"新设备告警"推送到企业微信）。

**设计方案**：

```python
# backend/app/platform/webhooks.py
class WebhookSubscription(Base):
    __tablename__ = "platform_webhook_subscriptions"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str]
    url: Mapped[str]
    events: Mapped[list[str]]  # ["device.alarm_triggered", "user.created"]
    secret: Mapped[str]        # HMAC-SHA256 签名密钥
    active: Mapped[bool]
    retry_count: Mapped[int]   # 失败重试次数
    last_status: Mapped[str | None]
    last_response: Mapped[str | None]

class WebhookEngine:
    async def dispatch(self, event_type: str, payload: dict) -> None:
        # 1. 查找订阅了该事件的所有 webhook
        # 2. 并发发送 HTTP POST（带签名头 X-Webhook-Signature）
        # 3. 记录响应状态，失败按指数退避重试
        ...
```

**前端对应**：
- Webhook 管理页面：CRUD 订阅配置、查看投递日志、手动重试

**验收标准**：事件发生后 3 秒内推送到所有订阅方，失败自动重试 3 次。

---

### 2.9 API Key 与第三方接入管理

**为什么必须**：框架不仅要服务人类用户，还要支持机器用户（第三方系统、IoT 设备、小程序）。

**设计方案**：

```python
# backend/app/platform/api_keys.py
class ApiKey(Base):
    __tablename__ = "platform_api_keys"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    name: Mapped[str]
    key_hash: Mapped[str]          # 只存哈希，原始值仅创建时显示一次
    key_prefix: Mapped[str]        # "mp_live_xxxx" 前 8 位用于快速查找
    owner_id: Mapped[UUID]         # 关联用户或租户
    scopes: Mapped[list[str]]      # ["monitor:read", "device:write"]
    rate_limit: Mapped[str | None] # "100/min"
    expires_at: Mapped[datetime | None]
    last_used_at: Mapped[datetime | None]
    active: Mapped[bool]

# 认证中间件
async def api_key_auth(request: Request) -> CurrentUser | None:
    key = request.headers.get("X-API-Key")
    if not key:
        return None
    return await validate_api_key(key)
```

**前端对应**：
- API Key 管理页面：生成/复制/吊销/查看调用统计
- 开发者文档中自动生成 curl 示例

**验收标准**：支持 API Key + JWT 双认证模式，API Key 可独立设置权限范围和限流。

---

### 2.10 操作日志增强（变更 Diff + 回放）

**为什么必须**：当前审计日志只记录"谁做了什么"，没有记录"改了什么"。数据误删/误改后无法恢复。

**设计方案**：

```python
# backend/app/platform/audit.py
class AuditLogEntry(Base):
    # 现有字段基础上增加
    before_value: Mapped[dict | None]   # 变更前完整对象快照
    after_value: Mapped[dict | None]    # 变更后完整对象快照
    diff: Mapped[dict | None]           # 自动计算的差异 {"field": {"old": "x", "new": "y"}}
    ip_address: Mapped[str | None]
    user_agent: Mapped[str | None]
    session_id: Mapped[UUID | None]

# 自动 Diff 生成器
def compute_diff(before: dict, after: dict) -> dict:
    return {k: {"old": before.get(k), "new": after.get(k)} 
            for k in set(before) | set(after) if before.get(k) != after.get(k)}

# 回放能力
async def replay_action(audit_log_id: UUID) -> None:
    """将数据恢复到该条日志记录前的状态（软恢复）"""
    log = await get_audit_log(audit_log_id)
    if log.action == "update" and log.before_value:
        await update_entity(log.entity_type, log.entity_id, log.before_value)
```

**前端对应**：
- 审计日志详情页：展示变更 Diff（红绿对比）
- "撤销此操作"按钮（管理员可用）

**验收标准**：任意更新操作可查看字段级 Diff，管理员可一键回滚到变更前状态。

---

## 3. 增强型缺失能力（P2 优先级）

### 3.1 全文搜索抽象（Full-Text Search）

```python
class SearchBackend(ABC):
    async def index(self, entity_type: str, doc: dict) -> None: ...
    async def search(self, query: str, filters: dict, page: int, page_size: int) -> SearchResult: ...
    async def delete_index(self, entity_type: str, doc_id: UUID) -> None: ...

class PostgreSQLFTS(SearchBackend): ...
class MeilisearchBackend(SearchBackend): ...
class ElasticsearchBackend(SearchBackend): ...
```

### 3.2 工作流/状态机引擎（Workflow Engine）

```python
class WorkflowDefinition(Base):
    entity_type: Mapped[str]          # 适用于哪种业务对象
    states: Mapped[list[str]]         # ["draft", "pending", "approved", "rejected"]
    transitions: Mapped[list[dict]]   # [{"from": "draft", "to": "pending", "trigger": "submit", "permissions": ["order:submit"]}]

# 自动注入到 Admin CRUD
@router.post("/{id}/transitions/{trigger}")
async def transition_endpoint(id: UUID, trigger: str): ...
```

### 3.3 数据库连接池与 SQL 性能监控

```python
# SQLAlchemy 事件监听 + Prometheus 指标
from sqlalchemy import event

@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()

@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - context._query_start_time
    QUERY_DURATION_HISTOGRAM.observe(total)
    if total > SLOW_QUERY_THRESHOLD:
        SLOW_QUERY_COUNTER.inc()
        logger.warning(f"Slow query ({total:.2f}s): {statement[:200]}")
```

### 3.4 API 版本控制策略

```python
# 支持 /api/v1/ 和 /api/v2/ 并存
# Plugin 可声明支持的 API 版本
class Plugin(ABC):
    api_versions: list[str] = ["v1"]

# 路由自动挂载到对应版本前缀
router_v1 = APIRouter(prefix="/api/v1")
router_v2 = APIRouter(prefix="/api/v2")
```

---

## 4. 功能优先级与实施建议

### 4.1 实施路线图

```
Phase 1（底盘加固 - 已完成）
  ├─ 2.1 事件总线 ✅
  ├─ 2.2 异步任务队列 ✅
  ├─ 2.4 缓存抽象层 ✅
  └─ 2.10 操作日志增强 ✅

Phase 2（数据与文件 - 已完成）
  ├─ 2.3 文件存储抽象 ✅
  ├─ 2.5 数据权限（行级） ✅
  └─ 2.6 通用导入导出 ✅

Phase 3（对外集成 - 已完成）
  ├─ 2.7 通知中心 ✅
  ├─ 2.8 Webhook 引擎 ✅
  └─ 2.9 API Key 管理 ✅

前端组件（已完成）
  ├─ F-CAP-01 文件上传组件 BaseUploader.vue ✅
  ├─ F-CAP-02 任务中心页面 /system/task ✅
  ├─ F-CAP-03 通知铃铛组件 NotificationBell.vue ✅
  ├─ F-CAP-04 导入/导出弹窗 SchemaImportModal.vue ✅
  ├─ F-CAP-05 API Key 管理页面 /system/api-key ✅
  └─ F-CAP-06 审计日志 Diff 对比 AuditDiffViewer.vue ✅

Phase 4（增强能力 - 进行中）
  ├─ B-CAP-11 定时调度引擎（APScheduler 集成）🔄
  ├─ B-CAP-12 工作流/状态机引擎
  ├─ B-CAP-13 SQL 性能监控与慢查询告警
  ├─ 3.1 全文搜索
  └─ 3.4 API 版本控制
```

### 4.2 每个能力的设计原则

| 原则 | 说明 |
|------|------|
| **抽象优先** | 每个能力必须定义 `ABC` 接口，支持多后端切换 |
| **Plugin 友好** | 每个能力必须通过 Plugin 生命周期暴露注册点 |
| **前后端一致** | 后端提供的能力，前端必须有对应的 UI 组件或页面 |
| **默认可用** | 新项目初始化后，所有基础能力开箱即用（如默认内存缓存、本地存储） |
| **可观测** | 每个能力必须暴露 Prometheus 指标或审计日志 |

### 4.3 与 V2 路线图的衔接

本文档定义的 10 项核心能力，应作为 **V2 路线图中 Phase 1~3 的并行任务** 补充进去。特别是：

- **B-V2-01**（platform-core 剥离）时，必须同时剥离出 `platform-events`、`platform-tasks`、`platform-storage` 等子模块
- **F-V2-10**（开箱即用页面）应包含"任务中心"、"文件管理"、"通知中心"、"API Key 管理"等页面
- **B-V2-13**（集成测试）应覆盖事件总线、任务队列、文件上传、导入导出等链路

---

## 5. 一句话结论

**当前框架拥有优秀的"骨架"（Plugin 协议、Admin 自动 CRUD、Schema UI），但缺少"血肉"（事件通信、任务队列、文件存储、数据权限、通知中心）。**

只有补齐这 10 项基础能力，新项目复用时才能真正做到"只写业务逻辑，不写通用代码"。
