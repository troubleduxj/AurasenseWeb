# 框架平台 V2 优化方案与任务清单

> 本文档基于 V1 框架优化成果的深度分析，提出从"业务系统"向"可复用框架平台"演进的 V2 路线图。
> 目标：让新项目能在 1 天内基于本平台完成初始化并运行第一个自定义 Plugin。

---

## 1. V2 目标愿景

**一句话定义**：一个以 Plugin 为核心扩展单元的、前后端一体化的、Schema 驱动的低代码开发平台。

**核心指标**：

| 指标 | V1 现状 | V2 目标 |
|------|---------|---------|
| 新项目初始化时间 | 3-5 天（需大量删除/修改业务代码） | ≤ 1 天（脚手架一键生成） |
| 标准 CRUD 页面开发效率 | 半天/页（手写 API + 前端模板） | 30 分钟/页（模型 + Schema 配置） |
| 单元测试通过率 | 97% (77/79) | 100% |
| 集成测试覆盖率 | 0% | ≥ 60% |
| 第三方 Plugin 接入成本 | 不可行（源码耦合） | pip install 级别 |
| 前端 Vue Warn 数量 | 大量（props 不匹配） | 0 |
| 开箱即用页面 | 0（全是业务页面） | ≥ 5 个平台级页面（插件管理、系统监控等） |

---

## 2. 总体架构演进

```
V1: 单仓库单体业务系统
  ├─ backend/app/          ← 业务 + 平台混杂
  ├─ frontend/src/views/   ← 业务页面直接写死
  └─ docs/                 ← 设计规范与代码存在偏差

V2: 平台核心 + 业务插件 + 脚手架工具
  ├─ platform-core/        ← 纯框架底盘（用户/权限/菜单/配置/字典/审计/会话/Plugin）
  ├─ platform-cli/         ← 项目脚手架与 Plugin 生成器
  ├─ platform-docs/        ← 开发者文档站点
  ├─ device-monitor-plugin/ ← 原 monitor 业务独立为 Plugin
  └─ device-monitor-app/   ← 基于 platform-core + device-monitor-plugin 的成品应用
```

---

## 3. Phase 1：框架核心剥离（高优先级）

### 目标
将业务代码从平台底盘完全剥离，形成独立的 `platform-core` 仓库。

### 任务清单

#### B-V2-01: 创建 platform-core 仓库结构
- **描述**：从当前仓库提取框架无关代码，创建新的 `platform-core` 仓库
- **范围**：
  - `backend/app/platform/` → 保留
  - `backend/app/models/system/` → 保留（用户/角色/菜单/权限/配置/字典/审计/会话）
  - `backend/app/schemas/system/` → 保留（system 领域 schema）
  - `backend/app/services/system/` → 保留（system 领域服务）
  - `backend/app/api/v1/system_*.py` → 保留
  - `backend/app/core/` → 保留（配置/DB/安全/中间件/异常/日志）
  - `frontend/src/components/common/` → 保留
  - `frontend/src/composables/` → 保留
  - `frontend/src/store/` → 保留（排除 monitor 相关）
  - `frontend/src/router/` → 保留（排除 monitor 路由注册）
  - `frontend/src/layouts/` → 保留
  - `frontend/src/features/system/` → 保留
  - `frontend/src/views/system/` → 保留
- **排除**：
  - 所有 `monitor` 相关代码（模型/服务/API/前端页面/导航）
  - 设备监控专用种子数据（设备类型、字典、字典数据）
  - `docs/design-md/` 中的 monitor 设计参考
- **验收**：新仓库 `pytest` 能通过 system 领域全部测试

#### B-V2-02: 清理平台核心中的业务硬编码
- **描述**：移除 system 种子数据中 monitor 相关的默认值
- **具体**：
  - [`seed.py`](backend/app/services/system/seed.py) 中删除 `device_type`、`device_field_type` 等监控专用字典类型
  - `SYSTEM_DICT_TYPE_DEFINITIONS` 只保留通用字典（如 `yes_no`、`status` 等）
  - `SYSTEM_DICT_DATA_DEFINITIONS` 同步清理
  - 审计日志种子数据删除设备相关记录
- **验收**：`ensure_system_foundation()` 运行后，数据库中无 monitor 业务数据

#### B-V2-03: 提供平台默认页面设置
- **描述**：`page.settings` 配置应提供框架级默认值，避免新项目必须配置才能正常显示
- **具体**：
  - 修改 [`platformSettings.ts`](frontend/src/store/system/platformSettings.ts) 的 `createDefaultPageSettings()`
  - 所有页面默认 `header_mode: "default"`，`show_summary_cards: true`
  - 后端 `seed.py` 的 `page.settings` 默认值同步调整
