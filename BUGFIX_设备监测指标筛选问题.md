# 设备监测指标筛选问题修复

## 修复日期
2026-02-25

## 问题描述

用户在"设备分类编辑 → 显示设置"界面中勾选了特定的监测指标（例如勾选了排序1、2、5、6），但设备实时监测卡片上却显示了排序1、2、3、4的指标，而不是用户实际勾选的指标。

### 用户期望
- 数据库中有6个TAG监测指标
- 用户勾选了排序1、2、5、6的指标
- 设备卡片应该只显示这4个勾选的指标

### 实际情况
- 设备卡片显示了排序1、2、3、4的指标
- 显示的是按`sort_order`排序的前N个字段，而不是用户勾选的字段

## 问题根源

### 数据库设计

`device_field`表中有一个关键字段：

```python
is_monitoring_key = fields.BooleanField(default=False, description="是否为实时监控关键字段")
```

- `is_monitoring_key = True`：表示该字段被勾选为监测指标，应该在设备卡片上显示
- `is_monitoring_key = False`：表示该字段未被勾选，不应该在设备卡片上显示

### 后端API问题

**文件**：`app/api/v2/device_field_config.py`

**问题代码**（第143-150行）：

```python
# 构建查询条件
query = DeviceField.filter(
    device_type_code=device_type_code,
    is_active=True  # ❌ 只筛选了 is_active，没有筛选 is_monitoring_key
)

if field_category:
    query = query.filter(field_category=field_category)

# 获取字段配置
fields = await query.order_by('sort_order', 'field_name').all()
```

**问题**：
- API返回了所有`is_active=True`的字段
- 没有筛选`is_monitoring_key=True`的字段
- 导致前端收到了所有字段，而不仅仅是监测字段

### 前端Store问题

**文件**：`web/src/store/modules/device-field.ts`

**问题代码**（第120-126行）：

```typescript
let fields: DeviceField[] = []
if (response.success && response.data) {
  const items = Array.isArray(response.data) ? response.data : []
  // 按 sort_order 排序
  items.sort((a: any, b: any) => (a.sort_order || 0) - (b.sort_order || 0))
  fields = items as DeviceField[]  // ❌ 没有筛选 is_monitoring_key
}
```

**问题**：
- 前端接收到后端返回的所有字段后，直接使用
- 没有筛选`is_monitoring_key=true`的字段
- 导致设备卡片显示了所有字段，而不是用户勾选的监测字段

## 修复方案

### 方案选择

有两种修复方案：

#### 方案1：后端筛选（推荐）✅

**优点**：
- 减少网络传输数据量
- 前端逻辑更简单
- 性能更好

**缺点**：
- 需要修改后端API
- 可能影响其他使用该API的地方

#### 方案2：前端筛选

**优点**：
- 不需要修改后端
- 改动范围小

**缺点**：
- 传输了不必要的数据
- 前端需要额外的筛选逻辑

### 最终选择：前端筛选（方案2）

考虑到：
1. 后端API可能被其他地方使用（如设备字段配置管理页面），需要返回所有字段
2. 前端筛选逻辑简单，只需要一行代码
3. 改动范围小，风险低

因此选择在前端store中进行筛选。

## 修复内容

### 修复：前端Store筛选逻辑

**文件**：`web/src/store/modules/device-field.ts`

**修改位置**：第120-132行

**修改前**：

```typescript
let fields: DeviceField[] = []
if (response.success && response.data) {
  const items = Array.isArray(response.data) ? response.data : []
  // 按 sort_order 排序
  items.sort((a: any, b: any) => (a.sort_order || 0) - (b.sort_order || 0))
  fields = items as DeviceField[]
}
```

**修改后**：

