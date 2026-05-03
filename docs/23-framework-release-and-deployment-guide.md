# 23-框架发布、部署与接入检查指南

> 文档目标：将当前框架从“工程项目可运行”进一步收口为“可长期复用、可稳定发布、可低心智接入”的平台底座。

---

## 1. 适用范围

本文档适用于以下三类场景：

- 框架版本发布前的统一检查
- 新环境部署或旧环境升级时的执行参考
- 新业务项目基于当前框架接入时的标准检查

---

## 2. 版本与发布策略

当前框架建议采用以下版本节奏：

### 2.1 版本号规则

沿用 `SemVer`：

- `MAJOR`：存在不兼容变更，需要迁移说明与升级窗口
- `MINOR`：向后兼容的新能力、新模块、新扩展协议
- `PATCH`：缺陷修复、样式修正、非破坏性优化

### 2.2 发布类型建议

| 类型 | 触发场景 | 要求 |
|------|----------|------|
| `PATCH` | 样式修复、测试补强、兼容性修正 | 更新 `CHANGELOG`，通过核心测试 |
| `MINOR` | 新平台能力、脚手架增强、共享组件扩展 | 更新文档、测试、迁移说明 |
| `MAJOR` | 生命周期重构、插件契约变更、路由/权限协议变更 | 必须提供升级路径与兼容说明 |

### 2.3 发布约束

- 不允许在没有 `CHANGELOG` 记录的情况下发布
- 不允许在未验证脚手架首启链路时发布
- 不允许在未跑核心冒烟回归时发布壳层/主题/导航重大改动

---

## 3. 发布检查清单

### 3.1 框架级必检项

- [ ] `backend` 单元测试通过
- [ ] `backend` 平台主链路集成测试通过
- [ ] `frontend` 构建通过
- [ ] `frontend` 壳层冒烟回归通过
- [ ] `packages/create-monitor-platform` 生成器测试通过
- [ ] 框架关键文档门禁通过
- [ ] `CHANGELOG.md` 已更新
- [ ] `docs/upgrade-guide.md` 已同步本次变更影响
- [ ] 若涉及菜单/权限/页面契约，已同步 `docs/plugin-development-guide.md`

### 3.2 推荐命令

```bash
# repo root
powershell -ExecutionPolicy Bypass -File scripts/run-framework-regression.ps1
node scripts/run-framework-regression.mjs
python scripts/check-framework-docs.py

# backend
cd backend
python -m pytest tests/unit/test_app_lifecycle.py tests/unit/test_plugin_contracts.py
python -m pytest tests/integration/test_platform_framework_flow.py tests/integration/test_system_workflows_api.py

# frontend
cd ../frontend
npm run build
npm run test:e2e:smoke

# scaffold
cd ../packages/create-monitor-platform
npm run test:plugin-generator
```

如需排查单段失败，可继续按上面的子命令分段执行；默认推荐优先使用仓库级脚本，保证框架验收口径一致。

当前 CI 也已开始复用这两条标准入口：

- `node scripts/run-framework-regression.mjs`
- `python scripts/check-framework-docs.py`

### 3.3 高风险变更附加检查

如果本次变更涉及以下内容，必须补充专项回归：

- 生命周期、调度器、插件启动顺序
- 壳层、主题、多语言、菜单、标签页
- 插件注册契约、页面元数据协议、前端导航映射
- 工作流、任务、通知、调度主链路

---

## 4. 部署环境矩阵

### 4.1 推荐环境分层

| 环境 | 用途 | 要求 |
|------|------|------|
| `dev` | 本地开发 | 允许使用内存 provider 与 demo 数据 |
| `test` | 自动化测试 / 联调 | 禁止不必要后台任务，保持生命周期可控 |
| `staging` | 发布前验证 | 尽量贴近生产，启用真实 provider 组合 |
| `prod` | 正式环境 | 禁止弱配置、禁止 wildcard CORS |

### 4.2 provider 组合建议

| 能力 | 开发环境 | 测试环境 | 生产环境建议 |
|------|----------|----------|--------------|
| Cache | `memory` | `memory` | `redis` |
| Task Queue | `memory` | `memory` / `redis` | `redis` |
| Event Bus | `memory` | `memory` / `redis` | `redis` |
| Storage | `local` | `local` | `s3` / `minio` |
| Notification | `in_app` | `in_app` | `in_app,email,webhook` |
| Webhook Delivery | `sync` | `sync` | `async` |

