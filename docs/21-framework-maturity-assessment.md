# 基础框架成熟度评估与收口任务清单

> 文档目标：回答“当前系统是否已经具备后续项目直接复用的底层基础框架能力”，并给出下一阶段面向长期复用与生产推广的收口任务。

---

## 1. 结论摘要

截至 `2026-05-02`，当前系统已经具备作为**内部后续项目直接复用底座**的能力，且不再只是“项目模板”，而是具备以下特征的真实框架：

- 有统一的前端壳层、主题体系、导航、标签页、多语言与页面骨架。
- 有统一的后端认证、权限、菜单、插件、任务、调度、审计、配置与工作流能力。
- 有明确的平台层与业务插件层边界，新增业务模块不需要反复重建系统外壳。
- 有一定的测试与文档基础，核心链路已不再依赖“人工记忆式维护”。

当前最合理的定位是：

- 作为**团队内部新项目复用底座**：`可以直接投入使用`
- 作为**多项目长期演进的平台框架**：`基本成立，但仍需一轮工程化收口`
- 作为**跨团队标准化推广框架**：`可试点，不建议在未补齐收口项前大规模扩散`

一句话结论：

**这套系统已经具备“后续项目直接复用”的能力，但距离“长期稳定、低心智负担、跨团队可推广”的标准框架，还差最后一轮工程化与规范化收口。**

---

## 2. 评估范围与依据

本次评估主要基于以下内容：

- `backend/` 当前平台层、系统管理、插件机制、工作流与调度实现
- `frontend/` 当前布局壳层、主题系统、动态导航、共享组件体系
- `packages/ui` 与 `packages/create-monitor-platform` 的可复用能力
- `docs/18-framework-reuse-tracking.md` 既有复用台账
- `docs/plugin-development-guide.md`、`docs/framework-architecture.md` 等平台文档
- 最近一轮工作流交付验证结果：
  - 工作流页已接入前端并可访问
  - 工作流核心接口、权限、实例流转与历史记录链路已闭环
  - `backend/tests/integration/test_system_workflows_api.py` 已通过
  - `backend/tests/unit/test_workflow_engine.py` 已通过

---

## 3. 当前成熟度判断

### 3.1 综合评级

| 维度 | 当前判断 | 说明 |
|------|----------|------|
| 内部项目复用能力 | `优秀` | 可作为新项目起盘底座直接复用 |
| 平台能力完整度 | `较强` | 已覆盖认证、权限、插件、任务、调度、工作流、主题等关键底座能力 |
| 业务解耦程度 | `较好` | 平台层与插件层已基本分离，但仍存在少量默认实现与工程入口耦合 |
| 工程化成熟度 | `中上` | 已有测试和文档，但自动化回归与生命周期标准化仍需加强 |
| 对外推广成熟度 | `中等` | 可试点，但还不适合无约束地横向扩散 |

### 3.2 推荐结论

| 场景 | 结论 |
|------|------|
| 你自己的后续同类项目 | `推荐直接复用` |
| 团队内部多个项目并行孵化 | `推荐复用，但先补齐收口项` |
| 作为公司级统一开发平台推广 | `建议完成收口任务后再推广` |

---

## 4. 已具备的框架能力

### 4.1 平台壳层与前端基础能力

- 统一的 `AppLayout` 壳层结构
- 多主题能力，且主题已从“局部换色”进化到共享设计令牌体系
- 左侧菜单、Header、面包屑、标签页、页面容器具备统一交互
- 多语言切换链路已接回菜单与导航
- 系统管理页面正在持续回归共享组件体系，避免继续散页化

### 4.2 后端平台基础能力

- JWT 认证、RBAC、菜单权限、系统基础数据初始化
- 插件注册、启停、迁移、页面元数据挂载
- 任务队列、事件总线、缓存、存储等平台抽象
- 调度器与数据库持久化任务定义
- 工作流状态机引擎、实例流转、历史记录、权限过滤
- 审计、配置、会话、API Key、通知等系统侧能力

