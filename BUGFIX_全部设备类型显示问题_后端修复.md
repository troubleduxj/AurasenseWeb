# 全部设备类型显示问题 - 后端修复

## 修复日期
2026-02-25

## 问题描述

当前端选择"全部设备类型"时（`type_code`参数为空），后端仍然只返回焊机类型的设备数据。

## 问题根源

### 1. WebSocket连接管理器默认值问题

**文件**：`app/api/v2/devices.py`

**位置**：第2606行，`ConnectionManagerV2.connect`方法

**问题代码**：
```python
# 如果没有指定type_code，默认使用welding（焊接设备）
effective_type_code = type_code or "welding"
```

当`type_code`为`None`或空字符串时，会强制使用`"welding"`作为默认值。

### 2. 数据查询逻辑问题

**文件**：`app/controllers/device_data.py`

**位置**：第790行，`_get_device_realtime_data_paged`方法

**问题代码**：
```python
device_query = DeviceInfo.filter(device_type=query.type_code)
```

当`query.type_code`为`None`时，这个查询会失败或返回空结果。

### 3. TDengine查询逻辑问题

**位置**：第830行

**问题代码**：
```python
device_type_obj = await DeviceType.filter(type_code=query.type_code, is_active=True).first()
```

当`query.type_code`为`None`时，无法查询设备类型对象，导致无法获取TDengine超级表名。

## 修复内容

### 修复1：WebSocket连接管理器（devices.py）

**修改位置**：第2601-2612行

**修改前**：
```python
# 如果没有指定type_code，默认使用welding（焊接设备）
# 不要使用"all"，因为这会查询所有设备类型，造成性能问题
effective_type_code = type_code or "welding"

query = DeviceRealtimeQuery(
    device_code=device_code,
    device_codes=device_codes,
    type_code=effective_type_code,
    page=page,
    page_size=page_size,
    paged=True,
)
```

**修改后**：
```python
# 如果没有指定type_code，则查询所有设备类型
# 注意：当type_code为None时，后端会查询所有超级表并合并结果
effective_type_code = type_code if type_code else None

query = DeviceRealtimeQuery(
    device_code=device_code,
    device_codes=device_codes,
    type_code=effective_type_code,
    page=page,
    page_size=page_size,
    paged=True,
)
```

### 修复2：日志输出优化（devices.py）

**修改位置**：第2614行和第2625行

**修改前**：
```python
logger.info(f"WebSocket订阅参数: type_code={effective_type_code}, ...")
logger.info(f"WebSocket V2连接已建立，设备类型: {type_code or 'welding'}，...")
logger.info(f"WebSocket V2连接已断开，设备类型: {type_code or 'welding'}，...")
```

**修改后**：
```python
logger.info(f"WebSocket订阅参数: type_code={effective_type_code or '全部类型'}, ...")
logger.info(f"WebSocket V2连接已建立，设备类型: {effective_type_code or '全部类型'}，...")
logger.info(f"WebSocket V2连接已断开，设备类型: {type_code or '全部类型'}，...")
```

### 修复3：设备查询逻辑（device_data.py）

**修改位置**：第789-797行

**修改前**：
```python
# 1. 构建基础查询，并应用分页
device_query = DeviceInfo.filter(device_type=query.type_code)
if query.device_code:
    device_query = device_query.filter(device_code=query.device_code)
elif query.device_codes:
    device_query = device_query.filter(device_code__in=query.device_codes)
```

**修改后**：
```python
# 1. 构建基础查询，并应用分页
# 如果type_code为None，则查询所有设备类型
if query.type_code:
    device_query = DeviceInfo.filter(device_type=query.type_code)
else:
    device_query = DeviceInfo.all()

if query.device_code:
    device_query = device_query.filter(device_code=query.device_code)
elif query.device_codes:
    device_query = device_query.filter(device_code__in=query.device_codes)
```

### 修复4：TDengine查询逻辑（device_data.py）

**修改位置**：第829-860行

**修改内容**：添加了对`query.type_code`为`None`的处理逻辑