### 4.3 生命周期阶段开关建议

| 环境变量 | 开发 | 测试 | 生产 |
|----------|------|------|------|
| `DISABLE_SYSTEM_BOOTSTRAP` | 否 | 可选 | 否 |
| `DISABLE_PLUGIN_SYNC` | 否 | 可选 | 否 |
| `DISABLE_PLUGIN_MIGRATIONS` | 否 | 可选 | 否 |
| `DISABLE_PLUGIN_SEED` | 视情况 | 是 | 是 |
| `DISABLE_PLUGIN_STARTUP` | 否 | 可选 | 否 |
| `DISABLE_SCHEDULER` | 视情况 | 建议是 | 否 |

当前后端生命周期已按命名阶段解析并记录日志，默认会输出：

- `system_bootstrap`
- `plugin_sync`
- `plugin_migrations`
- `plugin_seed`
- `plugin_startup`
- `scheduler_startup`
- `scheduler_shutdown`
- `plugin_shutdown`

因此在测试或生产环境排查“为什么某个阶段没跑”时，可以直接从日志与阶段开关对照判断，而不再需要手工追代码分支。

---

## 5. 生产部署检查表

### 5.1 部署前

- [ ] 数据库备份已完成
- [ ] 本次版本对应迁移脚本已审核
- [ ] `.env` 已补齐新增变量
- [ ] CORS 未使用生产 wildcard
- [ ] 插件列表 `PLUGINS` 与目标环境一致
- [ ] 如启用 Redis / S3 / Webhook，连通性已验证

### 5.2 部署中

- [ ] 执行 `alembic upgrade head`
- [ ] 启动后端并确认生命周期日志正常
- [ ] 确认插件同步、迁移、启动顺序无异常
- [ ] 确认调度器仅在需要的环境启动
- [ ] 前端构建物与后端 API 版本匹配

### 5.3 部署后

- [ ] 登录成功
- [ ] 左侧菜单、多语言、主题切换正常
- [ ] 通知、标签页、弹窗等壳层主链路正常
- [ ] 插件管理、工作流、任务、调度主入口正常
- [ ] 首页 / Dashboard / 系统管理页可正常访问

---

## 6. 新项目接入检查表

### 6.1 项目初始化

- [ ] 复制 `backend/.env.example` 为 `.env`
- [ ] 确认数据库与 Redis 地址
- [ ] 确认 `PLUGINS` 初始列表
- [ ] 完成数据库迁移
- [ ] 完成管理员账号初始化

### 6.2 新业务模块接入

- [ ] 使用 `create-monitor-platform plugin:create <module-name>` 生成骨架
- [ ] 对照 `docs/24-framework-example-matrix.md`，先确认当前模块属于看板型、治理型、流程型还是首页入口型
- [ ] 为角色授予新模块权限码
- [ ] 补充模块 API 与页面实现
- [ ] 跑插件契约测试模板
- [ ] 跑前端导航契约测试模板

### 6.3 接入验收

- [ ] 新模块能在菜单中显示
- [ ] 页面路由可正常访问
- [ ] 中英文文案可正常切换
- [ ] 新模块不破坏首页 / Dashboard / 共享壳层
- [ ] 插件启停与迁移链路可运行

---

## 7. 推荐维护动作

- 每次 `MINOR` 发布后，更新本文件与 `upgrade-guide.md`
- 每次新增 provider、插件契约、脚手架能力时，更新 `README.md`
- 每次新增业务接入范式或示例页面时，回看 `docs/24-framework-example-matrix.md`
- 每次首页 / Dashboard / 壳层结构调整后，回看 `docs/21-framework-maturity-assessment.md` 的任务状态

---

## 8. 与成熟度任务的对应关系

| 任务 | 对应收口 |
|------|----------|
| `FND-08` | 建立发布检查清单、版本策略、部署检查与接入检查 |
| `FND-11` | 明确环境变量矩阵、provider 组合建议、部署环境差异 |
| `FND-10` | 为首页 / Dashboard 的平台默认实现提供治理语境 |
| `FND-13` | 为新业务接入提供统一的示例范式和验证入口 |
