# Workbench / Dashboard Widget 示例手册

> 目标：说明首页工作台卡片、Dashboard 看板卡片应该如何注册、如何归属、如何避免再次把业务看板塞回首页。

---

## 1. 适用范围

本文档用于指导：

- 新增首页 widget
- 新增 Dashboard widget
- 新增插件看板扩展
- 判断一个 widget 应该注册到 `home` 还是 `dashboard-*`

---

## 2. 当前核心机制

相关文件：

- `frontend/src/features/workbench/types.ts`
- `frontend/src/features/workbench/registry.ts`
- `frontend/src/features/workbench/composables/useWorkbenchWidgets.ts`
- `frontend/src/features/**/workbench.ts`

当前 widget 通过每个 feature 自己导出：

```ts
export const workbenchWidgets: WorkbenchWidgetDefinition[] = [...]
```

随后由 registry 自动发现并注册。

---

## 3. Surface 选择规则

### `home`

只适合：

- 欢迎卡片
- 最近访问
- 收藏入口
- 通知与待办
- 快捷入口
- 个人摘要

不适合：

- 大型图表
- 业务总览
- 设备态势
- 监控曲线

### `dashboard-system`

适合：

- 系统运行指标
- 平台健康
- 插件状态
- 系统监控摘要

### `dashboard-device`

适合：

- 设备在线率
- 告警趋势
- 设备分类
- 业务域看板

---

## 4. 首页 widget 注册示例

参考文件：

- `frontend/src/features/home/workbench.ts`
- `frontend/src/features/system/workbench.ts`
- `frontend/src/features/workbench/workbench.ts`

示例：

```ts
import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "system-notification-summary",
    plugin: "system",
    title: "通知摘要",
    surface: "home",
    area: "tasks",
    order: 210,
    width: "lg",
    priority: 40,
    permissionCode: "system:notification:view",
    component: () => import("./widgets/SystemNotificationSummaryWidget.vue"),
  },
];
```

推荐理解：

- `surface` 决定页面归属
- `area` 决定在同一个 surface 内的分区
- `order` 决定排序
- `width` 决定布局宽度

---

## 5. Dashboard widget 注册示例

当插件要提供看板能力时，优先注册到 dashboard surface，而不是 `home`。

示例：

```ts
import type { WorkbenchWidgetDefinition } from "@/features/workbench/types";

export const workbenchWidgets: WorkbenchWidgetDefinition[] = [
  {
    key: "device-online-trend",
    plugin: "monitor",
    title: "设备在线率趋势",
    surface: "dashboard-device",
    area: "business",
    order: 120,
    width: "full",
    priority: 60,
    permissionCode: "monitor:dashboard:view",
    component: () => import("./widgets/MonitorDeviceStatusWidget.vue"),
  },
];
```

推荐原则：

- 图表型 widget 默认优先进 `dashboard-*`
- 不要因为“首页好看”就把它放回 `home`

---

## 6. 首页与 Dashboard 的判断口诀

可以直接用这组判断：

1. 这个 widget 是不是围绕“当前登录用户”？
   如果是，优先 `home`
2. 这个 widget 是不是主要展示图表、趋势、统计、监测态势？
   如果是，优先 `dashboard-*`
3. 这个 widget 是否即使用户不处理也不影响首页主任务？
   如果是，通常不该进入首页第一屏

一句话：

- 首页偏“入口”
- Dashboard 偏“看板”

---

## 7. 注册时的最小约束

当前代码层已具备第一层防线：

- `WorkbenchWidgetSurface` 类型已写明职责注释
- 如果注册成 `surface: "home"` 且 `area: "business"`，registry 会给出开发期警告

这意味着虽然目前不是硬阻断，但框架已经开始主动提醒：

- 不要把业务看板重新塞回首页

---

## 8. 推荐写法

### 首页推荐 area

- `overview`
- `shortcuts`
- `tasks`

### Dashboard 推荐 area

- `overview`
- `business`
- `insights`

如果一个 widget 放在 `home + business`，通常应该先停下来重新判断。

---

## 9. 当前最适合参考的实际模块

首页类参考：

- `frontend/src/features/home/workbench.ts`
- `frontend/src/features/system/workbench.ts`
- `frontend/src/features/workbench/workbench.ts`

看板类参考：

- `frontend/src/views/dashboard/system.vue`
- `frontend/src/views/dashboard/device.vue`

---

## 10. 后续建议

如果后续继续推进 `FND-10` / `FND-12`，建议下一阶段补：

- 插件声明式 Dashboard 注册示例
- 多看板分组示例
- 角色默认 Dashboard 配置示例

这会让 widget 体系更接近正式平台协议，而不只是前端约定。