- **验收**：删除数据库 `page.settings` 记录后，前端页面仍正常显示标题和统计卡片

#### B-V2-04: 创建 `platform-core` 的 `pyproject.toml`
- **描述**：将 platform-core 打包为可 pip install 的 Python 包
- **具体**：
  - 包名：`monitor-platform-core`
  - 暴露：`from monitor_platform_core import create_app`, `Plugin`, `AdminRegistry`
  - 包含 alembic 迁移脚本作为包数据
- **验收**：`pip install monitor-platform-core` 后，可在新项目中 `from monitor_platform_core import create_app`

---

## 4. Phase 2：业务 Plugin 化（高优先级）

### 目标
将原有 monitor 业务完整迁移为独立 Plugin，验证 Plugin 机制的真正可行性。

### 任务清单

#### B-V2-05: 创建 `device-monitor-plugin` 独立仓库
- **描述**：将 monitor 领域代码提取为符合 `Plugin` 协议的独立包
- **结构**：
  ```
  device-monitor-plugin/
  ├─ pyproject.toml
  ├─ src/
  │   └─ device_monitor_plugin/
  │       ├─ __init__.py          # MonitorPlugin 类定义
  │       ├─ models/              # Device, DeviceField, Telemetry 等模型
  │       ├─ schemas/             # Pydantic schemas
  │       ├─ services/            # 业务服务
  │       ├─ api/                 # FastAPI routers
  │       └─ seed.py              # 监控业务种子数据
  ├─ tests/
  └─ README.md
  ```
- **验收**：`pip install device-monitor-plugin` 后，在主项目中注册即可使用全部 monitor API

#### B-V2-06: Plugin 动态加载机制增强
- **描述**：支持通过 `pip` 安装的 Plugin 包，而非仅源码目录发现
- **具体**：
  - [`PluginRegistry.discover()`](backend/app/platform/plugin_registry.py:33) 增加 Entry Points 扫描：`pkgutil.iter_modules()` + `importlib.metadata.entry_points(group="monitor_platform.plugins")`
  - 支持 `pyproject.toml` 中声明：`[project.entry-points."monitor_platform.plugins"]
my_plugin = "my_plugin:MyPlugin"`
- **验收**：安装 `device-monitor-plugin` 后，主项目无需任何源码修改即可自动发现并加载

#### B-V2-07: Plugin 配置与生命周期隔离
- **描述**：每个 Plugin 应有独立的配置命名空间、数据库迁移路径和生命周期管理
- **具体**：
  - Plugin 配置通过 `PLUGIN_{NAME}_*` 环境变量注入
  - Plugin 模型迁移支持独立 Alembic branch：`alembic revision --branch-label monitor`
  - `on_startup` / `on_shutdown` 增加 async 支持
- **验收**：两个 Plugin 同时运行时，配置互不干扰，迁移独立执行

---

## 5. Phase 3：开发体验与工具链（高优先级）

### 目标
提供从初始化到部署的完整开发者体验，将复用门槛降到最低。

### 任务清单

#### F-V2-08: 创建 `create-monitor-platform` CLI 脚手架
- **描述**：类似 `create-vite` 的项目初始化工具
- **功能**：
  ```bash
  npx create-monitor-platform my-app
  # 交互式选择：
  # - 后端数据库（PostgreSQL / MySQL / SQLite）
  # - 前端 UI 库（当前 Vue3 + 或未来 React）
  # - 是否包含示例 Plugin
  # - 是否启用 Docker 部署
  ```
- **输出结构**：
  ```
  my-app/
  ├─ backend/          # 已配置好的 platform-core + 空 Plugin 目录
  ├─ frontend/         # 已配置好的前端壳 + 空视图目录
  ├─ docker-compose.yml
  ├─ .env.example
  └─ README.md
  ```
- **验收**：运行 `cd my-app && docker-compose up` 后，访问 `http://localhost` 可看到登录页和空管理后台

#### F-V2-09: CLI Plugin 生成器增强
- **描述**：扩展现有 CLI，支持一键生成前后端 Plugin 骨架
- **功能**：
  ```bash
  cd my-app
  npx monitor-platform-cli plugin:create order-management
  # 自动生成：
  # - backend/plugins/order_management/ (模型/服务/API/Plugin 类)
  # - frontend/src/views/order-management/ (列表页/表单 Schema)
  # - i18n 词条
  # - 基础测试文件
  ```
- **验收**：运行生成器后，无需手写代码即可在菜单中看到新 Plugin 的入口，并完成基础 CRUD

