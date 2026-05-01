# 20-工作台首页架构方案

## 1. 背景与结论

当前 `HomeDashboard` 已从单纯的 Soybean/Fresh 首页，逐步演进为带主题适配的入口页。但从产品定位来看，首页不应继续被定义为“固定展示页”，而更适合作为用户登录后的“工作台”。

本系统定位是：

- 一个具备框架能力的管理平台
- 支持多业务插件挂载
- 支持权限、菜单、页面和主题体系动态扩展

因此首页最合理的职责边界不是：

- 完全属于框架的静态首页
- 完全属于某个业务插件的首页

而是：

**框架提供工作台骨架，插件提供工作台内容。**

这意味着：

- 首页路由、布局、编排机制、权限过滤、主题适配属于框架
- 首页上的摘要卡片、快捷入口、待办模块、业务概览由插件注册提供

这是后续最可持续、最适合平台化演进的方案。

---

## 2. 现状分析

### 2.1 当前首页实现特征

当前首页位于：

- [frontend/src/views/home/index.vue](D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/home/index.vue)

当前特点：

- 已具备基础欢迎区、指标卡、图表区
- 已支持 `fresh` 与 `industrial-blue` 主题分层
- 但内容仍是固定写死的运营看板式结构
- 指标语义与平台实际业务关联弱
- 无法根据角色、权限、插件动态变化

### 2.2 当前平台已有可复用能力

系统已经具备工作台化所需的基础设施：

- 插件注册与路由发现：
  - [frontend/src/router/dynamic.ts](D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/router/dynamic.ts)
- Home 插件独立入口：
  - [frontend/src/features/home/navigation.ts](D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/features/home/navigation.ts)
- 各业务插件已经具备：
  - 页面定义
  - 权限码
  - 菜单定义
  - 前端功能模块切分

这说明首页工作台改造不需要推翻现有插件体系，只需要在插件体系上新增“工作台卡片注册机制”。

---

## 3. 目标定义

## 3.1 产品目标

首页应成为：

- 用户登录后的第一工作界面
- 角色感知的任务入口
- 插件能力的汇聚面板
- 平台级通知、待办、快捷入口、业务摘要的统一容器

## 3.2 技术目标

首页工作台应具备：

- 插件可注册卡片
- 卡片可按权限过滤
- 卡片可按角色/场景控制显示
- 卡片支持排序、分组、尺寸声明
- 框架统一编排布局
- 支持主题切换
- 支持后续显隐、拖拽、个性化布局扩展

---

## 4. 推荐架构

## 4.1 总体模式

推荐采用三层结构：

### A. 框架层：Workbench Shell

职责：

- 首页基础布局
- 分区渲染
- 卡片网格编排
- 权限过滤
- 主题适配
- 最近访问/通知/收藏等平台通用能力

建议目录：

- `frontend/src/features/workbench/`

### B. 插件层：Workbench Widget Provider

职责：

- 注册业务卡片
- 提供卡片所需摘要数据
- 提供快捷入口
- 声明角色/权限/排序/尺寸

建议方式：

- 每个插件可选提供 `workbench.ts`

例如：

- `frontend/src/features/monitor/workbench.ts`
- `frontend/src/features/system/workbench.ts`
- `frontend/src/features/platform/workbench.ts`

### C. 用户层：Workbench Preference

职责：

- 记录用户是否隐藏某卡片
- 记录排序/分栏偏好
- 记录默认工作台布局

建议先做最小版：

- 本地存储优先
- 后续再接后端持久化

---

## 5. 信息架构建议

推荐把首页工作台分为 5 个固定区域：

### 5.1 顶部欢迎区

内容：

- 用户欢迎语
- 当前角色/组织
- 当前主题下的品牌氛围视觉
- 快捷操作入口

说明：

- 这部分更偏框架
- 由平台统一控制
- 不建议交给插件覆盖

### 5.2 平台级摘要区

内容：

- 通知未读数
- 待办数量
- 最近访问数量
- 收藏入口数量

说明：

- 属于框架提供的通用卡片

### 5.3 业务概览区

内容：

- 监测告警摘要
- 设备在线率
- 系统健康度
- 插件状态
- 业务模块关键 KPI

说明：

- 主要由插件注册
- 是首页最核心的动态区域

### 5.4 快捷入口区

内容：

- 最近访问
- 我的常用功能
- 收藏页面
- 高频业务入口

说明：

- 可混合框架与插件内容

### 5.5 消息与待办区

内容：

- 系统通知
- 告警待处理
- 审批/审计提醒
- 任务执行结果

说明：

- 与用户角色强相关
- 更适合列表卡片而非图表卡片

---

## 6. 职责边界建议

## 6.1 首页哪些部分应该属于框架

建议属于框架：

- 首页路由 `/home`
- 工作台布局容器
- 分区规范
- 卡片注册协议
- 权限过滤逻辑
- 最近访问
- 收藏/常用入口
- 通知中心摘要
- 用户布局偏好
- 主题适配

## 6.2 首页哪些部分应该由业务插件提供

