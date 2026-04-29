# 主题系统设计文档（Theme System Design）

> 状态：设计完成，进入实施阶段  
> 创建日期：2026-04-29  
> 关联文档：`docs/10-ui-standards/theme.md`（旧版规范，本设计完全替代）

---

## 1. 设计目标

1. **多预设支持**：内置 `industrial-blue`（当前默认）、`dark` 至少两套预设，支持插件和租户自定义。
2. **运行时切换**：用户可在 UI 中即时切换主题，无需刷新页面，偏好持久化。
3. **品牌色可配置**：运营方可通过配置面板修改主色色相，系统自动生成完整色板。
4. **向后兼容**：现有「工业蓝」视觉作为 `default` 预设永久锁定，所有迁移渐进式进行。
5. **无重型依赖**：除轻量级 OKLCH 计算外，不引入 CSS-in-JS、Tailwind 等框架。

---

## 2. 核心原则

- **Token 分层**：Base → Semantic → Layout → Component → Product（沿用并完善现有 5 层规范）。
- **颜色算法化**：所有色阶由 OKLCH 空间算法生成，保证亮/暗模式下色相一致、对比度可控。
- **CSS 变量驱动**：运行时仅注入 CSS 变量，组件样式仍用原生 CSS/Scoped，保持当前技术栈。
- **配置即代码**：后端 `theme.settings` 配置与前端预设一一映射，租户级隔离。

---

## 3. 架构设计

### 3.1 文件结构

```
packages/ui/src/
├── theme/
│   ├── themeEngine.ts              # 运行时 CSS 变量生成器
│   ├── useTheme.ts                 # Vue Composable
│   ├── ThemeProvider.vue           # 全局主题上下文 Provider
│   ├── types.ts                    # 主题相关 TypeScript 类型
│   ├── tokens/
│   │   ├── colors.ts               # OKLCH 色板生成算法
│   │   ├── spacing.ts              # 间距/圆角/动效 Token
│   │   └── index.ts                # Token 聚合与导出
│   └── presets/
│       ├── industrial-blue.ts      # 默认工业蓝预设
│       ├── dark.ts                 # 暗黑模式预设
│       └── index.ts                # 预设注册表
└── styles/
    └── tokens.css                  # 向后兼容的轻量 Token（供外部消费）

frontend/src/
├── styles/
│   ├── main.css                    # 结构样式 + 工具类（最终 < 500 行）
│   └── legacy-tokens.css           # 过渡期间：当前所有 Token 的兼容层
├── theme/
│   └── index.ts                    # 应用层主题初始化入口
└── store/system/
    └── platformSettings.ts         # 解析后端 theme.settings

backend/
└── 数据库 seed / API
    └── theme.settings              # { mode, preset, primaryHue, allowUserOverride }
```

### 3.2 数据流

```
后端 theme.settings ──► platformSettingsStore ──► useTheme() ──► themeEngine.applyTheme()
                                                            │
                                                            ▼
                                                    注入 <style id="theme-vars">
                                                            │
                                                            ▼
                                              所有组件消费 var(--color-*)
```

### 3.3 核心 API

#### `themeEngine.ts`

```ts
interface ThemePreset {
  name: string;
  baseHue: number;           // 主色色相 (0-360)
  saturationScale: number;   // 饱和度缩放 (0-1)
  isDark: boolean;           // 是否暗色模式
  overrides?: Partial<ThemeTokens>;
}

interface ThemeTokens {
  // Base
  '--color-primary-50': string;
  '--color-primary-100': string;
  // ... 一直到 950
  '--color-success-50': string;
  // ...
  // Semantic
  '--color-bg-page': string;
  '--color-bg-surface': string;
  '--color-text-primary': string;
  // ...
  // Layout
  '--layout-sidebar-bg': string;
  // ...
}

export function generateTokens(preset: ThemePreset): ThemeTokens;
export function applyTheme(preset: ThemePreset, target?: HTMLElement): void;
export function generatePreviewCss(preset: ThemePreset): string;
```

