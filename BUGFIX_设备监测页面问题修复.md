# 设备监测页面问题修复

## 修复日期
2026-02-25

## 问题描述

### 问题1：设备分类编辑中显示设置里勾选的4个指标未正确显示
**现象**：在设备分类编辑的"显示设置"TAB中勾选的监测指标，没有显示在设备实时监测卡片中。

**根本原因**：
1. 缺少必要的函数定义：`getDeviceFields()`、`getDeviceTypeInfo()`、`getDeviceTypeColorTheme()`
2. 这些函数在模板中被调用，但在脚本中没有定义，导致无法获取设备字段配置
3. 字段名不匹配：WebSocket返回的字段名（如`weld_current`）与配置中的字段名（如`welding_current`）不一致

### 问题2：选择"全部设备类型"时只显示焊机类别
**现象**：在设备实时监测页面的搜索框中，当设备类型选择"全部设备类型"时，只展示了"焊机"类别的实时监测卡片。

**根本原因**：
1. `filterType`初始值设置为`"welding"`，导致页面加载时自动选择焊机类型
2. 筛选逻辑中，当`filterType`为空字符串时，仍然会进行类型筛选，导致过滤掉所有设备
3. WebSocket连接初始化时强制使用"welding"作为默认类型
4. WebSocket URL构建时，即使`deviceType`为空字符串，仍然添加`type_code`参数，导致后端只返回特定类型的设备

## 修复内容

### 1. 添加缺失的函数定义（monitor/index.vue）

在 `web/src/views/device-monitor/monitor/index.vue` 中添加以下函数：

#### `getDeviceFields(deviceType: string)`
- 功能：从`deviceFieldStore`获取指定设备类型的字段配置
- 返回：字段配置数组，包含`is_monitoring_key`等属性

#### `getDeviceTypeInfo(deviceType: string)`
- 功能：获取设备类型的详细信息（type_code、type_name）
- 返回：设备类型信息对象

#### `getDeviceTypeColorTheme(deviceType: string)`
- 功能：从设备类型的`extended_info.card_color_theme`中提取主题颜色
- 返回：颜色主题字符串（如'blue'、'orange'等）

#### `getDeviceStatus(device: any)`
- 功能：获取设备状态，优先使用`device_status`字段
- 返回：设备状态字符串

#### `formatFieldValue(value: any, field: any)`
- 功能：根据字段类型格式化显示值
- 支持：float、int、boolean等类型的格式化

### 2. 修复字段名不匹配问题（DeviceMonitorCard.vue）

在 `web/src/components/card/DeviceMonitorCard.vue` 的 `formatMetricValue` 函数中：

```javascript
// 修改前：直接使用field.field_code查找值
const value = displayData.value[field.field_code];

// 修改后：尝试多种可能的字段名
let value = displayData.value[field.field_code];
if (value === null || value === undefined || value === "") {
  const possibleKeys = [
    field.field_code,
    field.field_code.replace('weld_', 'welding_'),
    field.field_code.replace('welding_', 'weld_'),
  ];
  
  for (const key of possibleKeys) {
    if (displayData.value[key] !== null && displayData.value[key] !== undefined) {
      value = displayData.value[key];
      break;
    }
  }
}
```

这样可以处理字段名的变体，如：
- `weld_current` ↔ `welding_current`
- `weld_voltage` ↔ `welding_voltage`

### 3. 修复"全部设备类型"筛选逻辑（monitor/index.vue）

#### 修改默认filterType值
```typescript
// 修改前
const filterType = ref<string>("welding");

// 修改后
const filterType = ref<string>(""); // 默认显示所有设备类型
```

#### 修复筛选逻辑
```typescript
// 修改前
if (filterType.value) {
  filtered = filtered.filter((device) => {
    return device.device_type === filterType.value;
  });
}

// 修改后
if (filterType.value && filterType.value !== "") {
  filtered = filtered.filter((device) => {
    return device.device_type === filterType.value;
  });
} else {
  console.log("显示所有设备类型，不进行类型筛选");
}
```