建议由插件提供：

- 监测业务摘要卡
- 系统治理卡
- 平台监控卡
- 快速入口卡
- 模块 KPI 卡
- 列表型待办卡

## 6.3 不建议的做法

不建议：

- 每个插件都自己做一整页首页
- 首页视觉与内容完全写死在 `home/index.vue`
- 业务卡片直接耦合到 Home 组件内部
- 框架层直接 import 所有业务卡片实现

---

## 7. 前端实现建议

## 7.1 新增工作台卡片协议

建议新增类型：

```ts
export type WorkbenchWidgetArea =
  | "overview"
  | "business"
  | "shortcuts"
  | "tasks"
  | "insights";

export interface WorkbenchWidgetDefinition {
  key: string;
  plugin: string;
  title: string;
  area: WorkbenchWidgetArea;
  order?: number;
  width?: "sm" | "md" | "lg" | "full";
  permissionCode?: string;
  roles?: string[];
  enabled?: () => boolean;
  component: () => Promise<unknown>;
}
```

建议文件：

- `frontend/src/features/workbench/types.ts`

## 7.2 新增工作台注册中心

建议新增：

- `frontend/src/features/workbench/registry.ts`

职责：

- 注册 widget
- 发现各插件 `workbench.ts`
- 获取当前用户可见 widget
- 按区域和排序输出

## 7.3 新增工作台页面骨架

建议新增：

- `frontend/src/views/home/WorkbenchView.vue`

职责：

- 渲染欢迎区
- 渲染平台卡片
- 渲染插件卡片分区
- 按主题选择不同视觉密度

后续：

- 当前 `home/index.vue` 可逐步拆到 `WorkbenchView.vue`
- 原固定指标卡转为框架内置 widgets

## 7.4 插件侧工作台模块

每个插件可选提供：

- `frontend/src/features/<plugin>/workbench.ts`

例如监测插件：

```ts
export const monitorWorkbenchWidgets = [
  {
    key: "monitor-alarm-summary",
    plugin: "monitor",
    title: "告警概览",
    area: "business",
    order: 20,
    width: "md",
    permissionCode: "monitor:alarm:view",
    component: () => import("./widgets/AlarmSummaryWidget.vue"),
  },
];
```

## 7.5 推荐分区布局

建议初版布局：

- `overview`：固定 2-4 张平台摘要卡
- `business`：主内容区，支持 `md/lg/full`
- `shortcuts`：小卡片快捷入口
- `tasks`：列表卡片
- `insights`：趋势图、分析图、状态面板

---

## 8. 与主题系统的结合方式

首页工作台既然属于框架能力，就必须完全建立在主题系统之上。

建议：

- 框架统一提供工作台容器 token
- widget 尽量使用语义 token，不直接写死主题色
- industrial-blue 可有专属布局修饰层
- fresh 保持轻量、紧凑、简洁

建议新增 token 分类：

- `--workbench-hero-bg`
- `--workbench-widget-bg`
- `--workbench-widget-border`
- `--workbench-widget-shadow`
- `--workbench-highlight-bg`
- `--workbench-chart-surface`

这样后续首页不需要再在单页里做过多主题 if/else。

---

## 9. 角色化工作台建议

首页工作台不应所有人看到一样内容。

建议初版支持三类角色视图：

### 9.1 超级管理员

显示：

- 平台通知
- 系统监控
- 插件状态
- 会话治理
- 审计摘要
- 配置中心入口

### 9.2 监控/运维角色

显示：

- 告警概览
- 设备在线率
- 实时监控入口
- 数据源健康度
- 今日异常趋势

### 9.3 普通业务角色

显示：

- 最近访问
- 我的常用入口
- 与本人相关的待办/通知
- 业务插件注册的个人摘要卡

建议策略：

- 先由 `permissionCode` 过滤
- 再由插件可选提供 `roles` 或 `enabled()`

---

## 10. 数据来源建议

首页工作台的数据不建议由单个 Home API 一次性全包返回。

更合理的是：

- 每个 widget 自己请求自己的摘要数据
- 框架只负责壳层渲染与并发调度

优点：

- 插件边界清晰
- 不会出现 Home API 无限膨胀
- 新增业务卡片不需要改首页聚合后端

但为了控制请求数，建议：

- 高频平台摘要可做 `workbench/overview` 聚合接口
- 插件卡片摘要可由插件自管

---

## 11. 迁移方案

## 11.1 第一阶段：固定首页改造成框架工作台骨架

目标：

- 保留 `/home`
- 保留现有欢迎区
- 把固定卡片拆成 widget 概念

动作：

- 新增 `features/workbench`
- 新增 widget 注册中心
- `home/index.vue` 改造成工作台壳层

## 11.2 第二阶段：将当前首页固定内容拆为内置 widget

建议拆分为：

- `welcome-widget`
- `platform-summary-widget`
- `trend-widget`
- `channel-distribution-widget`

## 11.3 第三阶段：业务插件开始注册首页内容

优先接入：

