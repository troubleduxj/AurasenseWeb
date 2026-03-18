-- ============================================
-- 为切割机类型配置卡片显示字段
-- ============================================

-- 1. 为切割机类型设置卡片显示配置
UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 1 
WHERE device_type_code = 'cutter' AND field_code = 'cutting_speed';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 2 
WHERE device_type_code = 'cutter' AND field_code = 'arc_voltage';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 3 
WHERE device_type_code = 'cutter' AND field_code = 'gas_pressure';

UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 4 
WHERE device_type_code = 'cutter' AND field_code = 'nozzle_temperature';

-- 2. 验证修改结果
SELECT 
    field_code, 
    field_name, 
    is_monitoring_key AS is_monitoring, 
    is_card_visible AS card_visible, 
    card_display_order AS display_order
FROM t_device_field 
WHERE device_type_code = 'cutter' 
ORDER BY card_display_order, field_code;

-- 3. 查看所有设备类型的配置情况
SELECT 
    device_type_code,
    COUNT(*) AS total_fields,
    SUM(CASE WHEN is_monitoring_key = true THEN 1 ELSE 0 END) AS monitoring_fields,
    SUM(CASE WHEN is_card_visible = true THEN 1 ELSE 0 END) AS card_visible_fields
FROM t_device_field 
GROUP BY device_type_code;

