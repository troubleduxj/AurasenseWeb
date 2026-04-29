# 框架健壮性与标准化优化路线图

## 文档定位

本文档基于 [01-architecture-plan.md](01-architecture-plan.md) 和代码审查结果，提出将当前"工程化良好的业务应用"升级为"可复用的框架平台"的分阶段优化方案。

---

## 一、现状诊断

### 1.1 已具备的平台级资产

| 资产 | 成熟度 | 复用价值 |
|------|--------|----------|
| RBAC 权限体系（用户-角色-菜单-权限码） | ⭐⭐⭐⭐⭐ | 前后端联动完整，可直接复用 |
| 会话管理（多会话/超时/强制下线） | ⭐⭐⭐⭐⭐ | 安全机制完善 |
| 审计日志 | ⭐⭐⭐⭐⭐ | 自动记录操作轨迹 |
| Schema 驱动 UI（form/display/filter/detail） | ⭐⭐⭐⭐ | 渲染与业务解耦，可跨域复用 |
| 数据库基础设施（Base Model + Migration + Repository） | ⭐⭐⭐⭐ | 分层清晰，规范统一 |
| 国际化框架 | ⭐⭐⭐ | Vue I18n 已集成，覆盖度待提升 |

### 1.2 核心短板

| 短板类别 | 具体问题 | 风险等级 |
|----------|----------|----------|
| **异常处理** | 每个 Endpoint 重复 `try/except`，无全局异常拦截器 | 🔴 高 |
| **API 响应格式** | 直接返回 Pydantic 模型，无统一包装格式 | 🔴 高 |
| **业务耦合** | monitor 业务与 platform 代码混在同一仓库 | 🟡 中 |
| **运维能力** | 无 Docker、CI/CD、监控指标、结构化日志 | 🟡 中 |
| **前端网络层** | 原生 `fetch`，无重试/超时/取消机制 | 🟡 中 |
| **框架抽象** | 无声明式注册机制，CRUD 仍需手写页面 | 🟡 中 |
| **组件文档** | 无 Storybook，组件使用依赖口口相传 | 🟢 低 |

---

## 二、优化目标

### 2.1 总目标

将当前框架升级为**可独立部署、可插件化扩展、文档完善的中后台管理框架平台**。

### 2.2 量化指标

| 指标 | 现状 | 目标 |
|------|------|------|
| 全局异常覆盖率 | 0% | 100% |
| API 响应格式一致性 | 不一致 | 100% 统一包装 |
| 平台/业务代码隔离度 | 混合 | 物理隔离（独立目录/仓库） |
| 单元测试覆盖率 | ~30% | ≥70% |
| 容器化部署 | 无 | Dockerfile + docker-compose |
| CI/CD | 无 | GitHub Actions / GitLab CI |
| 前端请求失败自动重试 | 无 | 指数退避重试 |
| 文档完整度 | 架构/标准有文档 | 所有公共 API/组件有文档 |

---

## 三、分阶段路线图

### Phase 1：基础健壮性加固（2-3 周）

**目标**：消除运行期风险，统一 API 契约。

```
W1: 全局异常处理 + 统一响应格式
W2: 后端中间件补齐（日志/速率限制/请求ID）
W3: 前端网络层增强 + 测试补齐
```

#### 3.1.1 全局异常处理体系

- 创建 `app/core/exceptions.py` 定义平台级异常基类
- 在 `app/main.py` 注册全局异常处理器
- 统一响应格式：`{success: bool, code: string, message: string, data: T}`
- 移除所有 Endpoint 中的重复 `try/except` 代码

**预期效果**：后端 500 错误不再暴露堆栈，异常处理代码减少 70%。

#### 3.1.2 后端中间件

- **请求日志中间件**：记录 method/path/status/duration/request_id
- **速率限制**：基于 Redis 的 IP/用户级限流
- **请求 ID 注入**：每个请求分配唯一 trace_id，贯穿日志
- **CORS 配置集中化**：从硬编码改为配置驱动

#### 3.1.3 前端网络层重构

- 封装基于 `fetch` 的 `httpClient`，提供：
  - 超时控制（默认 10s，可配置）
  - 指数退避重试（默认 3 次）
  - 请求取消（AbortController）
  - 统一的错误码处理（401 自动跳转，429 提示限流）

#### 3.1.4 测试补齐

- 补充异常处理器的单元测试
- 补充中间件的集成测试
- 补充前端网络层的单元测试（MSW mock）

---

### Phase 2：平台/业务解耦（2-3 周）

**目标**：将 monitor 业务剥离，形成"平台核心 + 业务插件"架构。

```
W1: 目录重构 + 模块边界定义
W2: 插件注册机制设计 + monitor 业务迁移
W3: 前端路由/菜单动态化 + 权限码注册机制
```

#### 3.2.1 后端目录重构

```
backend/
  app/
    platform/          # 平台核心（不可裁剪）
      api/
      core/
      models/system/
      schemas/system/
      services/system/
      repositories/system/
    plugins/           # 业务插件（可裁剪）
      monitor/         # 监控业务插件
        api/
        models/
        services/
        repositories/
    main.py            # 平台启动 + 插件扫描
```

#### 3.2.2 插件注册机制