- monitor
- system
- platform

## 11.4 第四阶段：支持用户个性化布局

例如：

- 隐藏卡片
- 拖拽排序
- 收藏入口
- 角色默认布局模板

---

## 12. 推荐目录结构

```text
frontend/src/features/workbench/
├── types.ts
├── registry.ts
├── composables/
│   ├── useWorkbenchWidgets.ts
│   └── useWorkbenchPreferences.ts
├── components/
│   ├── WorkbenchHero.vue
│   ├── WorkbenchSection.vue
│   ├── WorkbenchGrid.vue
│   └── WorkbenchWidgetHost.vue
└── widgets/
    ├── PlatformSummaryWidget.vue
    ├── RecentVisitsWidget.vue
    ├── FavoritesWidget.vue
    └── NotificationsWidget.vue
```

插件侧：

```text
frontend/src/features/monitor/
├── navigation.ts
├── workbench.ts
└── widgets/
    ├── AlarmSummaryWidget.vue
    ├── DeviceStatusWidget.vue
    └── RealtimeShortcutWidget.vue
```

---

## 13. 风险与注意点

### 13.1 首页失控变成“大杂烩”

风险：

- 插件越来越多后首页内容过多

控制方式：

- 区域分组
- 排序权重
- 每区域数量上限
- 用户可隐藏卡片

### 13.2 插件内容风格不统一

风险：

- 每个插件自带一套卡片风格

控制方式：

- 提供统一 Workbench widget UI 基座
- 限制插件只填内容，不自由定义壳层

### 13.3 请求数膨胀

风险：

- 首页同时请求多个 widget 数据

控制方式：

- 懒加载
- 可见区域优先
- 平台摘要聚合接口
- 缓存策略

### 13.4 权限逻辑分散

风险：

- widget 自己判断权限，逻辑不一致

控制方式：

- 框架层统一做 `permissionCode` 过滤
- 插件只补充特殊条件

---

## 14. 最终建议

建议正式把首页定位调整为：

**“平台工作台（Workbench）”，而不是“固定首页（Dashboard）”。**

最终形态应为：

- 框架拥有首页骨架
- 插件提供业务模块
- 用户按角色看到不同工作台
- 主题系统统一控制视觉
- 后续支持个性化布局

这条路线最符合当前系统的架构方向，也最适合后续插件化扩展。

---

## 15. 优化任务清单

### P0：架构落地

- [x] 新增 `features/workbench/types.ts`，定义 widget 协议
- [x] 新增 `features/workbench/registry.ts`，支持注册/发现工作台卡片
- [x] 将 `home/index.vue` 从固定页面重构为工作台壳层
- [x] 将当前首页固定内容拆分为框架内置 widgets

### P1：插件接入

- [x] 为 `monitor` 插件新增 `workbench.ts`
- [x] 为 `system` 插件新增 `workbench.ts`
- [x] 为 `platform` 插件新增 `workbench.ts`
- [x] 接入权限过滤与区域分组

### P1：视觉与主题

- [x] 为工作台新增专属语义 token
- [x] 统一 widget 外壳样式，限制插件自由发挥
- [x] 工业蓝/ Fresh 分别校准工作台视觉密度

### P2：用户体验增强

- [x] 最近访问卡片接入真实标签页/路由历史
- [x] 收藏常用入口机制
- [x] 支持用户隐藏卡片
- [x] 支持卡片排序持久化

### P2：数据与性能

- [x] 平台摘要能力聚合 API
- [x] widget 数据请求缓存策略
- [x] 首屏优先级与延迟加载方案

### P3：平台能力增强

- [x] 支持角色默认布局模板
- [ ] 支持管理员配置组织级默认工作台
- [ ] 支持插件声明卡片依赖与互斥关系

## 16. 当前落地状态补充

截至 2026-05-01，首页工作台已经完成第一阶段的主骨架落地，并进入“可运营、可继续扩展”的阶段：

- 已形成 `framework shell + plugin widgets` 的主页结构
- 已接入 `home / monitor / system / platform` 四组工作台卡片
- 已完成权限过滤、角色过滤、区域编排和基础排序
- 已补充分区标题、布局管理面板、本地显隐和顺序持久化
- 已接入框架级最近访问卡片，并开始记录真实路由访问轨迹
- 已抽出统一 `WorkbenchWidgetShell`，压缩多插件卡片重复头部与状态样式
- 已支持收藏当前页并在首页快捷区形成常用入口
- 已为多张 workbench 卡片接入轻量缓存，降低重复首屏请求
- 已为 workbench 引入首屏优先级和惰性加载占位能力
- 已为工作台新增专属语义 token，并接入 Fresh / 工业蓝预设
- 已支持基于当前用户角色/超管身份的推荐布局模板，并允许一键套用/恢复
- 已新增 `system/workbench/overview` 平台汇总接口，收口通知、会话治理、插件摘要与基础监控数据

当前仍建议继续推进的后续项：

- 支持管理员配置组织级默认工作台
- 支持插件声明卡片依赖与互斥关系
