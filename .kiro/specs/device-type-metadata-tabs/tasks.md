# 实施计划：设备类型元数据标签页

## 概述

将设备类型新建/编辑界面从简单 CrudModal 升级为四标签页抽屉式编辑器。后端先扩展模型和 API，前端再逐步构建各标签页组件并集成保存逻辑。

## 任务

- [x] 1. 后端模型与 API 扩展
  - [x] 1.1 扩展 DeviceType 模型，新增 device_model、default_display_field、extended_info 字段
    - 修改 `app/models/device.py` 中的 `DeviceType` 类
    - 创建数据库迁移脚本 `database/migrations/device-type-metadata-tabs/001_add_device_type_fields.sql`
    - _Requirements: 7.1, 7.2, 7.3_
  - [x] 1.2 扩展 DeviceTypeCreate/DeviceTypeUpdate Schema，新增三个字段的读写支持
    - 修改 `app/schemas/devices.py` 中的 `DeviceTypeCreate` 和 `DeviceTypeUpdate`
    - 同步更新 `DeviceTypeResponse` 包含新字段
    - _Requirements: 7.4_
  - [x] 1.3 更新设备类型 API 端点，确保创建/更新/读取支持新字段
    - 修改 `app/api/v2/devices.py` 中的 create/update/get 端点
    - _Requirements: 7.4_
  - [x]* 1.4 编写后端属性测试：设备类型新字段 API 往返一致性
    - **Property 7: 设备类型新字段 API 往返一致性**
    - **Validates: Requirements 7.4**

- [x] 2. Checkpoint - 后端扩展验证
  - 确保数据库迁移脚本可执行，API 端点正确处理新字段，如有问题请询问用户。

- [x] 3. 前端核心工具函数与组合式函数
  - [x] 3.1 创建 `useDeviceTypeEditor.ts` 组合式函数
    - 在 `web/src/views/device/type/` 下创建
    - 实现 basicForm、metricsRows、displaySettings 响应式数据管理
    - 实现 addMetricRow、removeMetricRow 方法
    - 实现 datasource/stable 级联加载逻辑
    - 实现 importFromTDengine 方法（调用 TDengine 字段提取 API 并合并去重）
    - 实现 save 方法（按顺序调用设备类型 API 和设备字段 API）
    - 实现指标变更差异检测逻辑（识别新增/修改/删除的行）
    - 实现 field_code 唯一性验证函数
    - 实现显示指标选项生成函数
    - _Requirements: 2.2, 3.2, 3.3, 3.4, 3.6, 4.2, 6.1, 6.2, 6.3, 6.4, 6.5_
  - [x]* 3.2 编写属性测试：指标列表增删不变量
    - **Property 1: 指标列表增删不变量**
    - **Validates: Requirements 3.2, 3.3**
  - [x]* 3.3 编写属性测试：TDengine 导入合并去重
    - **Property 2: TDengine 导入合并去重**
    - **Validates: Requirements 3.4**
  - [x]* 3.4 编写属性测试：字段标识唯一性验证
    - **Property 3: 字段标识唯一性验证**
    - **Validates: Requirements 3.6**
  - [x]* 3.5 编写属性测试：显示指标选项与指标定义同步
    - **Property 4: 显示指标选项与指标定义同步**
    - **Validates: Requirements 4.2**
  - [x]* 3.6 编写属性测试：指标变更差异检测
    - **Property 5: 指标变更差异检测**
    - **Validates: Requirements 6.2**
  - [x]* 3.7 编写属性测试：必填字段验证
    - **Property 6: 必填字段验证**
    - **Validates: Requirements 2.4**

- [x] 4. Checkpoint - 工具函数验证
  - 确保所有属性测试通过，如有问题请询问用户。

- [x] 5. 前端标签页组件实现
  - [x] 5.1 创建 BasicPropertiesTab.vue 组件
    - 在 `web/src/views/device/type/components/` 下创建
    - 实现表单字段：type_code、type_name、device_model、datasource_code、tdengine_stable_name、is_active、description、extended_info
    - 编辑模式下禁用 type_code
    - 数据源变更时级联加载超级表
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  - [x] 5.2 创建 MetricsDefinitionTab.vue 组件
    - 在 `web/src/views/device/type/components/` 下创建
    - 使用 NDataTable 实现可编辑表格，列包含：类别、字段标识、显示名称、数据类型、单位、范围最小值/最大值、仿真模式、MON、操作
    - 实现"添加参数"按钮和行内删除按钮
    - 实现"从TDengine导入"按钮，未配置超级表时显示提示
    - field_code 编辑时实时验证唯一性
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_
  - [x] 5.3 创建 DisplaySettingsTab.vue 组件
    - 在 `web/src/views/device/type/components/` 下创建
    - 实现默认显示指标下拉选择器（选项来自 metricsRows）
    - 集成已有 IconPicker 组件
    - _Requirements: 4.1, 4.2, 4.3_
  - [x] 5.4 创建 EventRulesTab.vue 组件
    - 在 `web/src/views/device/type/components/` 下创建
    - 顶部 NAlert 显示"规则配置功能即将上线"
    - 规则名称和触发条件字段均为 disabled 状态
    - _Requirements: 5.1, 5.2, 5.3_

- [x] 6. 前端主编辑器组件与集成
  - [x] 6.1 创建 DeviceTypeEditor.vue 主容器组件
    - 在 `web/src/views/device/type/components/` 下创建
    - 使用 NDrawer（宽度 720px）+ NTabs 组织四个标签页
    - 标题显示"编辑分类 / Category Metadata"
    - 底部固定保存/取消按钮
    - 保存时调用 useDeviceTypeEditor 的 save 方法
    - _Requirements: 1.1, 1.2, 1.4, 6.1, 6.4, 6.5_
  - [x] 6.2 修改 index.vue 列表页，替换 CrudModal 为 DeviceTypeEditor
    - 修改 `web/src/views/device/type/index.vue`
    - 移除 CrudModal 相关代码
    - 集成 DeviceTypeEditor 组件
    - 新建/编辑按钮触发 DeviceTypeEditor 打开
    - 编辑模式下加载已有数据（包括指标定义列表）
    - _Requirements: 1.1, 1.3_

- [x] 7. 最终 Checkpoint
  - 确保所有测试通过，如有问题请询问用户。

## 备注

- 标记 `*` 的任务为可选任务，可跳过以加速 MVP 开发
- 每个任务引用了具体的需求编号以确保可追溯性
- Checkpoint 任务用于增量验证
- 属性测试验证通用正确性属性，单元测试验证具体示例和边界条件