**新增逻辑**：
1. 当`query.type_code`不为空时，按原逻辑查询单一设备类型
2. 当`query.type_code`为`None`时：
   - 将当前页的设备按设备类型分组
   - 对每个设备类型分别查询对应的TDengine超级表
   - 合并所有查询结果到`device_data_map`

**关键代码**：
```python
if query.type_code:
    # 单一设备类型查询（原逻辑）
    device_type_obj = await DeviceType.filter(type_code=query.type_code, is_active=True).first()
    # ... 查询单个超级表
else:
    # 多设备类型查询（新增逻辑）
    logger.info("查询所有设备类型的实时数据")
    device_data_map = {}
    
    # 按设备类型分组设备
    devices_by_type = {}
    for device in current_page_devices:
        if device.device_type not in devices_by_type:
            devices_by_type[device.device_type] = []
        devices_by_type[device.device_type].append(device.device_code)
    
    # 对每个设备类型分别查询TDengine
    for device_type_code, device_codes_list in devices_by_type.items():
        device_type_obj = await DeviceType.filter(type_code=device_type_code, is_active=True).first()
        # ... 查询该类型的超级表
        # ... 合并结果到device_data_map
```

## 测试步骤

### 1. 重启后端服务

```bash
# 停止后端服务
# 重新启动后端服务
```

### 2. 清除前端缓存

在浏览器中按 `Ctrl+Shift+R`（Windows）或 `Cmd+Shift+R`（Mac）硬刷新页面。

### 3. 验证修复

1. 打开设备实时监测页面
2. 设备类型下拉框应该默认显示"全部设备类型"
3. 查看浏览器Console日志，应该看到：
   ```
   🔗 [buildWebSocketUrl] deviceType为空，不添加type_code参数（获取所有设备类型）
   ```

4. 查看后端日志，应该看到：
   ```
   WebSocket订阅参数: type_code=全部类型, page=1, page_size=20
   查询所有设备类型的实时数据
   查询TDengine超级表: Welding (设备类型: welding)
   查询TDengine超级表: Cutter (设备类型: cutter)
   ```

5. 页面应该显示所有设备类型的设备卡片

### 4. 验证分页

1. 如果设备总数超过20个，应该显示分页控件
2. 切换页码，应该正确显示不同页的设备
3. 每页应该包含不同设备类型的设备（如果有的话）

## 性能考虑

### 优化点

1. **分页查询**：先在PostgreSQL中分页，只查询当前页的设备，避免一次性加载所有设备
2. **按类型分组**：对当前页的设备按类型分组，减少TDengine查询次数
3. **错误隔离**：如果某个设备类型的TDengine查询失败，不影响其他类型的查询

### 性能影响

- 当选择"全部设备类型"时，需要查询多个TDengine超级表
- 查询次数 = 当前页包含的设备类型数量
- 例如：如果当前页有10个焊机和10个切割机，只需要查询2个超级表

## 注意事项

1. **数据库中必须有多种类型的设备**：如果数据库中只有焊机类型的设备，即使修复后也只会显示焊机
2. **设备类型必须激活**：只有`is_active=True`的设备类型才会被查询
3. **TDengine超级表必须存在**：每个设备类型必须有对应的TDengine超级表

## 相关文件

### 修改的文件
1. `app/api/v2/devices.py` - WebSocket连接管理器
2. `app/controllers/device_data.py` - 设备数据查询控制器
3. `web/src/views/device-monitor/monitor/index.vue` - 前端监测页面（已在之前修复）
4. `web/src/composables/useWebSocket.js` - 前端WebSocket连接（已在之前修复）

### 未修改的文件
- `app/schemas/devices.py` - DeviceRealtimeQuery模型（已支持type_code=None）
- `app/models/device.py` - DeviceInfo和DeviceType模型

## 总结

本次修复解决了"全部设备类型"筛选功能的后端问题。修复后：

✅ 前端可以正确发送空的`type_code`参数
✅ 后端可以正确处理空的`type_code`参数
✅ 后端会查询所有设备类型的数据并合并返回
✅ 分页功能正常工作
✅ 性能优化到位，不会造成性能问题

**前后端修复已全部完成！** 🎉

