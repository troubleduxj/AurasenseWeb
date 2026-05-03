# 升级指南与兼容策略

> 本文档指导用户如何升级框架版本，以及框架的兼容性承诺。

## 1. 版本号规则

AurasenseWeb 采用 [SemVer](https://semver.org/)：

- **MAJOR**：不兼容的 API 变更（需要迁移）
- **MINOR**：向后兼容的新功能
- **PATCH**：向后兼容的缺陷修复

当前版本：`0.1.0`

## 2. 升级步骤

### 2.1 后端升级

```bash
cd backend
pip install -U monitor-platform-core
# 或从源码更新
git pull origin main
pip install -e ".[dev]"
```

### 2.2 数据库迁移

```bash
cd backend
alembic upgrade head
```

如果有插件迁移需要执行：

```bash
# 通过 API 触发（需管理员权限）
curl -X POST /api/v1/system/plugins/{plugin_name}/migrate \
  -H "Authorization: Bearer $TOKEN"
```

### 2.3 前端升级

```bash
cd frontend
npm update @monitor-platform/ui
npm install
npm run build
```

### 2.4 升级后建议验证

```bash
# repo root
powershell -ExecutionPolicy Bypass -File scripts/run-framework-regression.ps1

# backend
cd backend
python -m pytest tests/unit/test_app_lifecycle.py tests/unit/test_plugin_contracts.py
python -m pytest tests/integration/test_platform_framework_flow.py tests/integration/test_system_workflows_api.py

# frontend
cd ../frontend
npm run build
npm run test:e2e:smoke
```

建议在升级验证时优先执行仓库级回归脚本；若失败，再按 backend / frontend / scaffold 分段定位。

## 3. 配置变更日志

### v0.1.0 → v0.2.0（示例）

| 变更类型 | 说明 | 影响 |
|----------|------|------|
| 新增 | `TASK_QUEUE_PROVIDER` 环境变量 | 可选，默认 `memory` |
| 新增 | `EVENT_BUS_PROVIDER` 环境变量 | 可选，默认 `memory` |
| 废弃 | `REDIS_URL` 用于缓存时建议改用 `CACHE_REDIS_URL` | 旧值仍兼容 |

## 4. 兼容性策略

### 4.1 向后兼容承诺

- **MINOR/PATCH**：不破坏现有插件的 `register_*` 接口签名
- **MAJOR**：会提前在 `docs/migration/` 中发布迁移指南

### 4.2 废弃机制

废弃的 API 会保留至少一个 MAJOR 版本，并输出 `DeprecationWarning`。

### 4.3 数据兼容

- 数据库 schema 变更通过 Alembic 迁移脚本管理
- 插件自定义表由插件自行管理迁移

## 5. 迁移检查清单

升级前建议按以下清单检查：

- [ ] 阅读对应版本的 `CHANGELOG.md`
- [ ] 在 staging 环境执行 `alembic upgrade head`
- [ ] 运行全量测试套件 `pytest tests/unit tests/integration`
- [ ] 验证插件 `migrate` 是否正常执行
- [ ] 检查自定义配置项是否被废弃或更名
- [ ] 验证首页、Dashboard、系统管理页与插件主链路
- [ ] 验证多语言、主题切换、标签页与通知壳层交互

## 6. 回滚策略

若升级后出现问题：

1. 停止应用
2. 回退代码到上一版本
3. 执行 `alembic downgrade -1`（如果数据库已升级）
4. 对受影响插件执行 `rollback`
5. 重启应用

## 7. 获取帮助

- 查看框架复用化台账：`docs/18-framework-reuse-tracking.md`
- 查看能力缺口文档：`docs/17-framework-capability-gap.md`
- 查看发布与部署检查表：`docs/23-framework-release-and-deployment-guide.md`
- 提交 Issue 到项目仓库
