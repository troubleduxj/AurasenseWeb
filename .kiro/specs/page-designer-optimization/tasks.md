# 页面设计器优化实施任务

## 阶段一：核心功能 (P0)

### Task 1: 页面发布功能 (US-009)

#### Task 1.1: 后端发布 API
- [x] 扩展 `PageConfig` 模型，添加发布相关字段
  - `is_published`, `route_path`, `menu_id`, `published_at`, `published_version`
- [x] 创建 `app/api/v2/page_config/publish.py`
- [x] 实现 `POST /api/v2/page-config/{id}/publish` 接口
- [x] 实现 `POST /api/v2/page-config/{id}/unpublish` 接口
- [x] 实现菜单创建/更新逻辑
- [x] 实现权限配置逻辑

#### Task 1.2: 前端发布对话框
- [x] 创建 `PublishDialog.vue` 组件
- [x] 实现路由路径配置表单
- [x] 实现菜单树选择器
- [x] 实现权限配置选择
- [x] 集成到 `PageDesigner.vue` 工具栏

#### Task 1.3: 动态路由注册
- [x] 创建页面渲染器组件 `DynamicPageRenderer.vue`
- [x] 实现动态路由加载逻辑
- [x] 更新路由守卫支持动态页面

---

### Task 2: 组件库扩展 (US-012)

#### Task 2.1: 统计卡片组件
- [x] 创建 `components/business/StatCard.vue`
- [x] 实现数值格式化（数字、百分比、货币）
- [x] 实现趋势显示（上升、下降、持平）
- [x] 实现图标类型配置
- [x] 注册到 UI 组件表

#### Task 2.2: 欢迎卡片组件
- [x] 创建 `components/business/WelcomeCard.vue`
- [x] 实现渐变背景配置
- [x] 实现用户信息绑定
- [x] 实现快捷操作按钮配置


#### Task 2.3: 功能模块卡片组件
- [x] 创建 `components/business/ModuleCard.vue`
- [x] 实现图标、徽章配置
- [x] 实现悬浮效果
- [x] 实现点击跳转配置

#### Task 2.4: 筛选表单组件
- [x] 创建 `components/business/FilterForm.vue`
- [x] 实现动态字段配置
- [x] 实现查询/重置按钮
- [x] 支持多种字段类型（输入框、选择器、日期等）

#### Task 2.5: 视图切换器组件
- [x] 创建 `components/basic/ViewToggle.vue`
- [x] 实现卡片/表格/列表视图切换
- [x] 实现图标和标签配置

#### Task 2.6: 状态指示器组件
- [x] 创建 `components/basic/StatusIndicator.vue`
- [x] 实现连接状态显示
- [x] 实现动画效果

---

### Task 3: 组件模板库 (US-007)

#### Task 3.1: 模板数据结构
- [x] 定义模板 TypeScript 接口
- [x] 创建 `templates/presets.ts` 预设模板文件
- [x] 实现统计卡片行模板
- [x] 实现筛选区域模板
- [x] 实现卡片网格模板
- [x] 实现表格+分页模板

#### Task 3.2: 模板面板组件
- [x] 创建 `TemplatePanel.vue` 组件
- [x] 实现模板分类标签页
- [x] 实现模板搜索功能
- [x] 实现模板拖拽到画布
- [x] 实现模板预览缩略图

#### Task 3.3: 自定义模板保存
- [x] 实现"保存为模板"功能
- [x] 创建模板保存对话框
- [x] 实现模板本地存储
- [x] 实现模板删除功能

---

### Task 4: 布局容器增强 (US-013)

#### Task 4.1: 响应式栅格容器
- [x] 创建 `components/layout/ResponsiveGrid.vue`
- [x] 实现断点配置（xs, sm, md, lg, xl）
- [x] 实现列数响应式变化
- [x] 实现间距配置

#### Task 4.2: Flex 布局容器
- [x] 创建 `components/layout/FlexContainer.vue`
- [x] 实现方向、对齐、换行配置
- [x] 实现间距配置

#### Task 4.3: 卡片容器
- [x] 创建 `components/layout/CardContainer.vue`
- [x] 实现标题、边框、阴影配置
- [x] 实现头部操作区配置

---

## 阶段二：重要功能 (P1)

### Task 5: 组件大纲树 (US-001)

