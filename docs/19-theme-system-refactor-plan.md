# 主题系统重构方案

> 状态：执行中（主干已完成，收口中）  
> 日期：2026-04-30  
> 范围：`frontend` + `packages/ui`  
> 关联文档：
> - `docs/15-theme-system-design.md`
> - `docs/theme-system-optimization-plan.md`
> - `docs/10-ui-standards/theme.md`

---

## 1. 文档目的

> 说明：本文档已从“纯实施方案”同步为“方案 + 当前执行状态”文档。  
> 当前整体完成度可按 `约 99%` 评估：主链路重构已落地，剩余主要是浏览器内真实页面暗色验收、页面级回归测试与截图基线补充。

本文档不是重新定义主题系统的设计方向，而是基于当前已落地代码，给出一版更贴近实施的重构方案。

本次重构重点解决以下问题：

1. 主题状态来源分散，缺少唯一真相源
2. 应用启动时未真正以后端主题配置为准
3. 自定义主题参数持久化不完整
4. 兼容层与运行时主题并存，存在双源维护风险
5. 设置页与主题引擎耦合过深
6. 缺少针对启动流程和跨层联动的集成测试

---

## 2. 当前实现概览

### 2.1 当前主链路

当前主题主链路如下：

```text
ThemeProvider
  └─ useTheme()
      ├─ localStorage 读取用户偏好
      ├─ matchMedia 监听系统深色模式
      └─ applyTheme() 注入运行时 CSS 变量

平台主题设置页
  └─ platformSettingsStore.theme
      ├─ 读取后端 theme.settings
      └─ 保存 mode / preset / primary_hue / allow_user_override
```

### 2.2 当前优点

当前实现已经具备较好的底子：

1. 已形成运行时 CSS Variable 主题引擎
2. 已具备预设注册、主题预览、导入导出等能力
3. 已建立语义化 Token、布局 Token、组件 Token 分层思路
4. 已保留 legacy alias，迁移策略相对温和

### 2.3 当前核心问题

#### P0：状态源不唯一

`useTheme()` 在多个位置被直接调用，可能形成多个独立主题实例：

- `frontend/src/main.ts`
- `packages/ui/src/theme/ThemeProvider.vue`
- `frontend/src/layouts/AppLayout.vue`
- `frontend/src/views/platform/theme-settings.vue`

结果：

1. 同一个页面内存在多个 watcher 和系统主题监听器
2. 主题状态在概念上是全局单例，但实现上是多实例
3. 后续接入后端配置、权限控制、租户主题时容易失控

#### P0：应用启动未以平台配置为准

虽然 `platformSettingsStore` 能读取后端 `theme.settings`，但 `ThemeProvider` 在应用启动时没有真正消费这份配置。

结果：

1. 首次进入应用时，主题更像依赖默认值或本地缓存
2. 平台级主题配置无法稳定控制全局首屏
3. 存在首屏主题闪烁和配置优先级不清的问题

#### P1：配置模型不完整

主题设置页支持修改：

- `mode`
- `preset`
- `hue`
- `saturation`
- `allowUserOverride`

但后端当前只稳定保存：

- `mode`
- `preset`
- `primary_hue`
- `allow_user_override`

结果：

1. `saturation` 刷新后会丢失
2. `density` 只存在于主题引擎层，不在平台配置层
3. 主题配置模型与 UI 能力不对齐

#### P1：兼容层仍然承担了过多主题职责

`legacy-tokens.css` 当前不只是最小 fallback，还保留了大量完整主题变量。

结果：

1. 形成“运行时主题 + fallback 主题”双源
2. 改动主题时容易只改一处
3. 首屏 fallback 视觉和运行时视觉可能长期漂移

#### P1：设置页直接操纵引擎细节

当前设置页直接调用：

- `generateTokens`
- `applyPreview`
- `removePreview`
- `applyTheme`

并且直接写 DOM style。

结果：

1. 页面层与引擎层耦合太深
2. 后续如果重构引擎接口，设置页改动面会很大
3. 主题能力难以被其他页面或插件复用

---

## 3. 重构目标

本轮重构不追求一次性推翻重做，而是聚焦五个结果：

1. 建立唯一主题状态源
2. 明确平台配置、本地偏好、系统主题三者优先级
3. 让主题配置模型与前端能力对齐
4. 收敛 fallback/alias/legacy 层的职责
5. 补齐启动链路和主题联动测试

对应的最终原则如下：

