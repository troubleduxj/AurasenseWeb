# create-monitor-platform

> AurasenseWeb 框架官方脚手架 CLI。

## 安装

```bash
npm install -g create-monitor-platform
```

## 使用

### 创建新项目

```bash
create-monitor-platform my-project
# 或
npx create-monitor-platform my-project
```

CLI 会引导你选择：
- 后端技术栈（FastAPI / 其他）
- 前端技术栈（Vue 3 + Vite）
- 是否包含示例插件

### 创建插件

```bash
cd existing-project
create-monitor-platform plugin:create my-plugin
```

这会在当前项目生成：
- `backend/app/plugins/my_plugin/` — 后端插件骨架（路由、权限、菜单、页面元数据）
- `backend/tests/unit/test_my_plugin_plugin.py` — 后端插件最小契约测试模板
- `backend/tests/integration/test_my_plugin_api_smoke.py` — 后端业务列表接口最小烟雾测试模板
- `backend/tests/integration/test_my_plugin_workflow_example.py` — 后端工作流接入示例测试模板
- `frontend/src/features/my-plugin/` — 前端 feature 骨架（导航、组件映射、独立 locales）
- `frontend/src/features/my-plugin/README.md` — 模块接入与升级说明
- `frontend/src/features/my-plugin/__tests__/navigation.spec.ts` — 前端动态路由契约测试模板
- `frontend/src/features/my-plugin/workflow-example.ts` — 前端工作流 helper 示例
- `frontend/src/features/my-plugin/__tests__/workflow-example.spec.ts` — 前端工作流 helper 测试模板
- `frontend/src/views/my-plugin/` — 最小可访问治理页，默认已接列表/新增/编辑闭环
- `frontend/src/api/my-plugin/` — 最小 CRUD API 封装

同时会自动：
- 将 `my_plugin` 追加到 `backend/.env` 与 `backend/.env.example` 的 `PLUGINS`
- 生成符合当前“后端驱动页面元数据 + 前端本地组件映射”契约的模块结构
- 生成独立的 `zh-CN` / `en-US` 文案文件，依赖主应用的 feature-locale 自动合并机制接入

### 生成结果说明

生成后的最小闭环包括：

- 后端 `register_routes()` / `register_permissions()` / `register_menus()` / `register_pages()`
- 后端插件最小契约测试模板
- 前端 `pluginRouteConfig` + `componentMap`
- 前端导航契约测试模板
- 后端业务接口 smoke 测试模板，默认覆盖 `list/create/update`
- 工作流 definition / instance helper 示例与前后端测试模板
- 最小治理页与示例 CRUD 接口
- 独立模块 i18n 文案
- 模块目录内的接入 README 与升级步骤提示

生成后仍需你完成两步：

1. 给某个角色授予新模块权限，例如 `${pluginName}:list:view`
2. 重启前后端开发服务，让插件发现、页面元数据和本地 feature 模块重新加载

如果要直接参考工作流接入，推荐先执行：

```bash
cd backend
python -m pytest tests/integration/test_my_plugin_api_smoke.py
python -m pytest tests/integration/test_my_plugin_workflow_example.py

cd ../frontend
npm run test:unit -- src/features/my-plugin/__tests__/navigation.spec.ts
npm run test:unit -- src/features/my-plugin/__tests__/workflow-example.spec.ts
```

## 模板结构

```
templates/
├── backend/          # 后端模板（FastAPI + SQLAlchemy）
├── frontend/         # 前端模板（Vue 3 + Vite）
├── sample-plugin/    # 示例插件
└── shared/           # 共享配置（docker-compose, .gitignore）
```

## 开发

```bash
cd packages/create-monitor-platform
npm install
npm link
```

## 许可证

MIT