#### F-V2-10: 提供平台级开箱即用页面
- **描述**：框架核心应自带系统管理页面，而非仅提供组件
- **页面清单**：
  | 页面 | 功能 |
  |------|------|
  | 插件管理 | 查看已加载 Plugin 列表、版本、依赖关系、启用/禁用 |
  | 系统监控 | 查看 Prometheus 指标图表、健康状态、最近错误日志 |
  | 配置中心 | 可视化编辑 system_config_entries |
  | 审计查询 | 审计日志高级检索与导出 |
  | API 文档 | 内嵌 Swagger UI，按 Plugin 分组展示 |
- **验收**：新项目初始化后，登录即可看到上述 5 个系统级页面

#### F-V2-11: 前端组件库标准化与文档
- **描述**：将 Schema 组件体系发布为独立 npm 包
- **具体**：
  - 包名：`@monitor-platform/ui`
  - 包含：`SchemaFilterBar`, `SchemaDataTable`, `SchemaForm`, `SchemaCrudModal`, `SchemaListSection`, `SchemaDetailPanel`, `SchemaCatalogGrid`
  - 配套 Storybook 文档：每个组件的 Props、Slots、Events、使用示例
  - 设计令牌导出：CSS Variables / SCSS / Tailwind preset
- **验收**：第三方项目 `npm install @monitor-platform/ui` 后可直接使用组件

---

## 6. Phase 4：质量与可靠性（中优先级）

### 目标
消除已知缺陷，建立覆盖全链路的测试与监控体系。

### 任务清单

#### B-V2-12: 修复剩余测试失败
- **描述**：解决 `test_rate_limit_returns_429_envelope` 和 `test_metrics_endpoint`
- **根因分析**：
  - 速率限制测试：429 响应体格式可能与异常处理器返回的统一 envelope 不一致
  - Metrics 测试：Prometheus 端点可能缺少必要的 mock 或环境变量
- **验收**：`pytest tests/unit/` 全部通过

#### B-V2-13: 补充后端集成测试
- **描述**：覆盖关键业务链路
- **测试场景**：
  - `test_auth_flow_complete`：注册 → 登录 → 获取当前用户 → 刷新 token → 登出
  - `test_user_crud_with_roles`：创建用户 → 分配角色 → 更新 → 删除 → 验证权限失效
  - `test_plugin_lifecycle`：注册 Plugin → 验证路由加载 → 卸载 → 验证路由消失
  - `test_admin_auto_crud_end_to_end`：`@register_admin` 模型 → 自动 API 的完整 CRUD 测试
  - `test_rate_limit_enforced`：高频请求触发限流，验证 429 响应和 Retry-After 头
- **验收**：集成测试覆盖率 ≥ 60%

#### F-V2-14: 补充前端 E2E 测试
- **描述**：覆盖核心用户旅程
- **测试场景**：
  - `auth.spec.ts`（已有）：登录/登出
  - `user-management.spec.ts`：用户列表 → 新建 → 编辑角色 → 禁用 → 删除
  - `role-management.spec.ts`：角色列表 → 新建 → 分配菜单权限 → 验证菜单可见性
  - `plugin-pages.spec.ts`：Plugin 页面路由注册/注销 → 菜单响应
  - `platform-settings.spec.ts`：修改页面设置 → 验证标题/统计卡片显隐
- **验收**：Playwright E2E 全部通过，CI 中自动运行

#### B-V2-15: 性能基准测试
- **描述**：建立关键 API 的性能基线
- **场景**：
  - 自动 CRUD list 接口在 1万/10万/100万数据量下的响应时间
  - Plugin 注册在 10/50/100 个 Plugin 时的启动时间
  - 前端 Schema 渲染 1000 行数据的帧率
- **验收**：生成 `PERFORMANCE.md` 基线报告，作为后续回归依据

---

## 7. Phase 5：高级能力与生态（低优先级）

### 目标
构建多租户、插件市场和开发者生态，使平台具备 SaaS 化能力。

### 任务清单

#### B-V2-16: 多租户模型设计
- **描述**：在平台核心中预留租户隔离能力
- **具体**：
  - 核心表增加 `tenant_id` 字段（system_users, system_roles, system_menus, system_config_entries）
  - 提供 `TenantContext` 中间件，从 subdomain / header / JWT claim 中提取当前租户
  - 数据库层：支持单库多 Schema（PostgreSQL）或按租户分库
  - 超级管理员可跨租户管理
- **验收**：同一套代码部署后，不同 subdomain 看到完全隔离的数据

#### B-V2-17: Plugin 配置化热插拔
- **描述**：运行时启用/禁用 Plugin，无需重启服务
- **具体**：
  - 数据库增加 `system_plugins` 表：name, version, enabled, config
  - 管理界面提供开关，切换后动态加载/卸载路由
  - 卸载时清理对应菜单和权限（保留数据）