### 原则一：全局只有一个主题实例

所有页面、布局、设置页都消费同一个 Provider 中的主题上下文，不再各自创建 `useTheme()` 新实例。

### 原则二：平台配置优先，用户偏好受策略控制

主题优先级统一为：

```text
平台主题配置 > 用户本地覆盖（如允许） > 默认主题
```

其中：

- `mode = auto` 时再解析系统 `prefers-color-scheme`
- `allow_user_override = false` 时，localStorage 不得覆盖平台主题

### 原则三：主题配置模型前后端统一

平台主题配置应至少统一为：

```json
{
  "mode": "light | dark | auto",
  "preset": "industrial-blue | fresh | contrast | ...",
  "density": "compact | default | comfortable",
  "brand": {
    "hue": 215,
    "saturation": 0.85
  },
  "allow_user_override": true
}
```

### 原则四：fallback 只负责启动兜底，不再承担完整主题定义

`legacy-tokens.css` 或其替代文件只保留：

1. reset/base 样式
2. 极少量首屏 fallback token
3. 不再作为完整主题系统的第二套来源

### 原则五：页面层不直接掌控引擎

设置页只操作主题状态和预览 API，不直接依赖底层 token 生成实现细节。

---

## 4. 目标架构

### 4.1 目标链路

```text
backend theme.settings
  └─ platformSettingsStore
      └─ ThemeBootstrap / ThemeProvider
          ├─ 解析平台配置
          ├─ 判断是否允许用户覆盖
          ├─ 合并 localStorage 偏好
          ├─ 解析系统深色模式
          └─ 产出唯一 theme context
              ├─ useThemeContext()
              ├─ applyTheme()
              └─ applyPreview()
```

### 4.2 推荐模块拆分

#### `packages/ui/src/theme`

- `themeEngine.ts`
  - 只负责 token 生成、主题注入、预览应用
- `themeState.ts`
  - 负责全局主题状态、优先级计算、持久化策略
- `ThemeProvider.vue`
  - 负责提供全局上下文
- `useThemeContext.ts`
  - 只读取 Provider 中的单例主题上下文
- `storage.ts`
  - 负责 localStorage 读写
- `resolver.ts`
  - 负责平台配置 + 用户偏好 + 系统模式的合并解析

#### `frontend/src`

- `store/system/platformSettings.ts`
  - 只负责拉取/保存平台配置
- `views/platform/theme-settings.vue`
  - 只负责编辑与展示
- `theme/bootstrap.ts`
  - 负责应用启动时加载平台主题并初始化 Provider

---

## 5. 推荐实施方案

### Phase 1：状态收敛

状态：`已完成`

目标：先把主题从“多实例”收敛成“全局单实例”。

#### 改造点

1. 删除 `frontend/src/main.ts` 中独立的 `useTheme()` 初始化调用
2. 保留 `ThemeProvider` 作为唯一主题入口
3. 新增 `useThemeContext()`，所有消费方改从上下文读取
4. `AppLayout.vue`、`theme-settings.vue` 不再直接创建新主题实例

#### 预期结果

1. 全局只存在一个主题状态对象
2. 切换主题时只有一条状态链路
3. 后续接平台配置不再分叉

---

### Phase 2：启动链路重构

状态：`已完成主路径`

目标：应用启动时真正以平台主题配置为准。

#### 改造点

1. 新增 `ThemeBootstrap` 或在 `ThemeProvider` 中接入异步初始化逻辑
2. 启动时先读取 `platformSettingsStore.theme`
3. 解析 `allow_user_override`
4. 如允许覆盖，再合并 localStorage
5. 最终一次性调用 `applyTheme()`

#### 推荐优先级计算

```text
if (!allow_user_override) {
  finalTheme = platformTheme
} else {
  finalTheme = merge(platformTheme, userLocalPreference)
}
```

其中：

- `mode=auto` 时根据 `matchMedia` 转成 `isDark`
- `preset` 不存在时回退 `industrial-blue`
- 自定义 `brand.hue/saturation` 不存在时回退预设默认值

#### 预期结果

1. 首屏主题来源可解释
2. 平台主题可以稳定控制默认视觉
3. “平台策略”和“用户偏好”职责分明

---

### Phase 3：配置模型统一

状态：`已完成`

目标：让设置页能力、前端状态、后端结构一致。

#### 改造点

