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
frontend/src/api/my-plugin/
frontend/src/views/my-plugin/
backend/tests/unit/test_my_plugin_plugin.py
backend/tests/integration/test_my_plugin_workflow_example.py
frontend/src/features/my-plugin/__tests__/navigation.spec.ts
frontend/src/features/my-plugin/workflow-example.ts
frontend/src/features/my-plugin/__tests__/workflow-example.spec.ts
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
                "code": "my_plugin:root",
                "title": "My Plugin",
                "path": "/my-plugin",
                "route_name": "MyPluginRoot",
                "component": "layout/my-plugin",
                "icon": "plugin",
                "sort": 100,
                "permission_code": "my_plugin:view",
                "menu_type": "directory",
                "children": [
                    {
                        "code": "my_plugin:list",
                        "title": "My Plugin List",
                        "path": "/my-plugin/list",
                        "route_name": "MyPluginList",
                        "component": "my-plugin/index",
                        "icon": "plugin",
                        "permission_code": "my_plugin:view",
                        "menu_type": "page",
                        "sort": 1,
                    }
                ],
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
                "title_key": "myPlugin.pages.dashboard.title",
                "nav_title_key": "myPlugin.pages.dashboard.title",
                "nav_description_key": "myPlugin.pages.dashboard.description",
                "page_code": "MP",
                "permission_code": "my_plugin:view",
                "section_title_key": "myPlugin.section.title",
                "section_description_key": "myPlugin.section.description",
                "section_path": "/my-plugin/dashboard",
                "nav_icon": "plugin",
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
└── locales/             # 模块自带 i18n 文案
frontend/src/api/my-plugin/
└── index.ts             # API 请求封装
frontend/src/views/my-plugin/
└── index.vue            # 页面视图
```

### 3.1 navigation.ts

```typescript
import type { PluginRouteConfig } from "@/router/dynamic";

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "my_plugin",
  rootPath: "/my-plugin",
  pages: [
    {
      path: "list",
      name: "MyPluginList",
      titleKey: "myPlugin.pages.list.title",
      navTitleKey: "myPlugin.pages.list.title",
      navDescriptionKey: "myPlugin.pages.list.description",
      pageCode: "MP",
      permissionCode: "my_plugin:list:view",
      component: () => import("@/views/my-plugin/index.vue"),
      sectionTitleKey: "myPlugin.section.title",
      sectionDescriptionKey: "myPlugin.section.description",
      sectionPath: "/my-plugin/list",
      navIcon: "plugin",
    },
  ],
};

