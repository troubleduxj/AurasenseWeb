# 设计文档

## 概述

本设计将设备类型新建/编辑界面从当前的简单 `CrudModal`（600px 模态框 + 单表单）升级为基于 `NDrawer` 的四标签页元数据集成界面。前端使用 Vue 3 + Naive UI + TypeScript，后端使用 FastAPI + Tortoise ORM。

核心改造点：
- 前端：用 `NDrawer` + `NTabs` 替换现有 `CrudModal`，新增指标定义表格组件和显示设置面板
- 后端：扩展 `DeviceType` 模型新增 `device_model`、`default_display_field`、`extended_info` 三个字段，扩展对应的 Schema 和 API
- 保存策略：前端按顺序调用多个 API（设备类型 API + 设备字段 API），非事务性但带错误回滚提示

## 架构

```mermaid
graph TB
    subgraph 前端
        A[DeviceTypeEditor.vue<br/>NDrawer + NTabs] --> B[Tab1: BasicPropertiesTab.vue]
        A --> C[Tab2: MetricsDefinitionTab.vue]
        A --> D[Tab3: DisplaySettingsTab.vue]
        A --> E[Tab4: EventRulesTab.vue]
        A --> F[useDeviceTypeEditor.ts<br/>组合式函数]
    end

    subgraph 后端API
        G[PUT/POST /api/v2/devices/types]
        H[GET/POST/PUT/DELETE /api/v2/device-field-config/device-fields]
        I[GET /api/v2/tdengine/stable-fields]
    end

    F --> G
    F --> H
    F --> I
    C --> I
```

### 前端组件层次

```
views/device/type/index.vue（列表页，入口）
└── DeviceTypeEditor.vue（NDrawer 容器）
    ├── BasicPropertiesTab.vue（基本属性表单）
    ├── MetricsDefinitionTab.vue（指标定义表格）
    │   └── 内联可编辑行
    ├── DisplaySettingsTab.vue（显示设置）
    │   └── IconPicker（已有组件）
    └── EventRulesTab.vue（事件规则占位）
```

## 组件与接口

### 1. DeviceTypeEditor.vue（主容器）

职责：管理抽屉的打开/关闭、标签页切换、统一保存逻辑。

Props/Events:
```typescript
interface DeviceTypeEditorProps {
  visible: boolean          // v-model:visible
  mode: 'add' | 'edit'
  deviceType?: DeviceTypeRecord  // 编辑模式下传入已有数据
}

interface DeviceTypeEditorEmits {
  (e: 'update:visible', value: boolean): void
  (e: 'saved'): void       // 保存成功后触发，用于刷新列表
}
```

内部使用 `NDrawer`（宽度 720px）+ `NTabs`，底部固定保存/取消按钮。

### 2. useDeviceTypeEditor.ts（组合式函数）

管理所有标签页的响应式数据和保存逻辑：

```typescript
interface UseDeviceTypeEditorOptions {
  mode: Ref<'add' | 'edit'>
  deviceType: Ref<DeviceTypeRecord | undefined>
}

interface UseDeviceTypeEditorReturn {
  // 基本属性
  basicForm: Ref<BasicFormData>
  // 指标定义
  metricsRows: Ref<MetricRow[]>
  addMetricRow: () => void
  removeMetricRow: (index: number) => void
  importFromTDengine: () => Promise<void>
  // 显示设置
  displaySettings: Ref<DisplaySettingsData>
  // 保存
  saving: Ref<boolean>
  save: () => Promise<boolean>
  // 数据源/超级表
  datasourceOptions: Ref<SelectOption[]>
  stableOptions: Ref<SelectOption[]>
  loadDatasources: () => Promise<void>
  loadStables: (datasourceCode: string) => Promise<void>
}
```

保存流程：
1. 验证基本属性表单
2. 调用 `deviceTypeApi.create` 或 `deviceTypeApi.update` 保存基本属性 + 显示设置
3. 对指标定义中新增的行调用 `POST /device-fields`，修改的行调用 `PUT /device-fields/{id}`，删除的行调用 `DELETE /device-fields/{id}`
4. 任一步骤失败则显示错误提示，不关闭抽屉

### 3. BasicPropertiesTab.vue

表单字段：

| 字段 | 组件 | 说明 |
|------|------|------|
| type_code | NInput | 编辑模式禁用 |
| type_name | NInput | 必填 |
| device_model | NInput | 设备型号，新增字段 |
| datasource_code | NSelect | TDengine 数据源，动态加载 |
| tdengine_stable_name | NSelect | 超级表，依赖数据源选择 |
| is_active | NSwitch | 状态开关 |
| description | NInput(textarea) | 描述 |
| extended_info | NInput(textarea) | JSON 格式扩展信息 |