1. 扩展 `ThemeSettings` 类型
2. 后端 `theme.settings` 存储结构升级
3. 将 `saturation` 纳入配置保存
4. 将 `density` 纳入平台配置
5. 兼容旧结构：
   - `primary_hue` 兼容迁移到 `brand.hue`
   - 缺失 `brand.saturation` 时回退 `0.85`

#### 推荐新类型

```ts
export interface ThemeBrandSettings {
  hue?: number;
  saturation?: number;
}

export interface ThemeSettings {
  mode?: ThemeMode;
  preset?: string;
  density?: "compact" | "default" | "comfortable";
  brand?: ThemeBrandSettings;
  allow_user_override?: boolean;
}
```

#### 预期结果

1. 刷新后主题编辑结果不丢失
2. 主题配置具备可扩展性
3. 平台配置和主题引擎参数一一对应

---

### Phase 4：页面层解耦

状态：`已完成主路径，局部待收口`

目标：让主题设置页从“直接操作引擎”转为“调用受控能力”。

#### 改造点

1. 在主题上下文中提供标准化 API：
   - `setMode`
   - `setPreset`
   - `setDensity`
   - `setBrand`
   - `previewTheme`
   - `clearPreview`
   - `commitTheme`
2. 设置页不再直接写 `el.style.setProperty`
3. 预览容器能力下沉到 `packages/ui`
4. 让设置页更多像表单页，而不是主题引擎装配页

#### 预期结果

1. 页面代码更薄
2. 引擎接口更稳定
3. 后续插件也能复用主题编辑能力

---

### Phase 5：兼容层收敛

状态：`已完成主路径`

目标：从“双源主题”回到“单源主题 + 启动 fallback”。

#### 改造点

1. 将 `legacy-tokens.css` 拆成：
   - `base.css`
   - `theme-fallback.css`
2. `theme-fallback.css` 仅保留最小必需变量
3. 逐步移除页面和组件里的硬编码 fallback 色值
4. 明确 alias 层只放在 theme engine 内部

#### 预期结果

1. 主题定义来源单一
2. fallback 不再与正式主题长期漂移
3. 后续维护成本下降

---

### Phase 6：测试与回归补齐

状态：`部分完成`

目标：让主题系统可安全演进。

#### 需要新增的测试

1. 单元测试
   - 主题配置解析优先级
   - localStorage 覆盖策略
   - `allow_user_override` 行为
   - `brand.hue/saturation` 归一化

2. 集成测试
   - 启动时应用后端主题
   - 刷新后保留用户偏好
   - `auto` 模式响应系统深浅切换
   - 主题设置页保存后全局生效
   - 预览开关恢复原样

3. 可视回归
   - 默认主题
   - dark 模式
   - fresh/contrast 等其他预设

---

## 6. 数据兼容与迁移策略

### 6.1 旧配置兼容

旧结构：

```json
{
  "mode": "auto",
  "preset": "industrial-blue",
  "primary_hue": 215,
  "allow_user_override": true
}
```

新结构：

```json
{
  "mode": "auto",
  "preset": "industrial-blue",
  "density": "default",
  "brand": {
    "hue": 215,
    "saturation": 0.85
  },
  "allow_user_override": true
}
```

### 6.2 兼容规则

1. 读取时优先读新结构
2. 若不存在 `brand.hue`，回退 `primary_hue`
3. 若不存在 `brand.saturation`，回退默认值 `0.85`
4. 若不存在 `density`，回退 `default`
5. 保存时统一写新结构

---

## 7. 风险与控制措施

### 风险一：主题初始化改造引入首屏闪烁

控制措施：

1. 分阶段保留现有 fallback
2. 首先完成启动链路测试
3. 必要时在 `index.html` 放入极简首屏主题脚本

### 风险二：旧页面依赖 legacy token，迁移时出现样式回退

控制措施：

1. alias 层保留一个完整迭代周期
2. 先收敛状态，再收敛 token
3. 不在同一阶段同时大规模改结构和改视觉

### 风险三：设置页功能在重构过程中短暂失效

控制措施：

1. 先提供兼容 API 再切换页面实现
2. 保留导入/导出与预览功能的回归测试
3. 先改内部逻辑，不先改交互

---

## 8. 验收标准

当以下条件全部满足时，本轮主题系统重构可以视为完成：

1. [x] 应用运行时只存在一个主题上下文实例
2. [x] 主题首屏初始化以平台配置为准
3. [x] `allow_user_override` 能真实影响本地覆盖行为
4. [x] `hue / saturation / density` 都能正确保存与恢复
5. [ ] 设置页不再直接操作底层 DOM style 与 token 生成细节
6. [x] fallback 文件只承担启动兜底职责
7. [ ] 关键主题切换与保存流程具备自动化测试覆盖