- 定义 `Plugin` 协议接口（注册路由、模型、菜单、权限码）
- `main.py` 启动时扫描 `plugins/` 目录，自动挂载激活的插件
- 插件可通过配置启用/禁用：`PLUGINS=["monitor"]`

#### 3.2.3 前端解耦

- 路由模块从静态导入改为动态注册
- 菜单/权限码从硬编码改为后端下发 + 插件声明
- `features/system/access.ts` 中的权限码列表改为运行时获取

---

### Phase 3：框架抽象与代码生成（3-4 周）

**目标**：提供声明式注册和代码生成能力，降低新模块开发成本。

```
W1-W2: Admin 注册机制（后端）
W3-W4: CRUD 页面代码生成器（前端）
```

#### 3.3.1 后端 Admin 注册机制

```python
# 示例：声明式注册
from platform.admin import register_admin

@register_admin(
    model=SystemUser,
    list_fields=["username", "display_name", "is_active"],
    filter_fields=["username", "is_active"],
    permissions=["system:user:view", "system:user:create", "system:user:update"],
)
class SystemUserAdmin:
    pass
```

- 自动注册 CRUD API Endpoint
- 自动关联权限码
- 自动生成 OpenAPI 文档

#### 3.3.2 前端 CRUD 代码生成器

```bash
# CLI 工具
npm run generate:crud -- \
  --model=Device \
  --api-path=/api/v1/devices \
  --output=src/views/monitor/device/list
```

生成内容：
- Vue 页面文件（列表 + 弹窗）
- API 调用文件
- Schema 配置文件（form/display/filter）
- 路由配置
- 权限码声明

#### 3.3.3 平台抽象边界文档更新

- 明确平台核心 API（不可覆盖）
- 明确插件扩展点（可覆盖/可扩展）
- 明确禁止修改的代码区域

---

### Phase 4：运维与工程化（2-3 周）

**目标**：具备生产环境部署和运维能力。

```
W1: 容器化 + 编排
W2: CI/CD + 自动化测试
W3: 监控告警 + 日志体系
```

#### 3.4.1 容器化

- `Dockerfile`（多阶段构建，前端静态资源由 Nginx 托管）
- `docker-compose.yml`（PostgreSQL + Redis + Backend + Nginx）
- `.dockerignore` 优化

#### 3.4.2 CI/CD

- GitHub Actions 工作流：
  - PR 触发：lint + type-check + unit-test
  - Merge 触发：build image + push registry
  - Tag 触发：deploy staging
- 前端：构建产物上传 CDN / OSS

#### 3.4.3 可观测性

- **指标**：Prometheus + FastAPI 指标中间件（请求数/延迟/错误率）
- **日志**：结构化 JSON 日志 + 日志轮转 + ELK / Loki 集成
- **追踪**：OpenTelemetry 分布式追踪（可选）
- **健康检查**：/health 扩展（数据库/Redis 连通性检查）

#### 3.4.4 前端工程化

- Storybook 组件文档
- Playwright E2E 测试（已有基础）
- Bundle 分析 + 代码分割优化

---

## 四、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 重构引入回归缺陷 | 🔴 高 | 每个 Phase 结束必须全量回归测试；保持向后兼容 |
| 业务耦合过深难以剥离 | 🟡 中 | 先定义边界，逐步迁移，不强求一次完成 |
| 团队学习成本 | 🟡 中 | 每 Phase 产出示例代码 + 内部培训 |
| 维护两套代码结构 | 🟢 低 | 一次性重构，旧结构在版本发布后立即废弃 |

---

## 五、验收标准

### Phase 1 验收

- [ ] 所有 API 返回统一格式，无裸 Pydantic 模型
- [ ] 任意异常（包括未预期异常）返回标准化错误响应
- [ ] 前端请求失败时自动重试，超时可控
- [ ] 单元测试覆盖率 ≥50%

### Phase 2 验收

- [ ] monitor 业务代码完全移入 `plugins/monitor/`
- [ ] 不加载 monitor 插件时，平台核心功能完整运行
- [ ] 新增一个测试插件可在 30 分钟内完成注册
- [ ] 前端权限码从后端动态获取

### Phase 3 验收

- [ ] 通过声明式注册，5 分钟内为一个 Model 生成完整 CRUD API
- [ ] 通过 CLI 生成器，10 分钟内生成前端 CRUD 页面
- [ ] 平台核心代码零业务耦合

### Phase 4 验收

- [ ] `docker-compose up` 一键启动完整环境
- [ ] PR 自动触发 CI，失败阻断合并
- [ ] /health 返回数据库/Redis 状态
- [ ] 所有 Base 组件有 Storybook 文档

---

## 六、附录：参考文档

- [01-architecture-plan.md](01-architecture-plan.md) — 原始架构规划
- [10-ui-standards/platform-abstraction-boundaries.md](10-ui-standards/platform-abstraction-boundaries.md) — 平台抽象边界原则
- [11-fastapiadmin-feature-gap-analysis.md](11-fastapiadmin-feature-gap-analysis.md) — FastAPI Admin 功能差距分析
- [12-fastapiadmin-migration-priority-roadmap.md](12-fastapiadmin-migration-priority-roadmap.md) — 迁移优先级路线图
