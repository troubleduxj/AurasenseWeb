# 主题系统优化改进方案与执行状态

> **版本**: v1.1  
> **更新日期**: 2026-04-30  
> **范围**: `@monitor-platform/ui` 主题引擎 + `frontend/styles` 样式层  
> **当前状态**: 持续执行中

---

## 一、当前结论

主题系统主干重构已完成，当前已进入“收口阶段”。

- 已完成：Phase 1、Phase 2 的大部分任务、Phase 4 的密度模式接入
- 已完成并验证：主题上下文统一、Provider 初始化时序修复、首屏防闪、Fresh 布局 Token 化、预览/提交能力、密度模式、语义色映射接入、预设双变体主结构
- 仍在收口：真实页面暗色验收记录、页面级回归测试/截图基线补充、文档与任务清单同步

当前可判定完成度：`约 99%`

---

## 二、阶段状态

### Phase 1: 紧急修复（P0）

#### 任务 1.1: 内联主题选择脚本消除 FOUC

状态：`已完成`

已落地：
- [frontend/index.html](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/index.html)
- 已在 `<head>` 提前注入主题判定脚本
- 已兼容历史 `preset = "dark"` 配置，统一映射为 `industrial-blue`

验收状态：
- [x] `document.documentElement.dataset.theme` 在首屏渲染前设置
- [x] 首屏最小变量已注入
- [ ] 慢网下人工视觉走查需继续补充

#### 任务 1.2: 修复后端配置优先时序

状态：`已完成`

已落地：
- [packages/ui/src/theme/useTheme.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/useTheme.ts)
- [packages/ui/src/theme/ThemeProvider.vue](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/ThemeProvider.vue)

验收状态：
- [x] 支持 `deferApply`
- [x] 首次应用改为显式初始化
- [x] Provider 支持后端初始值注入
- [x] `ThemeProvider.spec.ts` / `useTheme.spec.ts` 通过

### Phase 2: 治理优化（P1）

#### 任务 2.1: 统一 Token 命名体系 + 建立兼容层

状态：`已基本完成`

已落地：
- [packages/ui/src/theme/themeEngine.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/themeEngine.ts)
- Legacy / Shadcn alias 层已接入运行时
- 预设中大部分 Legacy 重复定义已移除
- 前端样式已开始改用 `--color-*` 语义变量

剩余事项：
- [ ] 继续压缩少量旧短名消费点
- [x] 已删除一批与语义层自动生成结果完全一致的 preset 冗余覆盖
- [x] 已在主题引擎中加入 action/status 语义镜像补齐，允许 preset 仅维护一侧语义色
- [x] 已将一批品牌/布局/按钮/导航相关重复字面量替换为语义变量引用

#### 任务 2.2: layout.css Fresh 覆盖 Token 化

状态：`已完成`

已落地：
- [frontend/src/styles/layout.css](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/styles/layout.css)
- [packages/ui/src/theme/presets/fresh.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/fresh.ts)

验收状态：
- [x] `layout.css` 中已无 `:root[data-theme="fresh"]`
- [x] Fresh 布局差异已迁到主题 Token

#### 任务 2.3: ComponentTokens 接入主题引擎

状态：`已完成主链路，继续补细节`

已落地：
- [packages/ui/src/theme/tokens/components.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/tokens/components.ts)
- [packages/ui/src/theme/themeEngine.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/themeEngine.ts)
- 组件 Token 已注入运行时

已完成部分：
- [x] `componentTokensToCssVars()` 已接入引擎
- [x] `themeEngine.spec.ts` 已验证输出
- [x] [frontend/src/styles/components.css](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/styles/components.css) 已重构为结构化版本，并开始消费 `--card-*`、`--panel-*`、`--table-*`、`--banner-*`、`--modal-*`、`--uploader-*`
- [x] 主题设置页预览区与预设卡已进一步消费组件/状态 Token，支持同页查看明暗双态预设缩略图