当前说明：
- 第 5 项未完全闭环：设置页已经通过 `useThemeContext()` 使用 `previewTheme / clearPreview / commitTheme` 主能力，但本地预览容器仍在页面内用 `el.style.setProperty(...)` 写入预览 token。
- 第 7 项未完全闭环：主题核心单测、Provider 单测与构建验证已通过，但页面级联动测试、可视回归测试与截图基线尚未补齐。

---

## 9. 优化任务清单

### P0：必须先做

- [x] 收敛主题入口，移除多处 `useTheme()` 独立实例
- [x] 新增 `useThemeContext()`，统一从 Provider 消费主题状态
- [x] 重构主题启动流程，让 `platformSettingsStore.theme` 参与初始化
- [x] 明确平台配置与 localStorage 的优先级规则
- [x] 让 `allow_user_override` 真正生效

### P1：建议紧接着做

- [x] 升级 `ThemeSettings` 结构，补齐 `density`
- [x] 将 `primary_hue` 迁移为 `brand.hue`
- [x] 增加 `brand.saturation` 持久化
- [x] 为旧配置增加兼容读取逻辑
- [x] 将设置页改为调用受控的主题上下文 API
- [x] 提供统一的 `previewTheme / clearPreview / commitTheme` 能力

补充说明：
- 设置页全局主题预览/提交链路已切到受控 API。
- 但页面内独立预览容器仍保留局部 style 注入，用于同页静态缩略预览，这部分属于“页面层彻底不碰预览 token”目标的残余尾项。

### P2：中期治理

- [x] 拆分 `legacy-tokens.css` 为 `base.css` 和最小 `theme-fallback.css`
- [x] 收敛 alias/legacy token 的职责边界
- [x] 清理页面层分散的颜色 fallback
- [x] 梳理布局层与组件层仍依赖旧 token 的位置
- [x] 补齐 `density` 在布局与组件层的实际消费

补充说明：
- 本阶段主路径已完成。
- 仍建议在后续收口中再做一次全文检索，继续减少极少量旧短名消费点与特殊交互 override。

### P3：质量保障

- [x] 增加主题解析优先级单元测试
- [x] 增加 `allow_user_override` 单元测试
- [ ] 增加平台主题启动集成测试
- [ ] 增加主题设置页保存联动测试
- [x] 增加预览恢复测试
- [ ] 增加主要预设的可视回归测试

当前验证状态：
- [x] `themeEngine.spec.ts`
- [x] `useTheme.spec.ts`
- [x] `ThemeProvider.spec.ts`
- [x] `frontend` build
- [x] `packages/ui` build

### 可选增强项

- [ ] 增加主题配置版本号，便于后续迁移
- [ ] 支持租户级主题覆盖
- [ ] 支持插件注册预设时声明可编辑能力
- [ ] 提供主题调试面板，输出当前解析后的最终主题对象

---

## 10. 推荐排期

如果按低风险推进，建议排期如下：

### 第 1 周

1. Phase 1：状态收敛
2. Phase 2：启动链路重构

### 第 2 周

1. Phase 3：配置模型统一
2. Phase 4：页面层解耦

### 第 3 周

1. Phase 5：兼容层收敛
2. Phase 6：测试与回归补齐

---

## 11. 实施建议

建议本轮重构按“先稳状态，再收敛配置，最后清理样式”的顺序推进，不建议一开始就大规模改 token 文件。

---

## 12. 当前结论

截至 2026-04-30，这份文档中的“实现类任务”已经基本完成，未完成项主要集中在两类：

1. 最终验收未闭环
- `fresh.dark` 与 `contrast.dark` 还缺浏览器内真实页面暗色走查与必要微调记录。

2. 质量保障未补齐
- 页面级联动测试、可视回归测试、截图基线仍未完成。

因此，本方案对应任务不能判定为“全部完成”，但可以判定为“主干重构已完成，剩余为收口与验收项”。

推荐提交策略：

1. PR-1：主题单实例化 + 启动初始化
2. PR-2：配置模型升级 + 设置页保存链路
3. PR-3：设置页解耦 + 预览 API
4. PR-4：fallback/legacy 收敛
5. PR-5：测试补齐

这样每个阶段都能独立回滚，也更利于评审。
