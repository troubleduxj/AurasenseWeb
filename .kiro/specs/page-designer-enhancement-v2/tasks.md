# 页面设计器增强实施任务 V2

## 阶段一：核心功能 (P0) - 预计 7 周

### Task 1: 自由布局模式 (US-001)

#### Task 1.1: 自由布局数据结构与类型
- [x] 创建 `types/free-layout.ts` 类型定义
- [x] 定义 `FreeLayoutComponent` 接口
- [x] 定义 `FreeLayoutState` 接口
- [x] 扩展 `PageConfig` 模型支持布局模式

#### Task 1.2: useFreeLayout Composable
- [x] 创建 `composables/useFreeLayout.ts`
- [x] 实现布局模式切换
- [x] 实现组件位置管理
- [x] 实现组件尺寸管理
- [x] 实现层级管理（置顶/置底/上移/下移）
- [x] 实现组合/解组功能
- [x] 实现对齐/分布功能

#### Task 1.3: FreeCanvas 组件
- [x] 创建 `components/layout/FreeCanvas.vue`
- [x] 实现组件自由拖拽
- [x] 实现组件尺寸调整（8个控制点）
- [x] 实现框选功能
- [x] 实现对齐辅助线
- [x] 实现坐标/尺寸提示

#### Task 1.4: FreeLayoutItem 组件
- [x] 创建 `components/layout/FreeLayoutItem.vue`
- [x] 实现拖拽手柄
- [x] 实现调整大小控制点
- [x] 实现选中状态样式
- [x] 实现锁定状态显示

#### Task 1.5: 布局模式切换集成
- [x] 在 `PageDesigner.vue` 添加布局模式切换按钮
- [x] 实现栅格布局与自由布局数据转换
- [x] 更新属性面板支持位置/尺寸配置
- [x] 更新右键菜单添加层级操作（已有）
- [x] 添加 FreeCanvas 条件渲染和事件处理

---

### Task 2: 图表组件库 (US-002)

#### Task 2.1: 图表基础设施
- [x] 安装 ECharts 依赖
- [x] 创建 `components/charts/` 目录
- [x] 创建图表基础 composable `useChart.ts`
- [x] 实现图表主题配置

#### Task 2.2: 折线图组件
- [x] 创建 `components/charts/LineChart.vue`
- [x] 支持单系列/多系列
- [x] 支持面积图模式
- [x] 支持平滑曲线
- [x] 支持 DataView 数据绑定
- [x] 注册到组件库

#### Task 2.3: 柱状图组件
- [x] 创建 `components/charts/BarChart.vue`
- [x] 支持垂直/水平方向
- [x] 支持堆叠模式
- [x] 支持分组模式
- [x] 支持 DataView 数据绑定
- [x] 注册到组件库

#### Task 2.4: 饼图/环形图组件
- [x] 创建 `components/charts/PieChart.vue`
- [x] 支持饼图/环形图切换
- [x] 支持玫瑰图模式
- [x] 支持标签配置
- [x] 支持 DataView 数据绑定
- [x] 注册到组件库

#### Task 2.5: 仪表盘组件
- [x] 创建 `components/charts/GaugeChart.vue`
- [x] 支持刻度配置
- [x] 支持颜色分段
- [x] 支持动画效果
- [x] 注册到组件库

#### Task 2.6: 进度条组件
- [x] 创建 `components/charts/ProgressBar.vue`
- [x] 支持线性/环形模式
- [x] 支持渐变色
- [x] 支持动画效果
- [x] 注册到组件库

#### Task 2.7: 数字翻牌器组件
- [x] 创建 `components/charts/NumberFlip.vue`
- [x] 支持数字滚动动画
- [x] 支持千分位格式化
- [x] 支持前缀/后缀
- [x] 注册到组件库

---

### Task 3: 事件与逻辑编排 (US-006)

#### Task 3.1: 事件绑定数据结构
- [x] 创建 `types/event-binding.ts` 类型定义
- [x] 定义 `EventBinding` 接口
- [x] 定义 `EventAction` 接口
- [x] 定义各类 `ActionConfig` 接口

#### Task 3.2: useEventBinding Composable
- [x] 创建 `composables/useEventBinding.ts`
- [x] 实现事件绑定管理
- [x] 实现动作执行引擎
- [x] 实现变量管理（页面变量、全局变量）

#### Task 3.3: 事件绑定面板
- [x] 创建 `components/logic/EventBindingPanel.vue`
- [x] 实现可用事件列表
- [x] 实现动作列表展示
- [x] 实现添加/编辑/删除动作