### 4. MetricsDefinitionTab.vue

使用 `NDataTable` 实现可编辑表格：

表格列定义：

| 列名 | 字段 | 组件 | 说明 |
|------|------|------|------|
| 类别 | field_category | NSelect(TAG/COL) | 字段在 TDengine 中的角色 |
| 字段标识 | field_code | NInput | 唯一标识 |
| 显示名称 | field_name | NInput | 中文名 |
| 数据类型 | field_type | NSelect | float/int/string/boolean |
| 单位 | unit | NInput | 如 V, A, °C |
| 范围最小值 | data_range.min | NInputNumber | 可空 |
| 范围最大值 | data_range.max | NInputNumber | 可空 |
| 仿真模式 | sim_mode | NSelect | 仿真数据生成模式（可选） |
| MON | is_monitoring_key | NCheckbox | 是否监控关键字段 |
| 操作 | - | NButton(删除) | 删除该行 |

操作按钮：
- "添加参数"：在表格末尾新增空行
- "从TDengine导入"：调用 `GET /tdengine/stable-fields/{device_type_code}` 获取字段，合并到表格中（跳过已存在的 field_code）

### 5. DisplaySettingsTab.vue

| 字段 | 组件 | 说明 |
|------|------|------|
| default_display_field | NSelect | 从 metricsRows 中动态生成选项 |
| icon | IconPicker | 复用已有组件 |

### 6. EventRulesTab.vue

纯占位界面：
- 顶部 `NAlert`（type="info"）显示"规则配置功能即将上线"
- 规则名称 `NInput`（disabled）
- 触发条件 `NInput`（disabled）

## 数据模型

### 后端模型扩展（DeviceType）

在 `app/models/device.py` 的 `DeviceType` 类中新增字段：

```python
class DeviceType(TimestampMixin, BaseModel):
    # ... 现有字段 ...
    device_model = fields.CharField(max_length=100, null=True, description="设备型号")
    default_display_field = fields.CharField(max_length=50, null=True, description="默认显示指标字段编码")
    extended_info = fields.JSONField(null=True, description="扩展信息（JSON）")
```

### Schema 扩展

`app/schemas/devices.py` 中的 `DeviceTypeCreate` 和 `DeviceTypeUpdate` 新增：

```python
class DeviceTypeCreate(BaseModel):
    # ... 现有字段 ...
    device_model: Optional[str] = Field(None, max_length=100, description="设备型号")
    default_display_field: Optional[str] = Field(None, max_length=50, description="默认显示指标字段编码")
    extended_info: Optional[Dict[str, Any]] = Field(None, description="扩展信息")

class DeviceTypeUpdate(BaseModel):
    # ... 现有字段 ...
    device_model: Optional[str] = Field(None, max_length=100, description="设备型号")
    default_display_field: Optional[str] = Field(None, max_length=50, description="默认显示指标字段编码")
    extended_info: Optional[Dict[str, Any]] = Field(None, description="扩展信息")
```

### 前端数据类型

```typescript
interface BasicFormData {
  type_code: string
  type_name: string
  device_model: string | null
  datasource_code: string | null
  tdengine_stable_name: string | null
  is_active: boolean
  description: string | null
  extended_info: string | null  // JSON 字符串，提交时解析
}

interface MetricRow {
  id?: number                    // 已有记录的 ID
  field_category: 'TAG' | 'COL'
  field_code: string
  field_name: string
  field_type: string
  unit: string | null
  data_range: { min?: number; max?: number } | null
  sim_mode: string | null
  is_monitoring_key: boolean
  _isNew?: boolean               // 标记新增行
  _isDeleted?: boolean           // 标记待删除行
  _isDirty?: boolean             // 标记已修改行
}

interface DisplaySettingsData {
  default_display_field: string | null
  icon: string
}
```

### 数据库迁移

新增 SQL 迁移脚本 `database/migrations/device-type-metadata-tabs/001_add_device_type_fields.sql`：

```sql
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS device_model VARCHAR(100) NULL;
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS default_display_field VARCHAR(50) NULL;
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS extended_info JSONB NULL;
```


## 正确性属性

*属性（Property）是指在系统所有合法执行路径中都应成立的特征或行为——本质上是对系统行为的形式化陈述。属性是人类可读规格说明与机器可验证正确性保证之间的桥梁。*

### Property 1：指标列表增删不变量

*对于任意*指标参数列表和任意有效的添加/删除操作序列，添加一行后列表长度增加 1 且新行位于末尾；删除指定行后列表长度减少 1 且该行不再存在于列表中。