#### 修复WebSocket初始化逻辑
```typescript
// 修改前
const defaultDeviceType = "welding";
subscribeDeviceType(defaultDeviceType);

// 修改后
subscribeDeviceType(""); // 空字符串表示订阅所有设备类型
```

#### 修复设备类型处理逻辑
```typescript
// 修改前
const deviceType = item.type_code || item.device_type || filterType.value || "welding";

// 修改后
const deviceType = item.type_code || item.device_type || "unknown";
```

### 4. 修复WebSocket URL构建逻辑（useWebSocket.js）

在 `web/src/composables/useWebSocket.js` 的 `buildWebSocketUrl` 函数中：

```javascript
// 修改前
const currentDeviceType = deviceType?.value !== undefined ? deviceType.value : deviceType;
if (currentDeviceType) {
  params.append("type_code", currentDeviceType);
}

// 修改后
const currentDeviceType = deviceType?.value !== undefined ? deviceType.value : deviceType;
// 只有当deviceType不为空字符串时才添加type_code参数
if (currentDeviceType && currentDeviceType !== "") {
  params.append("type_code", currentDeviceType);
  console.log("🔗 [buildWebSocketUrl] 添加type_code参数:", currentDeviceType);
} else {
  console.log("🔗 [buildWebSocketUrl] deviceType为空，不添加type_code参数（获取所有设备类型）");
}
```

这样确保当选择"全部设备类型"时，WebSocket不会发送`type_code`参数，后端会返回所有设备类型的数据。

### 5. 添加调试日志

在 `DeviceMonitorCard.vue` 的 `displayFields` 计算属性和 `formatMetricValue` 函数中添加调试日志：
- 输出接收到的`monitoringFields`
- 输出每个字段的`is_monitoring_key`属性
- 输出过滤后的字段数量
- 输出字段值的查找过程

## 待验证事项

### 问题1的进一步排查
虽然已经添加了必要的函数，但还需要验证：

1. **设备分类编辑保存逻辑**：
   - 检查设备分类编辑页面中，勾选监测指标后是否正确保存`is_monitoring_key=true`
   - 路径：`web/src/views/device-config/device-types/components/DeviceTypeForm.vue`
   - 需要确认"显示设置"TAB中的勾选操作是否正确更新字段的`is_monitoring_key`属性

2. **后端API返回数据**：
   - 验证`/v2/device/config/device-fields/{deviceTypeCode}`接口返回的数据中，`is_monitoring_key`字段是否正确
   - 检查数据库中`device_fields`表的`is_monitoring_key`字段值

3. **字段配置缓存**：
   - 如果修改了字段配置，需要清除缓存：调用`deviceFieldStore.clearCache()`
   - 或者调用后端API：`/v2/device/config/device-fields/cache/clear`

## 测试建议

### 测试问题1修复（监测指标显示）

1. **清除浏览器缓存并刷新页面**
2. **打开浏览器开发者工具，查看Console日志**
3. **进入设备实时监测页面**
4. **观察日志输出**：
   ```
   displayFields: 收到的monitoringFields: [...]
   字段 preset_current: is_monitoring_key=true, 是否显示=true
   字段 preset_voltage: is_monitoring_key=true, 是否显示=true
   字段 weld_current: is_monitoring_key=true, 是否显示=true
   字段 weld_voltage: is_monitoring_key=true, 是否显示=true
   displayFields: 过滤后的字段数量: 4
   
   formatMetricValue: 字段=预设电流(preset_current), 初始值=45.029
   formatMetricValue: 字段=焊接电流(weld_current), 初始值=undefined
   formatMetricValue: 尝试其他字段名: ['weld_current', 'welding_current', 'weld_current']
   formatMetricValue: 找到值 weld_current=84.686
   ```

5. **验证卡片显示**：
   - 卡片中应该显示4个监测指标
   - 指标名称应该完整显示（如"预设电流"、"预设电压"、"焊接电流"、"焊接电压"）
   - 指标值应该正确显示（不是"--"）

6. **如果仍然显示不正确**：
   - 检查设备分类编辑页面，确认已勾选4个指标
   - 检查字段的`field_code`是否与WebSocket返回的字段名匹配
   - 查看Console日志中的字段查找过程