#### `useTheme.ts`

```ts
export interface UseThemeReturn {
  currentPreset: ComputedRef<string>;
  isDark: ComputedRef<boolean>;
  setPreset(name: string): void;
  setMode(mode: 'light' | 'dark' | 'auto'): void;
}

export function useTheme(): UseThemeReturn;
```

---

## 4. 分阶段实施计划

### 阶段一：基础重构（第 1-2 周）
**目标**：建立主题引擎骨架，拆分 CSS 变量，外观零变化。

| 编号 | 任务 | 产出文件 | 验收标准 |
|------|------|----------|----------|
| **1.1** | OKLCH 色板生成器 | `packages/ui/src/theme/tokens/colors.ts` | `generatePalette(215, 0.6).primary[500] ≈ #2f6cae` |
| **1.2** | 工业蓝预设定义 | `packages/ui/src/theme/presets/industrial-blue.ts` | 视觉与当前主分支一致（±2%） |
| **1.3** | 主题引擎核心 | `packages/ui/src/theme/themeEngine.ts` | `applyTheme()` 注入 `<style id="theme-vars">` |
| **1.4** | Vue Composable | `packages/ui/src/theme/useTheme.ts` | 提供响应式 `setPreset/setMode/isDark` |
| **1.5** | 全局 Provider | `packages/ui/src/theme/ThemeProvider.vue` | 挂载时自动应用默认主题 |
| **1.6** | 拆分 CSS Token | `frontend/src/styles/legacy-tokens.css` | `main.css` 仅保留结构样式 |
| **1.7** | Token 命名对齐 | `packages/ui/src/styles/tokens.css` | 以 frontend 为准统一命名 |
| **1.8** | 视觉回归验证 | — | Playwright 截图比对零差异 |

### 阶段二：暗黑主题（第 3 周）
**目标**：实现 `dark` 预设，支持手动/自动切换。

| 编号 | 任务 | 产出文件 | 验收标准 |
|------|------|----------|----------|
| **2.1** | 暗黑色板映射 | `packages/ui/src/theme/presets/dark.ts` | 基于同一 `generatePalette`，调整 lightness 曲线 |
| **2.2** | `color-mix` 辅助函数 | `themeEngine.ts` | 半透明色不再硬编码 |
| **2.3** | 清理硬编码颜色 | `frontend/src/styles/main.css` | 所有 HEX/RGBA 替换为 Token |
| **2.4** | `data-theme` 回退 | `ThemeProvider.vue` | 纯 CSS 也能切换 |
| **2.5** | Topbar 切换 UI | `frontend/src/layouts/AppLayout.vue` | 🌙/☀️ 按钮，持久化到 localStorage |
| **2.6** | 后端配置支持 | `backend/` seed | 新增 `theme.settings` 配置项 |
| **2.7** | Store 集成 | `frontend/src/store/system/platformSettings.ts` | 解析并应用后端主题配置 |
| **2.8** | 暗黑模式视觉验收 | — | 核心页面无刺眼亮色块 |

### 阶段三：动态主色与品牌隔离（第 4-5 周）
**目标**：运营方可修改品牌色，租户/插件可自定义预设。

| 编号 | 任务 | 产出文件 | 验收标准 |
|------|------|----------|----------|
| **3.1** | 主色实时预览 | `themeEngine.ts` | `generatePreviewCss()` 返回 CSS 字符串 |
| **3.2** | 品牌色配置 UI | `frontend/src/views/platform/theme-settings.vue` | 色相滑块 + 实时预览 + 保存 |
| **3.3** | 预设注册表 | `packages/ui/src/theme/presets/index.ts` | `registerPreset(name, factory)` |
| **3.4** | 插件主题隔离 | `packages/create-monitor-platform/` | CLI 模板增加 `theme.config.ts` |
| **3.5** | 租户级隔离 | `backend/` | `theme.settings` 提升到租户级别 |
| **3.6** | 导入/导出 | 新增 | JSON/CSS 格式导入导出 |

