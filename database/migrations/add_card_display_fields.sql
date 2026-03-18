-- ============================================
-- 设备实时监测卡片显示字段优化
-- 添加 is_card_visible 和 card_display_order 字段
-- ============================================

-- 1. 添加新字段
ALTER TABLE t_device_field 
ADD COLUMN is_card_visible BOOLEAN DEFAULT false;

ALTER TABLE t_device_field 
ADD COLUMN card_display_order INTEGER DEFAULT 0;

-- 添加字段注释
COMMENT ON COLUMN t_device_field.is_card_visible IS '是否在实时监测卡片上显示';
COMMENT ON COLUMN t_device_field.card_display_order IS '卡片显示顺序（数值越小越靠前，0表示不显示）';

-- 2. 为焊机类型设置卡片显示配置（示例）
-- 根据您的实际需求调整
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

-- 3. 验证修改结果
SELECT 
    field_code, 
    field_name, 
    is_monitoring_key AS is_monitoring, 
    is_card_visible AS card_visible, 
    card_display_order AS display_order,
    sort_order
FROM t_device_field 
WHERE device_type_code = 'welding' 
ORDER BY card_display_order, sort_order;

-- 4. 查看所有设备类型的配置情况
SELECT 
    device_type_code,
    COUNT(*) AS total_fields,
    SUM(CASE WHEN is_monitoring_key = true THEN 1 ELSE 0 END) AS monitoring_fields,
    SUM(CASE WHEN is_card_visible = true THEN 1 ELSE 0 END) AS card_visible_fields
FROM t_device_field 
GROUP BY device_type_code;

