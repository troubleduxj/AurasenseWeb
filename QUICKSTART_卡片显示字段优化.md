# 快速实施指南

## 立即执行以下步骤

### 1. 执行数据库迁移（必须）

```bash
# 连接到PostgreSQL数据库并执行
psql -U your_username -d your_database -f database/migrations/add_card_display_fields.sql
```

或者直接在数据库客户端中执行：

```sql
-- 添加新字段
ALTER TABLE t_device_field 
ADD COLUMN is_card_visible BOOLEAN DEFAULT false;

ALTER TABLE t_device_field 
ADD COLUMN card_display_order INTEGER DEFAULT 0;

-- 为焊机类型配置（根据您的实际需求调整）
UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 1 
WHERE device_type_code = 'welding' AND field_code = 'preset_current';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 2 
WHERE device_type_code = 'welding' AND field_code = 'preset_voltage';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 3 
WHERE device_type_code = 'welding' AND field_code = 'weld_current';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 4 
WHERE device_type_code = 'welding' AND field_code = 'weld_voltage';

-- 验证
SELECT field_code, field_name, is_monitoring_key, is_card_visible, card_display_order 
FROM t_device_field 
WHERE device_type_code = 'welding' 
ORDER BY card_display_order;
```

### 2. 重启后端服务（必须）

```bash
# 停止并重启后端服务
# 具体命令根据您的部署方式而定
```

### 3. 清除浏览器缓存（必须）

按 `Ctrl+Shift+R` 硬刷新页面

### 4. 验证结果

打开设备实时监测页面，应该看到：
- 焊机设备卡片只显示4个指标
- 按照您设置的顺序显示

## 修改的文件清单

✅ **数据库**：
- `database/migrations/add_card_display_fields.sql`（新增）

✅ **后端**：
- `app/models/device.py`（已修改）

✅ **前端**：
- `web/src/api/device-field.ts`（已修改）
- `web/src/store/modules/device-field.ts`（已修改）

✅ **文档**：
- `docs/实时监测卡片显示字段优化方案.md`（新增）

## 核心改动说明

### 新增字段

| 字段名 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `is_card_visible` | BOOLEAN | false | 是否在实时监测卡片上显示 |
| `card_display_order` | INTEGER | 0 | 卡片显示顺序（数值越小越靠前） |

### 筛选逻辑变更

**修改前**：筛选 `is_monitoring_key = true` 的字段
**修改后**：筛选 `is_card_visible = true` 的字段

## 常见问题

**Q：为什么还是显示错误的指标？**
A：请确保：
1. 数据库迁移已执行
2. 后端服务已重启
3. 浏览器缓存已清除

**Q：如何为其他设备类型配置？**
A：执行类似的UPDATE语句，修改对应的`device_type_code`和`field_code`

**Q：如何查看当前配置？**
A：执行查询SQL：
```sql
SELECT device_type_code, field_code, field_name, 
       is_monitoring_key, is_card_visible, card_display_order 
FROM t_device_field 
WHERE device_type_code = 'your_device_type'
ORDER BY card_display_order;
```

## 完成！

执行完以上步骤后，您的设备实时监测卡片应该能够正确显示您选择的指标了！

详细文档请查看：`docs/实时监测卡片显示字段优化方案.md`