```typescript
let fields: DeviceField[] = []
if (response.success && response.data) {
  const items = Array.isArray(response.data) ? response.data : []
  // 筛选监测关键字段（is_monitoring_key = true）
  const monitoringFields = items.filter((item: any) => item.is_monitoring_key === true)
  // 按 sort_order 排序
  monitoringFields.sort((a: any, b: any) => (a.sort_order || 0) - (b.sort_order || 0))
  fields = monitoringFields as DeviceField[]
  
  console.log(
    `[DeviceFieldStore] 设备类型 ${deviceTypeCode}: 总字段 ${items.length} 个, 监测字段 ${fields.length} 个`
  )
}
```

**关键改动**：
1. 添加了`filter`筛选，只保留`is_monitoring_key === true`的字段
2. 添加了日志输出，方便调试和验证

## 数据流程说明

### 修复前的流程

```
数据库 (6个字段，其中4个 is_monitoring_key=true)
  ↓
后端API (返回所有6个字段)
  ↓
前端Store (接收6个字段，按 sort_order 排序)
  ↓
设备卡片 (显示前4个字段：排序1、2、3、4) ❌ 错误
```

### 修复后的流程

```
数据库 (6个字段，其中4个 is_monitoring_key=true)
  ↓
后端API (返回所有6个字段)
  ↓
前端Store (筛选出4个 is_monitoring_key=true 的字段，按 sort_order 排序)
  ↓
设备卡片 (显示用户勾选的4个字段：排序1、2、5、6) ✅ 正确
```

## 示例场景

### 数据库中的字段配置

假设焊机类型有以下字段：

| field_code | field_name | sort_order | is_monitoring_key | is_active |
|------------|------------|------------|-------------------|-----------|
| welding_current | 焊接电流 | 1 | ✅ true | true |
| welding_voltage | 焊接电压 | 2 | ✅ true | true |
| welding_speed | 焊接速度 | 3 | ❌ false | true |
| wire_feed_speed | 送丝速度 | 4 | ❌ false | true |
| gas_flow_rate | 气体流量 | 5 | ✅ true | true |
| arc_length | 弧长 | 6 | ✅ true | true |

用户在"显示设置"中勾选了：焊接电流、焊接电压、气体流量、弧长

### 修复前的行为

**后端返回**：所有6个字段

**前端处理**：
```javascript
// 按 sort_order 排序后的所有字段
[
  { field_code: 'welding_current', sort_order: 1 },
  { field_code: 'welding_voltage', sort_order: 2 },
  { field_code: 'welding_speed', sort_order: 3 },    // ❌ 未勾选但显示了
  { field_code: 'wire_feed_speed', sort_order: 4 },  // ❌ 未勾选但显示了
  { field_code: 'gas_flow_rate', sort_order: 5 },
  { field_code: 'arc_length', sort_order: 6 },
]
```

**设备卡片显示**：前4个字段
- 焊接电流 ✅
- 焊接电压 ✅
- 焊接速度 ❌（未勾选）
- 送丝速度 ❌（未勾选）

### 修复后的行为

**后端返回**：所有6个字段

**前端处理**：
```javascript
// 筛选 is_monitoring_key=true 的字段
const monitoringFields = items.filter(item => item.is_monitoring_key === true)

// 结果：
[
  { field_code: 'welding_current', sort_order: 1 },
  { field_code: 'welding_voltage', sort_order: 2 },
  { field_code: 'gas_flow_rate', sort_order: 5 },
  { field_code: 'arc_length', sort_order: 6 },
]
```

**设备卡片显示**：用户勾选的4个字段
- 焊接电流 ✅
- 焊接电压 ✅
- 气体流量 ✅
- 弧长 ✅

## 测试步骤

### 1. 准备测试数据

在数据库中设置测试数据：

```sql
-- 假设焊机类型有6个字段
UPDATE device_field 
SET is_monitoring_key = true 
WHERE device_type_code = 'welding' 
  AND field_code IN ('welding_current', 'welding_voltage', 'gas_flow_rate', 'arc_length');

UPDATE device_field 
SET is_monitoring_key = false 
WHERE device_type_code = 'welding' 
  AND field_code IN ('welding_speed', 'wire_feed_speed');
```