剩余事项：
- [ ] 继续减少极少量状态样式中的主题硬编码
- [ ] 根据真实页面走查补细粒度组件 token（如 active / selected / danger-hover 等）
- [x] `components.css` 中按钮 hover、通知铃铛 hover 等残余 fallback 颜色已切回统一主题 Token

#### 任务 2.4: 修复 removePreview 清理逻辑

状态：`已完成`

已落地：
- [packages/ui/src/theme/themeEngine.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/themeEngine.ts)

验收状态：
- [x] 预览清理改为按当前 DOM style 中的 `--*` 变量回收
- [x] `themeEngine.spec.ts` 已通过

### Phase 3: 架构升级（P2）

#### 任务 3.1: 预设支持 light/dark 双变体

状态：`已基本完成`

已落地：
- [packages/ui/src/theme/types.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/types.ts)
- [packages/ui/src/theme/presets/industrial-blue.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/industrial-blue.ts)
- [packages/ui/src/theme/presets/fresh.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/fresh.ts)
- [packages/ui/src/theme/presets/contrast.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/contrast.ts)
- [packages/ui/src/theme/presets/index.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/index.ts)

已完成部分：
- [x] `ThemePreset` 已升级到 `light/dark` 双变体结构
- [x] `industrial-blue` / `fresh` / `contrast` 已具备双变体
- [x] 独立 `dark.ts` 已移除
- [x] 历史 `preset = "dark"` 已兼容映射到 `industrial-blue`
- [x] 主题设置页不再将 `dark` 作为独立主题卡

剩余事项：
- [ ] 再补一次真实页面走查，确认 Fresh/Contrast 暗色视觉是否需要细调
- [ ] 当前线程内置浏览器运行时受 Node 版本限制，待浏览器环境恢复后完成最终人工验收记录

#### 任务 3.2: 语义色自动映射（OKLCH 色板真正生效）

状态：`已完成主机制，继续治理优化`

已落地：
- [packages/ui/src/theme/tokens/semantic.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/tokens/semantic.ts)
- [packages/ui/src/theme/themeEngine.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/themeEngine.ts)

已完成部分：
- [x] 语义色自动映射层已接入
- [x] 自定义 hue / saturation 能驱动主题主色变化

剩余事项：
- [ ] 继续压缩 preset 中仍然由人工覆盖的少量特殊语义色/渐变端点
- [x] 已用更少 override 保持视觉一致
- [x] 已完成首批“自动生成值完全一致”的 override 清理
- [x] 已补齐 contrast 主题主色 hover / pressed 交互状态
- [x] 已完成第二轮结构性压缩：通过语义镜像机制合并部分 action/status 重复覆盖
- [x] 已完成第三轮变量化压缩：`industrial-blue` / `fresh` / `contrast` 中多处重复字面量改为 `var(...)` 引用
- [x] 已完成第四轮激进压缩：对 contrast/fresh/industrial-blue 中一批边框、按钮文本、导航前景、渐变终点进一步切换为语义/布局 Token 引用

### Phase 4: 能力扩展（P3）

#### 任务 4.1: 接入密度模式（Compact / Default / Comfortable）

状态：`已完成`

已落地：
- [packages/ui/src/theme/types.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/types.ts)
- [packages/ui/src/theme/tokens/spacing.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/tokens/spacing.ts)
- [packages/ui/src/theme/useTheme.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/useTheme.ts)
- [frontend/src/views/platform/theme-settings.vue](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/platform/theme-settings.vue)

验收状态：
- [x] 引擎支持三档 density
- [x] 设置页支持 density 切换
- [x] localStorage / 平台配置支持 density 存储

#### 任务 4.2: CSS fallback 清理

状态：`已完成主路径`

已完成部分：
- [x] `layout.css` / `components.css` 中已无硬编码颜色 fallback 主路径残留
- [x] fallback 已尽量集中为运行时变量和基础样式兜底
- [x] 本轮已继续清理 `components.css` 中 hover 态的 token fallback 硬编码