#### Task 3.4: 动作配置对话框
- [x] 创建 `components/logic/ActionConfigDialog.vue`
- [x] 实现 API 调用配置
- [x] 实现页面跳转配置
- [x] 实现弹窗/消息配置
- [x] 实现变量设置配置

#### Task 3.5: 逻辑编排器集成
- [x] 创建 `composables/useLogicOrchestrator.ts`
- [x] 复用 `workflow-design` 模块
- [x] 实现页面逻辑流程管理
- [x] 实现流程执行引擎
- [x] 创建 `components/logic/LogicEditorDrawer.vue`

#### Task 3.6: JS 代码块支持
- [x] 创建 `components/logic/CodeEditor.vue`
- [x] 集成 Monaco Editor
- [x] 实现代码执行沙箱
- [x] 实现上下文变量注入

#### Task 3.7: 集成到属性面板
- [x] 在 `PropertyPanel.vue` 添加事件标签页
- [x] 实现组件事件列表
- [x] 实现快速绑定入口

---

## 阶段二：重要功能 (P1) - 预计 7 周

### Task 4: 高级表格组件 (US-004)

#### Task 4.1: 可编辑表格
- [x] 创建 `components/advanced/EditableTable.vue`
- [x] 实现行内编辑模式
- [x] 实现单元格编辑模式
- [x] 实现编辑验证
- [x] 实现保存/取消操作

#### Task 4.2: 树形表格
- [x] 创建 `components/advanced/TreeTable.vue`
- [x] 实现树形数据展示
- [x] 实现展开/折叠控制
- [x] 实现懒加载子节点
- [x] 实现缩进配置

#### Task 4.3: 虚拟滚动表格
- [x] 创建 `components/advanced/VirtualTable.vue`
- [x] 实现虚拟滚动
- [x] 支持 10000+ 行数据
- [x] 实现固定列
- [x] 实现固定表头

#### Task 4.4: 表格增强功能
- [x] 实现列排序
- [x] 实现列筛选
- [x] 实现列宽拖拽
- [x] 实现导出 Excel/CSV

---

### Task 5: 表单设计器 (US-005)

#### Task 5.1: 表单 Schema 定义
- [x] 创建 `types/form-schema.ts`
- [x] 定义 `FormSchema` 接口
- [x] 定义 `FormField` 接口
- [x] 定义 `FieldLinkage` 接口

#### Task 5.2: useFormDesigner Composable
- [x] 创建 `composables/useFormDesigner.ts`
- [x] 实现字段管理
- [x] 实现验证规则管理
- [x] 实现联动规则管理
- [x] 实现表单数据管理

#### Task 5.3: 表单设计器组件
- [x] 创建 `components/form/FormDesigner.vue`
- [x] 实现字段库面板
- [x] 实现表单画布
- [x] 实现字段拖拽排序
- [x] 实现字段属性面板

#### Task 5.4: 字段组件
- [x] 创建 `components/form/FormField.vue`
- [x] 实现各类字段渲染
- [x] 实现字段验证
- [x] 实现字段联动

#### Task 5.5: 表单验证器
- [x] 创建 `components/form/FormValidator.vue`
- [x] 实现内置验证规则
- [x] 实现自定义验证规则
- [x] 实现异步验证

#### Task 5.6: 表单模板
- [x] 实现表单模板保存
- [x] 实现表单模板加载
- [x] 创建预设表单模板

---

### Task 6: 富文本与媒体组件 (US-003)

#### Task 6.1: 富文本编辑器
- [x] 安装 TinyMCE/Quill 依赖
- [x] 创建 `components/media/RichTextEditor.vue`
- [x] 实现工具栏配置
- [x] 实现图片上传
- [x] 实现内容输出（HTML/Markdown）

#### Task 6.2: 图片组件
- [x] 创建 `components/media/ImageViewer.vue`
- [x] 实现图片预览
- [x] 实现图片裁剪
- [x] 实现图片缩放
- [x] 实现懒加载

#### Task 6.3: 视频播放器
- [x] 创建 `components/media/VideoPlayer.vue`
- [x] 实现播放控制
- [x] 实现全屏支持
- [x] 实现多格式支持

#### Task 6.4: 文件上传组件
- [x] 创建 `components/media/FileUpload.vue`
- [x] 实现拖拽上传
- [x] 实现多文件上传
- [x] 实现上传进度
- [x] 实现文件类型限制

#### Task 6.5: 二维码组件
- [x] 创建 `components/media/QRCode.vue`
- [x] 实现二维码生成
- [x] 实现条形码生成
- [x] 实现自定义样式

---

## 阶段三：扩展功能 (P2) - 预计 8 周

### Task 7: 组件市场 (US-007)

