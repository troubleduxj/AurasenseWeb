# 插件开发指南

> 本文档指导开发者如何为 AurasenseWeb 框架创建一个新的业务插件。

## 1. 快速创建

使用脚手架 CLI：

```bash
npx create-monitor-platform plugin:create my-plugin
```

这会在当前项目创建：

```
backend/app/plugins/my_plugin/
frontend/src/features/my-plugin/
```

## 2. 后端插件结构

```
backend/app/plugins/my_plugin/
├── __init__.py          # 导出 plugin 实例
├── models.py            # SQLAlchemy 模型（可选）
├── schemas.py           # Pydantic 模式（可选）
├── router.py            # FastAPI 路由（可选）
├── seed.py              # 数据种子（可选）
└── migration.py         # 数据迁移（可选）
```

### 2.1 最小可运行插件

```python
# backend/app/plugins/my_plugin/__init__.py
from app.platform.plugin import Plugin


class MyPlugin(Plugin):
    name = "my_plugin"
    version = "1.0.0"
    description = "My first business plugin"

    def register_routes(self, router):
        from .router import build_router
        router.include_router(build_router(), prefix="/my-plugin")


plugin = MyPlugin()
```

### 2.2 注册模型

```python
class MyPlugin(Plugin):
    ...

    def register_models(self):
        from .models import MyModel
        return [MyModel]
```

模型会在 Alembic 自动迁移和测试夹具中被识别。

### 2.3 注册权限

```python
class MyPlugin(Plugin):
    ...

    def register_permissions(self):
        return ["my_plugin:view", "my_plugin:edit"]
```

权限码会在启动时自动同步到数据库。

### 2.4 注册菜单

```python
class MyPlugin(Plugin):
    ...

    def register_menus(self):
        return [
            {
                "title": "My Plugin",
                "path": "/my-plugin",
                "icon": "box",
                "sort": 100,
                "permission_code": "my_plugin:view",
                "children": None,
            }
        ]
```

### 2.5 注册前端页面元数据

```python
class MyPlugin(Plugin):
    ...

    def register_pages(self):
        return [
            {
                "path": "dashboard",
                "name": "MyPluginDashboard",
                "navTitleKey": "myPlugin.dashboard.title",
                "navDescriptionKey": "myPlugin.dashboard.desc",
                "pageCode": "my-plugin-dashboard",
                "permissionCode": "my_plugin:view",
                "sectionTitleKey": "myPlugin.section.title",
                "sectionDescriptionKey": "myPlugin.section.desc",
                "sectionPath": "/my-plugin/dashboard",
                "navIcon": "dashboard",
            }
        ]
```

### 2.6 注册自动 CRUD

```python
from app.platform.admin import AdminConfig

class MyPlugin(Plugin):
    ...

    def register_admin_configs(self):
        from .models import MyModel
        return [
            AdminConfig(
                model=MyModel,
                list_fields=["id", "name", "status"],
                search_fields=["name"],
            ),
        ]
```

### 2.7 数据迁移

```python
class MyPlugin(Plugin):
    ...

    async def migrate(self, session):
        # 执行数据升级，例如：插入默认字典项
        pass

    async def rollback(self, session):
        # 回滚最近一次 migrate
        pass
```

迁移版本会自动记录到 `PlatformPluginState.migration_version`。

## 3. 前端插件结构

```
frontend/src/features/my-plugin/
├── navigation.ts        # 页面元数据与组件映射
├── api.ts               # API 请求封装
├── components/          # 业务组件
└── views/               # 页面视图
```

### 3.1 navigation.ts

```typescript
import type { PluginPageDefinition } from "@/router/dynamic";

export const myPluginPages: PluginPageDefinition[] = [
  {
    path: "dashboard",
    name: "MyPluginDashboard",
    component: () => import("./views/DashboardView.vue"),
    meta: {
      navTitleKey: "myPlugin.dashboard.title",
      permissionCode: "my_plugin:view",
    },
  },
];
```

## 4. 启用插件

在 `.env` 或环境变量中：

```bash
PLUGINS=monitor,my_plugin
```

重启后端即可加载。

## 5. 插件间依赖

```python
class MyPlugin(Plugin):
    name = "my_plugin"
    dependencies = ["monitor"]  # monitor 必须先加载
```

`PluginRegistry` 会自动拓扑排序，循环依赖会报错。

## 6. 调试与测试

### 6.1 单元测试

```python
# tests/unit/test_my_plugin.py
from app.plugins.my_plugin import MyPlugin

def test_my_plugin_registers_routes():
    p = MyPlugin()
    # 断言路由注册逻辑
```

### 6.2 集成测试

通过 `TestClient` 测试插件暴露的 HTTP 端点。

## 7. 发布插件

插件可以作为独立 Python 包发布：

```python
# setup.py
setup(
    entry_points={
        "monitor_platform.plugins": [
            "my_plugin = my_plugin:MyPlugin",
        ]
    }
)
```

安装后框架会自动通过 entry_points 发现插件。