### 4.3 扩展与复用能力

- 已形成“平台层 + 业务插件层”的主结构
- 新业务功能可按插件化思路持续挂载
- `packages/ui` 已沉淀为共享 UI 包
- `create-monitor-platform` 已具备脚手架基础
- 文档已覆盖架构、插件、升级、主题、页面规范等关键方向

### 4.4 当前已证明可复用的事实

- 主题系统经历了多轮跨页面适配与回归，不再是单页演示能力
- 首页/工作台、系统管理、平台页、通知等共享组件已被真实业务页面反复验证
- 工作流功能已经从后端能力演进到前端可操作页面，不再只是“预留接口”
- 测试环境对调度器重复启动问题已完成兜底，说明框架开始具备处理复杂生命周期问题的能力

---

## 5. 仍然欠缺的“标准框架化”能力

下面这些不是“能不能用”的阻塞项，而是“能不能长期稳、多人用、反复复用”的关键收口项。

### 5.1 生命周期标准化还不彻底

当前后端仍使用 FastAPI `on_event`，虽然不影响使用，但说明应用启动、插件启动、调度器启动、测试环境隔离这几层仍未完全标准化。

这类问题的风险不在今天，而在未来：

- 新增更多平台能力后，startup/shutdown 更容易相互影响
- 测试、开发、生产三种运行上下文可能再次出现行为不一致
- 对后续插件生态和平台长期演进不够稳

### 5.2 复用入口还不够“低心智负担”

虽然已经有脚手架和插件机制，但“新增一个完整业务模块”的路径还不够一键化。

理想状态应该是：

- 一条命令生成后端插件骨架
- 同时生成前端 feature、菜单、权限码、页面模板、API 模板、测试模板
- 业务开发者更多是在填充业务，而不是重新拼装平台契约

### 5.3 自动化回归还不够覆盖“框架主链路”

当前已有不错的单元测试与部分集成测试，但要成为真正的底层框架，还需要补足以下回归维度：

- 登录 -> 菜单 -> 页面 -> 权限 -> 标签页 的前端主链路冒烟
- 主题切换、多语言切换、菜单折叠的壳层稳定性回归
- 插件启停、迁移、工作流、任务调度这些平台特性的组合回归
- 新项目脚手架生成后的首启链路持续校验

### 5.4 框架边界还可以继续收紧

虽然平台与业务已经分层，但还需要进一步固化：

- 哪些能力一定属于平台层
- 哪些页面只能走共享组件母版
- 哪些复杂页面允许跳出母版但必须复用底层组件
- 哪些默认数据、默认菜单、默认首页逻辑不能继续进入核心层

这不是代码洁癖，而是为了防止未来项目复用时再次“把一个业务项目演化成多个业务项目的混合体”。

### 5.5 运维与发布规范仍偏“工程项目”而非“标准框架”

当前已经具备一定文档基础，但若要长期复用，还应进一步补齐：

- 环境变量矩阵与配置建议
- 升级步骤与兼容策略
- 版本发布节奏
- 生产部署检查表
- 新业务项目接入检查表

---

## 6. 收口任务清单

### 6.1 必做项

这些任务完成后，框架可以更有把握地进入“长期复用底座”阶段。

| ID | 任务 | 优先级 | 当前状态 | 目标 |
|----|------|--------|----------|------|
| `FND-01` | 将 `backend/app/main.py` 生命周期从 `on_event` 迁移到 `lifespan` | `P0` | `已完成` | 消除生命周期弃用告警，统一启动/关闭链路 |
| `FND-02` | 拆分应用启动阶段：系统种子、插件同步、插件迁移、调度器启动分别收口 | `P0` | `接近完成` | 开发、测试、生产三套上下文行为一致且可控 |
| `FND-03` | 建立框架级前端冒烟回归：登录、菜单、多语言、主题、标签页、弹窗 | `P0` | `已完成` | 每次改壳层和主题都能快速发现全局回归 |
| `FND-04` | 建立平台能力组合回归：插件管理、工作流、任务、调度、权限主链路 | `P0` | `已完成` | 平台能力不再只靠局部手工验证 |
| `FND-05` | 完成“新增业务模块”脚手架命令，自动生成前后端最小闭环 | `P0` | `接近完成` | 业务开发者一条命令即可起新模块 |
| `FND-06` | 梳理并固化平台层 / 插件层 / 页面层抽象边界 | `P0` | `接近完成` | 后续新增页面不再反复打破共享体系 |