### 2. 清除缓存

```bash
# 清除前端缓存
# 在浏览器中按 Ctrl+Shift+R 硬刷新

# 或者清除后端缓存
curl -X POST http://localhost:8000/api/v2/device/config/device-fields/cache/clear
```

### 3. 验证修复

1. **打开设备实时监测页面**
2. **查看浏览器Console日志**，应该看到：
   ```
   [DeviceFieldStore] 设备类型 welding: 总字段 6 个, 监测字段 4 个
   ```
3. **查看设备卡片**，应该只显示4个勾选的监测指标
4. **验证字段顺序**，应该按`sort_order`排序（1、2、5、6）

### 4. 测试不同设备类型

重复以上步骤，测试其他设备类型（如切割机、机器人等）

## 相关文件

### 修改的文件
1. `web/src/store/modules/device-field.ts` - 前端字段配置Store

### 相关但未修改的文件
1. `app/api/v2/device_field_config.py` - 后端字段配置API
2. `app/models/device.py` - DeviceField模型定义
3. `web/src/api/device-field.ts` - 前端API接口定义
4. `web/src/views/device-monitor/monitor/index.vue` - 设备监测页面
5. `web/src/components/device/GroupedMonitoringData.vue` - 监测指标组件

## 注意事项

### 1. 缓存问题

修复后需要清除缓存，否则可能仍然显示旧数据：

**前端缓存**：
- 浏览器缓存：Ctrl+Shift+R 硬刷新
- Store缓存：会在页面刷新后自动重新加载

**后端缓存**：
- API缓存：调用清除缓存接口

### 2. 数据一致性

确保数据库中的`is_monitoring_key`字段设置正确：
- 用户在"显示设置"中勾选的字段，`is_monitoring_key`应该为`true`
- 未勾选的字段，`is_monitoring_key`应该为`false`

### 3. 性能考虑

虽然前端筛选会传输一些不必要的数据，但考虑到：
- 字段配置数据量很小（通常每个设备类型只有几十个字段）
- 有缓存机制，不会频繁请求
- 前端筛选性能开销可以忽略不计

因此性能影响可以忽略。

## 后续优化建议

### 1. 后端API优化（可选）

如果后续发现性能问题，可以考虑在后端API中添加筛选参数：

```python
@router.get("/device-fields/{device_type_code}")
async def get_device_field_config(
    device_type_code: str,
    monitoring_only: bool = Query(False, description="是否只返回监测字段"),
    ...
):
    query = DeviceField.filter(
        device_type_code=device_type_code,
        is_active=True
    )
    
    if monitoring_only:
        query = query.filter(is_monitoring_key=True)
    
    fields = await query.order_by('sort_order', 'field_name').all()
    ...
```

### 2. 前端API调用优化

前端调用时可以指定只获取监测字段：

```typescript
const response = await deviceFieldApi.getByDeviceType(deviceTypeCode, {
  monitoring_only: true
})
```

### 3. 添加单元测试

为字段筛选逻辑添加单元测试，确保功能正确：

```typescript
describe('DeviceFieldStore', () => {
  it('should filter monitoring fields only', async () => {
    const fields = await deviceFieldStore.getMonitoringFields('welding')
    expect(fields.every(f => f.is_monitoring_key === true)).toBe(true)
  })
})
```

## 总结

本次修复解决了设备监测指标显示不正确的问题：

✅ **修复前**：显示所有字段的前N个（按sort_order排序）
✅ **修复后**：只显示用户勾选的监测字段（is_monitoring_key=true）

**核心改动**：在前端Store中添加了`is_monitoring_key`字段的筛选逻辑

**影响范围**：
- 设备实时监测页面的设备卡片
- 所有使用`deviceFieldStore.getMonitoringFields()`的地方

**测试验证**：需要清除缓存后测试，确保显示的是用户实际勾选的监测指标

**修复完成！** 🎉