### 阶段四：Token 完整化与遗产清理（第 6-7 周）
**目标**：`main.css` < 500 行，所有视觉属性走 Token。

| 编号 | 任务 | 产出文件 | 验收标准 |
|------|------|----------|----------|
| **4.1** | Component Tokens 补全 | `packages/ui/src/theme/tokens/components.ts` | Card/Modal/Table/Tag/Banner 完整覆盖 |
| **4.2** | 替换剩余硬编码 | `frontend/src/styles/main.css` | 零硬编码颜色 |
| **4.3** | `main.css` 瘦身 | `frontend/src/styles/main.css` | 行数 < 500 |
| **4.4** | 废弃 `legacy-tokens.css` | — | 确认无组件依赖后删除 |
| **4.5** | 文档更新 | `docs/10-ui-standards/theme.md` | 新版使用指南 |
| **4.6** | 单元测试 | 新增 | `themeEngine` 生成结果可预测 |

### 阶段五：进阶能力（按需排期）

| 能力 | 说明 | 优先级 |
|------|------|--------|
| 高对比度模式 | `contrast` 预设，服务 a11y | P2 |
| 季节性主题 | 春节/国庆限时皮肤 | P3 |
| CSS Tree-shaking | 构建时仅打包当前主题 Token | P3 |
| Figma Token 同步 | 设计与代码 Token 双向同步 | P3 |

---

## 5. 关键技术决策

### 5.1 为什么用 OKLCH 不用 HSL？

| 特性 | HSL | OKLCH |
|------|-----|-------|
| 亮度感知一致性 | ❌ L=50% 不同色相明度差异大 | ✅ L=50% 视觉明度一致 |
| 暗色模式转换 | 需要逐色手工调整 | 统一降低 L 即可 |
| 色阶生成 | 色相邻近时漂移明显 | 色相稳定，适合品牌系统 |

### 5.2 为什么不引入 Tailwind / UnoCSS？

当前系统已有成熟的 CSS 变量体系 + 组件化架构。引入原子化 CSS 会带来：
1. 现有 3376 行 `main.css` 需要全部重写
2. 组件 Scoped Style 与原子类冲突
3. 构建产物增大

主题系统的核心是「变量管理」，而非「类名管理」。保持现有技术栈，只升级变量引擎，成本最低。

### 5.3 运行时注入 vs 构建时生成？

选择**运行时注入**：
- 支持用户/租户实时切换主色
- 插件可动态注册预设
- 构建产物只增加 ~5KB 的色板算法代码

构建时生成适用于静态品牌，不满足「运营配置」需求。

---

## 6. 兼容性承诺

1. **默认主题锁定**：`industrial-blue` 预设参数冻结，后续仅修复 bug 不调整色值。
2. **渐进迁移**：每阶段结束必须通过 Playwright 截图回归测试。
3. **配置缺失回退**：`theme.settings` 不存在时，行为与当前完全一致。
4. **API 稳定**：`themeEngine.applyTheme()` / `useTheme()` 接口在阶段一确定后不再破坏性变更。

---

## 7. 验收清单（总体）

当以下问题都能回答「是」时，主题系统达标：

- [ ] 新页面 80%+ 样式依赖现有 Token 和公共组件完成
- [ ] Header/Sidebar/Login/CRUD 页面共享一致主题语言
- [ ] 切换暗黑模式不需要刷新页面
- [ ] 新增语言不需要修改壳层结构
- [ ] 新增危险操作不需要重新定义红色按钮样式
- [ ] 运营方可在 UI 中修改品牌色并即时预览
- [ ] 不同租户登录后可看到不同品牌色
- [ ] 页面自身只组织内容，不反向定义系统级视觉规则
- [ ] 壳层与组件层的关键尺寸和颜色都在 Token 层找到