### 6.2 建议项

这些任务不是交付阻塞项，但会显著提升复用效率和长期可维护性。

| ID | 任务 | 优先级 | 当前状态 | 目标 |
|----|------|--------|----------|------|
| `FND-07` | 为脚手架新增“最小业务插件示例”与“工作流接入示例” | `P1` | `接近完成` | 新项目参考成本更低 |
| `FND-08` | 建立框架发布检查清单与版本策略文档 | `P1` | `已完成` | 每次升级和跨项目复用更稳 |
| `FND-09` | 增加插件契约测试模板 | `P1` | `接近完成` | 新插件接入时自动校验菜单、权限、页面元数据契约 |
| `FND-10` | 建立系统首页/工作台的“平台默认实现”与“业务覆写机制” | `P1` | `部分完成` | 避免首页继续在框架层与业务层之间摇摆 |
| `FND-11` | 补齐环境变量说明、部署矩阵、可替换 provider 使用说明 | `P1` | `已完成` | 运维与部署成本更低 |
| `FND-12` | 对共享组件增加 usage demo 或 story 式文档 | `P1` | `接近完成` | 减少页面开发时的试错成本 |

### 6.3 可选增强项

这些任务属于“把框架做得更像产品”，适合在核心收口后逐步推进。

| ID | 任务 | 优先级 | 当前状态 | 目标 |
|----|------|--------|----------|------|
| `FND-13` | 建立框架级示例项目矩阵 | `P2` | `接近完成` | 展示监控、台账、审批等不同业务接入方式 |
| `FND-14` | 为前端共享组件建立可视化演示站 | `P2` | `已完成` | 提升 UI 复用效率 |
| `FND-15` | 引入更完整的 CI 质量门禁 | `P2` | `接近完成` | 将构建、测试、冒烟、文档检查标准化 |
| `FND-16` | 建立平台诊断页或开发者调试页 | `P2` | `接近完成` | 提升排障效率 |

---

## 7. 推荐执行顺序

建议按下面顺序推进，而不是并行摊大饼：

1. 先完成 `FND-01`、`FND-02`  
   先把后端生命周期和启动链路收稳。
2. 再完成 `FND-03`、`FND-04`  
   让框架具备“改完敢发”的基本回归保障。
3. 再推进 `FND-05`、`FND-06`  
   把复用方式和抽象边界真正固化下来。
4. 最后补 `FND-07` ~ `FND-12`  
   提升跨项目复制效率和团队协作体验。

---

## 8. 最终验收标准

当以下条件全部满足时，可以把当前系统明确定位为“长期复用的底层基础框架”：

- 新项目可通过脚手架生成，并在最少改动下直接首启成功。
- 新增业务模块可通过命令或模板一键生成前后端最小闭环。
- 平台层与业务插件层边界清晰，核心层不再继续混入业务默认逻辑。
- 前端壳层、主题、多语言、菜单、标签页、弹窗等共享能力有稳定冒烟回归。
- 插件、权限、工作流、任务、调度等平台能力有稳定的组合回归。
- 生命周期、启动链路、测试链路统一，开发/测试/生产行为一致。
- 文档能支撑新成员或新项目在较低沟通成本下接入和扩展。

---

## 9. 当前建议

如果你的目标是：

- **尽快用这套系统承接下一个项目**  
  现在已经可以开始。

- **把它沉淀成你自己的长期平台底座**  
  建议以本文件中的 `FND-01` ~ `FND-06` 作为下一阶段主线。

- **让更多团队无门槛直接复用**  
  先完成必做项，再考虑大范围推广。