#### Task 7.1: 后端 API
- [x] 创建 `app/models/component_market.py` 模型
- [x] 创建 `app/api/v2/component_market/views.py`
- [x] 实现组件列表 API
- [x] 实现组件详情 API
- [x] 实现组件安装 API
- [x] 实现组件发布 API（管理员）

#### Task 7.2: 组件市场前端
- [x] 创建 `components/market/ComponentMarket.vue`
- [x] 实现组件搜索和筛选
- [x] 实现组件卡片展示
- [x] 实现组件详情预览
- [x] 实现一键安装

#### Task 7.3: 组件动态加载
- [x] 创建 `composables/useComponentMarket.ts`
- [x] 实现组件动态注册
- [x] 实现组件版本管理
- [x] 实现组件卸载

#### Task 7.4: 组件发布工具
- [x] 创建组件打包脚本
- [x] 创建组件上传界面
- [x] 实现组件审核流程

---

### Task 8: 移动端适配增强 (US-008)

#### Task 8.1: 移动端组件
- [x] 创建 `components/mobile/BottomNav.vue`
- [x] 创建 `components/mobile/PullRefresh.vue`
- [x] 创建 `components/mobile/InfiniteScroll.vue`
- [x] 创建 `components/mobile/SwipeCell.vue`

#### Task 8.2: 响应式配置
- [x] 实现断点可视化配置
- [x] 实现组件响应式属性
- [x] 实现布局响应式切换

#### Task 8.3: 移动端预览增强
- [x] 增强设备模拟器
- [x] 实现手势模拟
- [x] 实现真机预览二维码

---

### Task 9: 版本管理增强 (US-009)

#### Task 9.1: 版本历史
- [x] 扩展 `PageConfig` 模型添加版本字段
- [x] 实现版本快照保存
- [x] 实现版本历史列表
- [x] 实现版本详情查看

#### Task 9.2: 版本对比
- [x] 实现配置 Diff 算法
- [x] 创建版本对比视图
- [x] 实现差异高亮显示

#### Task 9.3: 版本回滚
- [x] 实现版本回滚 API
- [x] 实现回滚确认流程
- [x] 实现回滚后通知

---

### Task 10: 性能优化 (US-010)

#### Task 10.1: 组件懒加载
- [x] 实现组件动态导入
- [x] 实现加载骨架屏
- [x] 实现加载错误处理

#### Task 10.2: 画布虚拟渲染
- [x] 创建 `composables/useVirtualCanvas.ts`
- [x] 实现视口裁剪
- [x] 实现组件缓存

#### Task 10.3: 状态管理优化
- [x] 实现状态分片
- [x] 实现选择性更新
- [x] 实现防抖/节流

#### Task 10.4: 性能监控
- [x] 实现 FPS 监控
- [x] 实现内存监控
- [x] 实现性能报告

---

## 实施顺序建议

### Phase 1 (第 1-7 周)
```
Week 1-2: Task 1 (自由布局模式)
Week 3-4: Task 2 (图表组件库)
Week 5-7: Task 3 (事件与逻辑编排)
```

### Phase 2 (第 8-14 周)
```
Week 8-9: Task 4 (高级表格组件)
Week 10-12: Task 5 (表单设计器)
Week 13-14: Task 6 (富文本与媒体组件)
```

### Phase 3 (第 15-22 周)
```
Week 15-17: Task 7 (组件市场)
Week 18-19: Task 8 (移动端适配)
Week 20: Task 9 (版本管理)
Week 21-22: Task 10 (性能优化)
```

---

## 依赖关系

```
Task 1 (自由布局) → 无依赖
Task 2 (图表组件) → 依赖 ECharts
Task 3 (事件逻辑) → 依赖 workflow-design 模块
Task 4 (高级表格) → 无依赖
Task 5 (表单设计器) → 无依赖
Task 6 (富文本媒体) → 依赖 TinyMCE/Quill
Task 7 (组件市场) → 依赖后端 API
Task 8 (移动端) → 依赖 Task 1
Task 9 (版本管理) → 依赖后端 API
Task 10 (性能优化) → 依赖 Task 1
```

---

## 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| 自由布局与栅格布局数据不兼容 | 高 | 设计统一的数据结构，支持双向转换 |
| 逻辑编排器复杂度高 | 高 | 复用现有 workflow-design，渐进式增强 |
| 图表组件性能问题 | 中 | 使用 ECharts 懒加载，按需渲染 |
| 组件市场安全风险 | 中 | 实现组件沙箱，代码审核机制 |
| 表单设计器功能范围蔓延 | 中 | 明确 MVP 范围，分阶段实现 |