- **验收**：在插件管理页面点击"禁用 monitor"，前端菜单立即消失，API 返回 404

#### B-V2-18: 可视化 Form/Table Builder
- **描述**：在配置中心提供可视化界面生成 Schema
- **功能**：
  - 拖拽字段到画布，自动生成 `SchemaFormField[]` 和 `SchemaTableColumn[]`
  - 实时预览效果
  - 一键导出为 Vue 文件或 JSON 配置
- **验收**：非开发人员可通过界面配置出一个可用的 CRUD 页面

---

## 8. 任务总览与优先级矩阵

| 编号 | 任务 | Phase | 优先级 | 预估工时 | 阻塞项 |
|------|------|-------|--------|----------|--------|
| B-V2-01 | 创建 platform-core 仓库 | Phase 1 | P0 | 2d | - |
| B-V2-02 | 清理业务硬编码 | Phase 1 | P0 | 1d | B-V2-01 |
| B-V2-03 | 默认页面设置 | Phase 1 | P0 | 0.5d | - |
| B-V2-04 | platform-core PyPI 包 | Phase 1 | P1 | 1d | B-V2-01 |
| B-V2-05 | device-monitor-plugin 仓库 | Phase 2 | P0 | 2d | B-V2-01 |
| B-V2-06 | Plugin pip 加载机制 | Phase 2 | P1 | 2d | B-V2-05 |
| B-V2-07 | Plugin 配置隔离 | Phase 2 | P1 | 2d | B-V2-06 |
| F-V2-08 | create-monitor-platform CLI | Phase 3 | P0 | 3d | B-V2-01 |
| F-V2-09 | CLI Plugin 生成器 | Phase 3 | P1 | 2d | F-V2-08 |
| F-V2-10 | 开箱即用平台页面 | Phase 3 | P1 | 3d | B-V2-03 |
| F-V2-11 | UI 组件库 npm 包 | Phase 3 | P2 | 2d | - |
| B-V2-12 | 修复测试失败 | Phase 4 | P0 | 0.5d | - |
| B-V2-13 | 集成测试 | Phase 4 | P1 | 3d | B-V2-12 |
| F-V2-14 | E2E 测试 | Phase 4 | P1 | 3d | B-V2-13 |
| B-V2-15 | 性能基准 | Phase 4 | P2 | 2d | - |
| B-V2-16 | 多租户 | Phase 5 | P2 | 5d | B-V2-13 |
| B-V2-17 | 热插拔 | Phase 5 | P2 | 3d | B-V2-16 |
| B-V2-18 | 可视化 Builder | Phase 5 | P3 | 5d | F-V2-11 |

**合计：约 37.5 人日（不含 Phase 5）**

---

## 9. 里程碑定义

| 里程碑 | 包含任务 | 验收标准 |
|--------|----------|----------|
| **M1: 核心剥离完成** | B-V2-01 ~ B-V2-03 | platform-core 可独立运行，无 monitor 业务残留 |
| **M2: Plugin 验证完成** | B-V2-04 ~ B-V2-07 | device-monitor-plugin 可通过 pip 安装并接入平台 |
| **M3: 开发者体验就绪** | F-V2-08 ~ F-V2-10 | 新开发者 1 小时内完成环境搭建并创建第一个 Plugin |
| **M4: 质量基线达标** | B-V2-12 ~ B-V2-15 | 测试通过率 100%，集成覆盖 ≥ 60%，性能基线建立 |
| **M5: 平台 SaaS 化** | B-V2-16 ~ B-V2-18 | 支持多租户，Plugin 可热插拔，可视化 Builder 可用 |

---

## 10. 风险与应对

| 风险 | 影响 | 概率 | 应对措施 |
|------|------|------|----------|
| 业务剥离导致 DeviceMonitor 主线阻塞 | 高 | 中 | 采用"分支并行"策略：主线继续维护，platform-core 在独立分支演进，定期 rebase |
| Plugin 动态加载引入安全漏洞 | 高 | 低 | 增加 Plugin 签名验证机制，限制 Plugin 的导入路径和文件系统访问 |
| 多租户改造改动面过大 | 高 | 中 | 采用"渐进式"策略：先支持单库 tenant_id 隔离，再支持分库分表 |
| CLI 维护成本高 | 中 | 高 | CLI 保持最小可用，优先保证模板质量而非交互复杂度 |

---

## 11. 一句话总结

**V2 的核心命题不是加功能，而是做减法——把业务减出去，把底盘做硬，把开发者体验做透。**

当一个新的开发者能在 1 小时内跑起一个空平台，在 30 分钟内写出第一个自动 CRUD 的 Plugin，这个平台才真正具备了复用价值。