---

## 10. 一句话判断

**当前系统已经具备“后续项目直接复用”的底层基础框架能力；下一步不再是“从 0 到 1 建框架”，而是“把已经成型的框架收口成长期稳定可复制的平台产品”。**

---

## 11. 最近进展

### 2026-05-02

- `FND-01` 已完成：后端应用生命周期已从 FastAPI `on_event` 迁移为 `lifespan`。
- `FND-02` 已推进首轮：启动链路已拆为系统引导、插件启动、调度器启动、调度器关闭、插件关闭等独立阶段函数。
- 测试环境下的 `DISABLE_SCHEDULER` 机制继续保留，确保工作流与系统集成测试在生命周期切换后仍可稳定执行。
- `FND-03` 已启动：新增 `frontend/e2e/framework-shell.spec.ts`，覆盖登录后壳层、多语言、主题页、标签页、工作流弹窗等框架级冒烟链路。
- `FND-04` 已启动：新增 `backend/tests/integration/test_platform_framework_flow.py`，覆盖系统访问、插件路由、工作流入口、插件状态等平台主链路。
- `FND-02` 继续推进：新增 `DISABLE_SYSTEM_BOOTSTRAP`、`DISABLE_PLUGIN_SYNC`、`DISABLE_PLUGIN_MIGRATIONS`、`DISABLE_PLUGIN_SEED`、`DISABLE_PLUGIN_STARTUP` 等阶段开关，应用启动流程从“整体开/关”升级为“分阶段可控”。
- `FND-02` 已补生命周期顺序测试 `backend/tests/unit/test_app_lifecycle.py`，验证 `lifespan` 启停顺序与阶段编排保持稳定。
- `FND-03` 继续推进：Playwright 默认项目调整为 Chromium，并新增 `npm run test:e2e:smoke` 作为框架壳层稳定回归入口。
- `FND-03` 冒烟范围已扩至主题保存、侧栏收起、通知面板、标签关闭、工作流弹窗等高频壳层动作。
- `FND-04` 组合回归已覆盖 `/system/access`、`/system/plugins/routes`、`/system/plugins`、`/system/workflows`、`/system/tasks`、`/system/scheduled-jobs`、`/system/configs?category=theme` 等平台主入口。
- `FND-05` 已启动并完成首轮落地：`packages/create-monitor-platform` 的 `plugin:create` 已升级为当前框架契约下的业务模块生成器，可自动生成后端插件骨架、前端 feature 导航与组件映射、最小页面、API 封装、独立 i18n 文案，并尝试将插件名追加到 `backend/.env(.example)` 的 `PLUGINS` 配置。
- 前端 i18n 已补充 feature-locale 自动合并能力，支持 `frontend/src/features/**/locales/*.ts` 按模块接入，减少新增业务模块时对全局 i18n 文件的侵入性修改。
- `FND-05` 继续推进：新增 `backend/tests/unit/test_plugin_contracts.py` 作为插件最小契约门禁，开始将“脚手架生成结果”和“运行时插件契约”纳入自动校验闭环。
- `FND-05` 再次推进：`plugin:create` 已开始自动生成后端插件契约测试模板与前端导航契约测试模板，新增业务模块后不再需要手工补第一层测试骨架。
- `FND-09` 已推进首轮：脚手架输出与插件开发指南已补齐“生成后先跑什么测试”的明确路径，新增模块的第一层契约回归开始具备标准入口。
- `FND-06` 继续推进：`docs/framework-architecture.md` 已补充“平台层 / 插件层 / 页面层”边界规则与禁止项，`docs/plugin-development-guide.md` 已同步更新当前真实扩展契约示例。
- `FND-07` 已推进首轮：`plugin:create` 已开始自动生成前端工作流 helper 示例、前端工作流单测模板、后端工作流集成示例测试模板，并在最小页面中展示当前模块的工作流实体类型与流转路径参考。
- 前端 i18n 已增加轻量单测入口，可直接回归 feature-locale 深度合并逻辑，避免后续新增模块时再次破坏全局消息树。
- `FND-08` 已完成：新增 `docs/23-framework-release-and-deployment-guide.md`，补齐版本策略、发布检查清单、生产部署检查表与新项目接入检查表；`docs/upgrade-guide.md` 已同步升级后验证建议。
- `FND-10` 已推进：`docs/22-home-dashboard-governance-plan.md` 已沉淀首页与 Dashboard 的双入口治理方案，首页当前已收敛到个人工作台，Dashboard 已承接系统看板能力；`frontend/src/features/workbench/types.ts`、`frontend/src/features/workbench/registry.ts`、`docs/framework-architecture.md` 与 `docs/plugin-development-guide.md` 已补充 surface 规则与首页 / Dashboard 扩展边界说明。
- `FND-11` 已完成：`README.md` 与 `docs/23-framework-release-and-deployment-guide.md` 已补齐环境变量矩阵、provider 组合建议、生命周期阶段开关建议与部署环境差异说明。
- `FND-12` 已继续推进：在 `docs/10-ui-standards/` 下新增 `component-usage-recipes.md`、`system-page-recipes.md`、`workbench-dashboard-recipes.md`，分别覆盖共享组件速查、系统管理标准页面组合方式，以及首页 / Dashboard widget 注册与归属判断，组件规范开始从“原则说明”升级为“可直接照着落地的示例手册”。
- `FND-03` 本轮继续推进：`frontend/e2e/framework-shell.spec.ts` 已补充首页工作台、Dashboard 系统看板、主题页、通知面板、标签页与工作流弹窗的串联冒烟覆盖，开始把近期首页 / Dashboard 收口结果纳入壳层稳定性保护范围。
- `FND-04` 本轮继续推进：`backend/tests/integration/test_platform_framework_flow.py` 已补充 `/dashboard/system` 菜单可见性与 `/system/workbench/overview` 聚合接口断言，平台组合回归开始覆盖首页工作台与系统看板共用的数据主链路。
- `FND-03` 已继续加固：前端 smoke 已补充 `/dashboard/device` 页面访问、首页与看板往返、标签数量变化等链路，并改为基于当前主题页真实状态切换密度选项，避免默认配置变化导致壳层回归误报。
- `FND-04` 已继续加固：后端组合回归已确认 `/dashboard/device` 菜单在权限树中可见，同时保持 `/system/plugins/routes` 仅校验真实后端插件暴露页面，前后端关于“本地 feature 路由 vs 后端插件路由”的契约边界开始明确稳定。
- `FND-03` / `FND-04` 已增加统一验收入口：新增 `scripts/run-framework-regression.ps1`，将后端平台主链路回归、前端构建、前端壳层 smoke 与脚手架生成器回归收敛为仓库级执行脚本，框架发布与升级验证开始具备一致的标准命令。
- `FND-09` 本轮继续推进：新增 `backend/tests/helpers/plugin_contracts.py` 共享契约断言 helper，统一门禁开始复用同一套插件契约规则；脚手架生成的 `test_<plugin>_plugin.py` 已切换到 `require_menu_page_alignment=True` 的强校验，开始强制新插件满足“菜单 / 页面 / 权限”三者对齐。
- `FND-12` 本轮小步推进：`docs/10-ui-standards/component-usage-recipes.md` 已补充“脚手架生成模块如何替换为共享 CRUD / 详情 / 工作流组合”的最小落地路径，组件手册与业务模块生成器开始形成连续使用链路。
- `FND-12` 本轮继续推进：脚手架默认生成页已从“自定义卡片占位”升级为共享组件骨架，默认带 `SchemaFilterBar`、`SchemaListSection`、`SchemaCrudModal`、`SchemaDetailModal` 与工作流说明区；同时新增 `docs/10-ui-standards/plugin-page-upgrade-recipes.md`，开始把“生成模块 -> 落业务页面”的实际步骤文档化。
- `FND-06` 本轮继续推进：新增 `docs/10-ui-standards/framework-boundary-review-checklist.md`，将平台层 / 插件层 / 页面层边界整理为可评审清单；同时新增 `backend/tests/unit/test_framework_boundaries.py`，开始对“feature 不得直接引用全局 i18n message”与“home surface 不得承载 business widget”执行轻量自动审计，边界规则首次从文档原则进入框架回归。
- `FND-02` 本轮继续推进：`backend/app/main.py` 已将生命周期阶段进一步收敛为“命名阶段 + 启用条件 + 跳过原因”的解析结构，新增 `get_lifecycle_stage_statuses()` 统一描述当前运行上下文下的阶段矩阵；`backend/tests/unit/test_app_lifecycle.py` 已补充阶段状态断言，生命周期行为开始从“分阶段可控”升级为“分阶段可解析、可验证、可审计”。
- `FND-05` 本轮继续推进：`plugin:create` 已新增后端业务接口 smoke 测试模板 `test_<plugin>_api_smoke.py` 与 feature 目录内的 `README.md` 接入说明，CLI 输出也开始直接提示模块升级路径；新增业务模块后，开发者获取“生成结果 -> 如何验证 -> 下一步怎么接业务”的成本进一步降低。
- `FND-07` 本轮继续推进：`plugin:create` 默认生成页已从“只读示例列表”升级为“最小 CRUD + 工作流接入示例”闭环，后端 `router.py` 现带 `list/create/update` 示例接口，前端 `api/<module>/index.ts` 与默认页提交逻辑已直接接通最小新增编辑流程；脚手架 smoke、CLI next steps、README 与插件开发指南已同步纳入这条升级路径。
- `FND-15` 本轮已推进：新增跨平台仓库级回归入口 `scripts/run-framework-regression.mjs` 与关键文档门禁 `scripts/check-framework-docs.py`；`.github/workflows/ci.yml` 已收敛为“文档门禁 + 后端质量 + 带真实后端启动的框架回归 + Docker 构建”链路，开始将构建、测试、冒烟与关键文档检查纳入统一 CI 质量门禁。
- `FND-16` 本轮已推进：新增平台诊断页 `frontend/src/views/platform/diagnostic-center.vue`，复用 `health`、`system/workbench/overview`、`system/plugins`、`system/scheduled-jobs`、`system/tasks` 与 `system/configs` 现有接口，聚合健康检查、关键运行信号、插件摘要、调度摘要与排障入口；同时已接入 `platform` 导航与中英文多语言文案，平台层开始具备统一的诊断 / 排障入口。
- `FND-13` 本轮已推进：新增 `docs/24-framework-example-matrix.md`，按“运行看板型 / 台账治理型 / 审批流转型 / 平台运维型 / 个人工作台型”沉淀框架级示例接入矩阵，并补充“如何选范式、优先复用哪些能力、先跑哪些验证”的统一说明，开始把新模块接入方式从经验判断收口为框架文档资产。
- `FND-14` 本轮已推进：新增平台级共享组件演示页 `frontend/src/views/platform/component-showcase.vue`，接入 `platform` 导航与中英文多语言，并新增 `docs/25-shared-component-showcase-guide.md` 说明其定位；当前已开始把“组件手册”升级为“可访问、可交互、可直接照着落地的页面样板”。
- 当前已验证通过：
  - `backend/.venv/Scripts/python -m pytest tests/unit/test_app_lifecycle.py tests/integration/test_platform_framework_flow.py tests/integration/test_system_workflows_api.py tests/unit/test_workflow_engine.py`
  - `backend/.venv/Scripts/python -m pytest tests/unit/test_plugin_contracts.py`
  - `backend/.venv/Scripts/python -m pytest tests/integration/test_platform_framework_flow.py`
  - `cd frontend && npm run test:e2e:smoke`
  - `cd packages/create-monitor-platform && npm run test:plugin-generator`
  - `cd frontend && npm run test:unit -- src/i18n/__tests__/index.spec.ts`
  - `cd frontend && npm run build`
  - `python scripts/check-framework-docs.py`