export const componentMap: Record<string, () => Promise<unknown>> = {
  MyPluginList: () => import("@/views/my-plugin/index.vue"),
};
```

这里的 `pluginRouteConfig` 与 `componentMap` 就是当前前端的最小接入契约：

- 后端 `register_pages()` 提供页面元数据
- 前端本地通过 `componentMap` 提供真实组件映射
- 运行时由动态路由装配逻辑将两者合并

### 3.2 模块多语言文案

推荐在 feature 内维护独立文案文件：

```
frontend/src/features/my-plugin/locales/zh-CN.ts
frontend/src/features/my-plugin/locales/en-US.ts
```

主应用会自动扫描 `features/**/locales/*.ts` 并合并到全局 `vue-i18n`，因此新增插件不需要手改全局 `frontend/src/i18n/messages/*.ts`。

### 3.3 工作流接入示例

当前脚手架还会额外生成：

```typescript
// frontend/src/features/my-plugin/workflow-example.ts
import { createWorkflowDefinition, createWorkflowInstance } from "@/api/system/workflows";
```

它的作用不是直接替代真实业务实现，而是提供一套最小接入参考：

- 如何约定当前模块的 `entity_type`
- 如何构造流程定义 payload
- 如何为业务记录创建流程实例
- 如何触发第一步流转

如果你的业务需要审批、工单流转、状态治理，建议先从这个 helper 改起，而不是重新手写一套接口拼装。

补充一点：当前脚手架默认生成页已经不是“只读占位页”，而是最小治理页闭环：

- 后端 `router.py` 默认提供内存级 `list/create/update` 示例接口
- 前端 `api/<module>/index.ts` 默认提供 `fetch/create/update` 三个最小请求封装
- 前端默认页里的 `SchemaCrudModal` 提交动作已经直接调用示例 API

因此推荐改造顺序是：

1. 先把 `backend/app/plugins/<plugin>/router.py` 中的示例内存数据替换为真实模型和持久化逻辑
2. 再把 `frontend/src/api/<plugin>/index.ts` 的 payload / response 调整为真实业务字段
3. 最后沿着共享页面骨架补真实筛选、表格列、表单字段与详情信息

### 3.4 首页工作台与 Dashboard 扩展约定

如果插件需要往框架工作台体系中追加内容，建议优先区分“首页个人工作台”与“Dashboard 看板中心”：

#### 首页 `home` surface

适合放入：

- 当前用户相关提醒
- 轻量待办
- 快捷入口
- 个人工作摘要

不适合放入：

- 大型图表
- 设备/业务总览看板
- 某个业务域的重统计模块

#### Dashboard surface

如果你的插件提供的是看板、趋势、统计、监测类内容，更推荐：

- 新增 `Dashboard` 下的业务看板页面
- 或注册到非 `home` 的 dashboard surface

也就是说：

- 首页偏“人”的入口
- Dashboard 偏“系统/业务”的看板

#### 实践建议

新增插件时请优先判断：

1. 这个模块是否与当前登录用户强相关  
   如果是，优先考虑 `home`
2. 这个模块是否主要展示图表、趋势、统计、业务态势  
   如果是，优先进入 `Dashboard`

如果拿不准，默认不要把复杂业务看板直接放进首页。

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

### 6.3 插件契约测试

建议新增或复用统一契约测试，至少校验：

- `register_permissions()` 返回非空且带命名空间的权限码
- `register_menus()` 的 `permission_code` 必须已声明
- `register_pages()` 必填字段齐全，且 `permission_code` 已在权限列表中声明

当前项目已提供示例测试：

```python
# backend/tests/unit/test_plugin_contracts.py
from app.platform.plugin_registry import registry
from tests.helpers.plugin_contracts import assert_plugin_contract


def test_loaded_plugins_follow_framework_contracts():
    assert registry.plugins
    for plugin in registry.plugins:
        assert_plugin_contract(plugin)
```

当前共享契约 helper 会额外校验这些容易漏掉的点：

- `page` 类型菜单的 `route_name` 必须能和 `register_pages()` 中的 `name` 对齐
- `page` 类型菜单的 `permission_code` 必须覆盖页面声明的权限码
- `directory/page` 菜单路径必须是绝对路径
- `register_pages()` 中的 `path` 必须是相对路径，`section_path` 必须是绝对路径

也就是说，未来插件如果只是“字段填了但菜单和页面对不上”，统一契约测试也会直接失败。

补充说明：

- 统一门禁 `backend/tests/unit/test_plugin_contracts.py` 当前默认执行“基础契约”校验，兼容历史插件与种子菜单并存的现状
- 脚手架生成的 `test_<plugin>_plugin.py` 会执行 `require_menu_page_alignment=True` 的强校验，确保新插件从第一天开始满足“菜单 / 页面 / 权限”三者对齐

使用脚手架 `plugin:create` 时，当前项目已经会自动生成：

- `backend/tests/unit/test_<plugin>_plugin.py`
- `frontend/src/features/<plugin>/__tests__/navigation.spec.ts`

推荐新增模块后先执行：

```bash
cd backend
python -m pytest tests/unit/test_my_plugin_plugin.py
python -m pytest tests/integration/test_my_plugin_api_smoke.py
python -m pytest tests/integration/test_my_plugin_workflow_example.py
python -m pytest tests/unit/test_framework_boundaries.py

cd ../frontend
npm run test:unit -- src/features/my-plugin/__tests__/navigation.spec.ts
npm run test:unit -- src/features/my-plugin/__tests__/workflow-example.spec.ts
```

如果模块还追加了首页 / Dashboard widget，提交前再自查一次：

- 是否误把业务看板塞进 `home`
- 是否误在 feature 内直接引用全局 `i18n/messages`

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