**Validates: Requirements 3.2, 3.3**

### Property 2：TDengine 导入合并去重

*对于任意*已有指标参数集合和任意 TDengine 返回的字段集合，导入操作后表格中不存在重复的 field_code，且所有 TDengine 字段要么已存在于原集合中（被跳过），要么被新增到表格中。

**Validates: Requirements 3.4**

### Property 3：字段标识唯一性验证

*对于任意*指标参数列表，如果存在两行或多行具有相同的 field_code，验证函数应返回失败并标识出重复项；如果所有行的 field_code 互不相同，验证函数应返回成功。

**Validates: Requirements 3.6**

### Property 4：显示指标选项与指标定义同步

*对于任意*指标参数列表，默认显示指标下拉选择器的选项集合应与指标参数列表中所有行的 field_code/field_name 对完全一致。

**Validates: Requirements 4.2**

### Property 5：指标变更差异检测

*对于任意*原始指标列表和任意编辑后的指标列表，差异检测函数应正确识别出：新增的行（有 _isNew 标记）、已修改的行（有 _isDirty 标记）、已删除的行（有 _isDeleted 标记），且三个集合互不重叠。

**Validates: Requirements 6.2**

### Property 6：必填字段验证

*对于任意*由纯空白字符组成的 type_code 或 type_name 值，表单验证应拒绝提交；*对于任意*非空非纯空白的 type_code 和 type_name 值，验证应通过。

**Validates: Requirements 2.4**

### Property 7：设备类型新字段 API 往返一致性

*对于任意*有效的 DeviceType 数据（包含 device_model、default_display_field、extended_info），通过 API 创建后再读取，返回的数据中这三个字段的值应与创建时提交的值一致。

**Validates: Requirements 7.4**

### Property 8：数据源级联加载

*对于任意*数据源选择变更，超级表选项列表应仅包含该数据源下的超级表，且之前选择的超级表值应被清空。

**Validates: Requirements 2.2**

## 错误处理

| 场景 | 处理方式 |
|------|----------|
| 基本属性表单验证失败 | 阻止保存，高亮错误字段，显示 NMessage 错误提示 |
| 指标定义 field_code 重复 | 在表格行内标红重复字段，阻止保存 |
| TDengine 导入时未配置超级表 | 显示 NMessage.warning 提示用户先配置超级表 |
| TDengine 导入接口调用失败 | 显示 NMessage.error 提示网络或服务错误 |
| 保存基本属性 API 失败 | 显示错误提示，保留抽屉打开状态和用户数据 |
| 保存指标定义 API 部分失败 | 显示部分成功/失败的详细提示，保留抽屉打开 |
| extended_info JSON 格式无效 | 在基本属性表单中提示 JSON 格式错误 |
| 数据源加载失败 | 显示 NMessage.warning，数据源下拉为空 |
| 超级表加载失败 | 显示 NMessage.warning，超级表下拉为空 |

## 测试策略

### 单元测试

使用 Vitest 进行单元测试，覆盖以下场景：

- 基本属性表单验证逻辑（必填字段、JSON 格式校验）
- 指标参数行的增删操作
- TDengine 字段导入合并逻辑
- field_code 唯一性验证
- 显示指标选项生成逻辑
- 指标变更差异检测逻辑
- 后端 Schema 验证（新增字段的序列化/反序列化）

### 属性测试

使用 fast-check 库进行属性测试，每个属性测试至少运行 100 次迭代。

每个测试用注释标注对应的设计属性：
- **Feature: device-type-metadata-tabs, Property 1: 指标列表增删不变量**
- **Feature: device-type-metadata-tabs, Property 2: TDengine 导入合并去重**
- **Feature: device-type-metadata-tabs, Property 3: 字段标识唯一性验证**
- **Feature: device-type-metadata-tabs, Property 4: 显示指标选项与指标定义同步**
- **Feature: device-type-metadata-tabs, Property 5: 指标变更差异检测**
- **Feature: device-type-metadata-tabs, Property 6: 必填字段验证**
- **Feature: device-type-metadata-tabs, Property 7: 设备类型新字段 API 往返一致性**（后端 pytest + hypothesis）
- **Feature: device-type-metadata-tabs, Property 8: 数据源级联加载**

前端属性测试使用 Vitest + fast-check，后端属性测试使用 pytest + hypothesis。

### 测试分工

- 单元测试：验证具体示例、边界条件、错误场景
- 属性测试：验证跨所有输入的通用属性
- 两者互补，共同提供全面的测试覆盖
