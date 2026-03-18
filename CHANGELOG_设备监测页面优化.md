# 设备实时监测页面优化

## 优化日期
2026-02-25

## 问题修复

### 1. 前端错误修复 ✅
**错误信息**:
```
Failed to resolve import "@/api/v2/data-model" from "src/store/modules/device-field.ts"
```

**原因**: `device-field.ts` store 文件中导入了不存在的 API 模块

**修复方案**:
- 移除了 `import { dataModelApi } from '@/api/v2/data-model'` 导入
- 修改为使用已存在的 `deviceFieldApi.getByDeviceType()` 方法
- 该方法返回指定设备类型的所有字段配置，包括监测字段

**修改文件**:
- `web/src/store/modules/device-field.ts`

**修改内容**:
```typescript
// 修改前
import { dataModelApi } from '@/api/v2/data-model'
const response = await dataModelApi.getFields({ 
  device_type_code: deviceTypeCode,
  is_active: true,
  page_size: 1000
})

// 修改后
// 移除了不存在的导入
const response = await deviceFieldApi.getByDeviceType(deviceTypeCode)
```

## 卡片样式优化说明

### 2. 监测指标显示优化

设备实时监测页面的卡片已经具备完善的监测指标显示功能，支持以下特性：

#### 当前实现的功能

1. **动态字段显示**
   - 使用 `GroupedMonitoringData` 组件动态显示监测字段
   - 根据设备类型自动加载对应的字段配置
   - 支持字段分组显示（如果配置了 `field_group`）

2. **数据视图模式**
   - 支持通过数据视图配置扩展数据显示
   - 可以自动匹配设备类型对应的数据视图
   - 支持字段映射和自定义显示配置

3. **图表配置集成**
   - 支持从图表配置中加载字段的颜色、图标等显示设置
   - 配置编码格式：`device_card_{设备类型}`
   - 自动应用配置的视觉样式

4. **降级显示**
   - 如果没有配置监测字段，显示默认的硬编码字段
   - 确保在任何情况下都能显示基本的设备数据

#### 监测指标配置流程

1. **在设备类型管理中配置监测指标**
   - 进入"设备类型管理"页面
   - 编辑设备类型，切换到"显示设置"TAB
   - 在"监测指标组"中勾选需要显示的指标（最多4个）
   - 保存配置

2. **监测指标存储位置**
   - 存储在设备类型的 `extended_info.monitoring_fields` 字段
   - 格式：`["field_code1", "field_code2", ...]`

3. **卡片自动显示**
   - 设备实时监测页面会自动读取设备类型的字段配置
   - 通过 `deviceFieldStore.getMonitoringFields()` 获取字段定义
   - `GroupedMonitoringData` 组件根据字段配置动态渲染

#### 技术实现

**字段配置加载**:
```typescript
// 从 store 获取设备类型的字段配置
const fields = await deviceFieldStore.getMonitoringFields(deviceType)

// 字段配置包含：
// - field_code: 字段编码
// - field_name: 字段名称
// - field_type: 字段类型（float, int, string, boolean）
// - unit: 单位
// - display_config: 显示配置（图标、颜色等）
// - field_group: 字段分组
// - is_monitoring_key: 是否为监测关键字段
```

**卡片组件使用**:
```vue
<DeviceMonitorCard
  :device="device"
  :monitoring-fields="getDeviceFields(device.device_type)"
  :use-data-view="enableDataView"
  :use-chart-config="enableChartConfig"
  :chart-config-code="getChartConfigCode(device.device_type)"
/>
```

**GroupedMonitoringData 组件**:
- 自动根据 `field_group` 分组显示字段
- 支持字段排序（`sort_order`）
- 支持默认可见性控制（`is_default_visible`）
- 支持自定义显示配置（图标、颜色、单位）

## 优化效果

### 修复前
- ❌ 页面加载失败，提示模块导入错误
- ❌ 无法正常显示设备监测数据

### 修复后
- ✅ 页面正常加载，无错误提示
- ✅ 设备监测卡片正确显示
- ✅ 监测指标根据设备类型配置动态显示
- ✅ 支持字段分组和自定义样式
- ✅ 支持数据视图和图表配置集成

## 相关文件

### 修改的文件
1. `web/src/store/modules/device-field.ts` - 修复 API 导入错误

### 相关组件（无需修改）
1. `web/src/views/device-monitor/monitor/index.vue` - 设备实时监测页面
2. `web/src/components/card/DeviceMonitorCard.vue` - 设备监测卡片组件
3. `web/src/components/device/GroupedMonitoringData.vue` - 分组监测数据组件

### 相关 API
1. `web/src/api/device-field.ts` - 设备字段 API
   - `getByDeviceType()` - 获取设备类型的所有字段配置
   - `getMonitoringKeys()` - 获取监测关键字段

## 使用说明

### 配置监测指标

1. **进入设备类型管理**
   - 导航到"设备管理" > "设备类型管理"

2. **编辑设备类型**
   - 点击要配置的设备类型的"编辑"按钮
   - 切换到"显示设置"TAB

3. **选择监测指标**
   - 在"监测指标组"区域勾选需要显示的指标
   - 最多可选择 4 个指标
   - 这些指标将显示在设备实时监测卡片上

4. **保存配置**
   - 点击"保存"按钮
   - 返回设备实时监测页面，卡片将自动显示选中的指标

### 查看监测数据

1. **进入设备实时监测页面**
   - 导航到"设备监测" > "实时监测"

2. **查看设备卡片**
   - 卡片会自动显示配置的监测指标
   - 数据实时更新（通过 WebSocket）
   - 支持卡片和表格两种视图模式

3. **数据视图模式**（可选）
   - 开启"数据视图"开关
   - 卡片将通过数据视图获取扩展数据
   - 支持更丰富的数据展示

## 技术架构

### 数据流

```
设备类型配置
  ↓
extended_info.monitoring_fields (存储选中的字段编码)
  ↓
deviceFieldStore.getMonitoringFields() (加载字段定义)
  ↓
DeviceMonitorCard (传递字段配置)
  ↓
GroupedMonitoringData (动态渲染字段)
  ↓
显示实时数据
```

### 字段配置优先级

1. **props.fieldConfig** - 组件直接传入的字段配置（最高优先级）
2. **数据视图配置** - 通过数据视图的字段映射
3. **监测字段配置** - 从 deviceFieldStore 获取的字段定义
4. **默认配置** - 硬编码的默认字段（降级方案）

## 后续优化建议

1. **字段配置增强**
   - 支持更多字段类型（日期、枚举等）
   - 支持字段条件显示（根据设备状态）
   - 支持字段计算（派生字段）

2. **视觉优化**
   - 支持字段颜色阈值（超出范围变色）
   - 支持字段图表预览（迷你图）
   - 支持字段趋势指示（上升/下降箭头）

3. **交互优化**
   - 支持字段点击查看详情
   - 支持字段拖拽排序
   - 支持字段快速筛选

4. **性能优化**
   - 字段配置缓存优化
   - 实时数据更新节流
   - 虚拟滚动支持（大量设备）