#### Task 5.1: 大纲树组件
- [x] 创建 `OutlineTree.vue` 组件
- [x] 实现布局到树形数据转换
- [x] 实现节点选择同步
- [x] 实现节点拖拽排序
- [x] 实现展开/折叠控制

#### Task 5.2: 集成到组件面板
- [x] 在 `ComponentLibrary.vue` 添加标签页切换
- [x] 实现组件库/大纲树/模板库三标签
- [x] 同步选中状态

---

### Task 6: 右键上下文菜单 (US-002)

#### Task 6.1: 上下文菜单组件
- [x] 创建 `ContextMenu.vue` 组件
- [x] 实现菜单项配置
- [x] 实现快捷键提示显示
- [x] 实现菜单项禁用逻辑

#### Task 6.2: 集成到画布
- [x] 在组件上添加右键事件监听
- [x] 实现复制、粘贴、删除操作
- [x] 实现上移、下移操作
- [x] 实现锁定、隐藏操作

---

### Task 7: 完整键盘快捷键 (US-003)

#### Task 7.1: 扩展 useShortcuts
- [x] 添加 Ctrl+C/V 复制粘贴
- [x] 添加 Ctrl+D 复制组件
- [x] 添加 Ctrl+A 全选
- [x] 添加方向键导航
- [x] 添加 Shift+方向键调整大小

#### Task 7.2: 剪贴板管理
- [x] 创建 `useClipboard.ts` composable
- [x] 实现组件序列化/反序列化
- [x] 实现跨页面复制粘贴

---

### Task 8: 多选与批量操作 (US-005)

#### Task 8.1: 多选管理
- [x] 创建 `useSelection.ts` composable
- [x] 实现 Ctrl+点击多选
- [x] 实现 Shift+点击范围选择
- [x] 实现框选功能

#### Task 8.2: 批量操作
- [x] 实现批量删除
- [x] 实现批量属性修改
- [x] 实现多选状态 UI 显示

---

## 阶段三：增强功能 (P2)

### Task 9: 数据绑定表达式编辑器 (US-008)

#### Task 9.1: 表达式编辑器组件
- [x] 创建 `ExpressionEditor.vue` 组件
- [x] 实现数据源树形选择
- [x] 实现表达式输入框
- [x] 实现常用函数快捷插入
- [x] 实现表达式预览

#### Task 9.2: 集成到属性面板
- [x] 在支持绑定的属性旁添加绑定按钮
- [x] 实现绑定状态显示
- [x] 实现绑定值解析

---

### Task 10: 属性面板搜索 (US-004)

- [x] 在 `PropertyPanel.vue` 添加搜索框
- [x] 实现属性过滤逻辑
- [x] 实现搜索高亮显示
- [x] 实现分组折叠/展开

---

### Task 11: 对齐辅助线 (US-006)

- [x] 创建 `AlignmentGuides.vue` 组件
- [x] 实现边缘对齐检测
- [x] 实现中心对齐检测
- [x] 实现吸附效果
- [x] 实现间距数值显示

---

### Task 12: 页面预览增强 (US-010)

- [x] 扩展 `PagePreviewModal.vue`
- [x] 添加设备尺寸切换按钮
- [x] 实现响应式预览
- [x] 添加自定义尺寸输入

---

## 阶段四：优化功能 (P3)

### Task 13: 样式主题配置 (US-011)

- [x] 创建主题配置面板
- [x] 实现主题色配置
- [x] 实现全局样式配置
- [x] 实现深色/浅色模式

---

### Task 14: 撤销/重做增强 (US-014)

- [x] 创建历史记录面板
- [x] 显示操作描述
- [x] 实现点击跳转
- [x] 实现清空历史

---

### Task 15: 导入/导出功能 (US-015)

- [x] 实现导出为 JSON
- [x] 实现导入 JSON
- [x] 实现导出为 Vue 代码
- [x] 实现配置验证

---

## 实施顺序建议

1. **第一周**: Task 1 (发布功能) + Task 2.1-2.2 (统计卡片、欢迎卡片)
2. **第二周**: Task 2.3-2.6 (其他业务组件) + Task 3 (模板库)
3. **第三周**: Task 4 (布局容器) + Task 5 (大纲树)
4. **第四周**: Task 6 (右键菜单) + Task 7 (快捷键)
5. **第五周**: Task 8 (多选) + Task 9 (表达式编辑器)
6. **第六周**: Task 10-12 (属性搜索、对齐线、预览增强)
7. **第七周**: Task 13-15 (主题、历史、导入导出)