### 测试问题2修复（全部设备类型）

1. **刷新页面**
2. **观察设备类型下拉框**：
   - 应该默认显示"全部设备类型"
   - 不应该自动选择"焊机"

3. **观察WebSocket连接日志**：
   ```
   🔗 [buildWebSocketUrl] deviceType为空，不添加type_code参数（获取所有设备类型）
   🔗 [buildWebSocketUrl] 最终URL: ws://localhost:8001/api/v2/devices/realtime-data/ws?token=...&page=1&page_size=20
   ```
   注意：URL中不应该包含`type_code`参数

4. **观察设备数据**：
   ```
   ✅ 更新分页信息: 共XXX个设备，当前第1页，每页20个
   ```
   设备总数应该是所有类型的设备总和，不应该只是1个

5. **验证页面显示**：
   - 页面应该显示所有设备类型的设备卡片（焊机、切割机等）
   - 不应该只显示焊机

6. **切换设备类型测试**：
   - 选择"焊机" → 应该只显示焊机类型的设备
   - 选择"切割机" → 应该只显示切割机类型的设备
   - 选择"全部设备类型" → 应该显示所有设备

### 常见问题排查

#### 问题：监测指标仍然不显示

**可能原因1**：字段配置中`is_monitoring_key`未设置为`true`

**解决方案**：
1. 进入"设备分类管理"页面
2. 编辑对应的设备类型（如"焊机"）
3. 切换到"显示设置"TAB
4. 勾选需要显示的监测指标（最多4个）
5. 点击"保存"
6. 刷新设备实时监测页面

**可能原因2**：字段名不匹配

**解决方案**：
1. 查看Console日志中的字段查找过程
2. 如果日志显示"最终未找到值"，说明字段名完全不匹配
3. 需要在`formatMetricValue`函数中添加更多的字段名变体

**可能原因3**：字段配置缓存未更新

**解决方案**：
1. 清除浏览器缓存
2. 或者调用后端API清除缓存：`POST /api/v2/device/config/device-fields/cache/clear`

#### 问题：全部设备类型仍然只显示焊机

**可能原因1**：后端WebSocket未正确处理空的`type_code`参数

**解决方案**：
1. 检查后端WebSocket端点的实现
2. 确认当`type_code`参数为空或不存在时，返回所有设备类型的数据
3. 检查后端日志，确认接收到的请求参数

**可能原因2**：数据库中只有焊机类型的设备

**解决方案**：
1. 检查数据库中是否有其他类型的设备数据
2. 如果没有，添加测试数据

**可能原因3**：前端缓存问题

**解决方案**：
1. 硬刷新页面（Ctrl+Shift+R 或 Cmd+Shift+R）
2. 清除浏览器缓存
3. 重启开发服务器

## 相关文件

### 修改的文件
1. `web/src/views/device-monitor/monitor/index.vue` - 主要修复文件
2. `web/src/components/card/DeviceMonitorCard.vue` - 添加调试日志

### 相关文件（未修改，但需要检查）
1. `web/src/views/device-config/device-types/components/DeviceTypeForm.vue` - 设备分类编辑表单
2. `web/src/store/modules/device-field.ts` - 设备字段Store
3. `web/src/api/device-field.ts` - 设备字段API

## 后续优化建议

1. **字段配置UI优化**：
   - 在设备分类编辑的"显示设置"TAB中，明确标注哪些字段会显示在监测卡片中
   - 添加预览功能，实时查看卡片显示效果

2. **错误提示优化**：
   - 当没有勾选监测指标时，在卡片中显示友好的提示信息
   - 引导用户到设备分类编辑页面进行配置

3. **性能优化**：
   - 考虑在页面加载时预加载所有设备类型的字段配置
   - 已实现：`deviceFieldStore.batchGetMonitoringFields(deviceTypeCodes)`

4. **数据一致性**：
   - 添加字段配置变更的实时通知机制
   - 当管理员修改字段配置后，自动刷新所有用户的页面缓存