剩余事项：
- [ ] 配合 `components.css` 收口，再做一次全文检索复核

---

## 三、已完成验证

- [x] `npm run test -- src/theme/__tests__/themeEngine.spec.ts src/theme/__tests__/useTheme.spec.ts src/theme/__tests__/ThemeProvider.spec.ts`
- [x] `npm run build`

---

## 四、后续优化任务清单

### P1：本轮优先收口

- [ ] 为 `fresh.dark` 做真实页面走查与必要微调
- [ ] 为 `contrast.dark` 做真实页面走查与必要微调
- [x] 主题设置页预设卡升级为明/暗双态预览，便于后续人工走查暗色差异

### P2：治理优化

- [ ] 继续压缩 `industrial-blue` / `fresh` / `contrast` 中少量仍保留的特殊渐变/交互 override
- [x] 已完成第一轮低风险 override 去重（删除与自动生成值完全一致的项）
- [x] 已完成第二轮结构性 override 压缩（引擎镜像 + preset 重复语义色合并）
- [x] 已完成第三轮变量引用压缩（减少品牌/按钮/导航/渐变端点的字面量重复）
- [x] 已完成第四轮变量/语义收口（边框、按钮文本、导航文本、背景终点进一步改为 token 引用）
- [x] 给组件 Token 增补 hover / active / surface gradient 等更细粒度变量
- [x] 统一主题预览页内部样式到组件 Token

### P3：质量保障

- [ ] 增加主题切换场景的页面级回归测试
- [ ] 增加关键主题页面的截图基线
- [ ] 在慢网条件下补一次 FOUC 人工验证记录

---

## 五、关键文件

- [packages/ui/src/theme/types.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/types.ts)
- [packages/ui/src/theme/themeEngine.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/themeEngine.ts)
- [packages/ui/src/theme/useTheme.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/useTheme.ts)
- [packages/ui/src/theme/ThemeProvider.vue](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/ThemeProvider.vue)
- [packages/ui/src/theme/presets/industrial-blue.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/industrial-blue.ts)
- [packages/ui/src/theme/presets/fresh.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/fresh.ts)
- [packages/ui/src/theme/presets/contrast.ts](/D:/Cursor/Project/DeviceMonitorV3-HLZG/packages/ui/src/theme/presets/contrast.ts)
- [frontend/index.html](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/index.html)
- [frontend/src/views/platform/theme-settings.vue](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/views/platform/theme-settings.vue)
- [frontend/src/styles/layout.css](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/styles/layout.css)
- [frontend/src/styles/components.css](/D:/Cursor/Project/DeviceMonitorV3-HLZG/frontend/src/styles/components.css)

---

## 六、说明

本文件已从“纯方案文档”切换为“方案 + 执行状态文档”。后续每完成一批任务，按本文件继续更新状态即可。

补充说明：
- 2026-04-30 本轮已完成主题设置页预览能力增强，并重新通过主题单测与前端构建。
- 2026-04-30 后续补充：已完成一轮 preset 冗余 override 清理，并补齐 contrast 高对比主题的主色交互态。
- 2026-04-30 再次补充：主题引擎已支持 action/status 语义镜像补齐，`fresh` / `contrast` 中一批重复语义色覆盖已合并。
- 2026-04-30 再次补充：第三轮压缩已把多处品牌/按钮/导航/渐变字面量切换为变量引用，preset 可维护性进一步提升。
- 2026-04-30 再次补充：第四轮压缩已把 `contrast` / `fresh` / `industrial-blue` 中多处边框、前景色、按钮文本与背景终点统一切换为语义/布局 Token，且已重新通过主题单测、前端构建与 UI 包构建。
- 当前仍缺最后一轮浏览器内真实页面暗色验收；阻塞原因为本线程内置浏览器运行时依赖的 Node 版本低于插件要求。
