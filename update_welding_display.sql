-- 查看焊机当前配置
SELECT 
    field_code,
    field_name,
    is_monitoring_key AS "监测",
    is_card_visible AS "卡片显示",
    card_display_order AS "显示顺序"
FROM t_device_field
WHERE device_type_code = 'welding'
ORDER BY card_display_order, field_code;

-- 更新焊机配置：只显示2个字段（weld_voltage 和 preset_voltage）
-- 将所有字段先设置为不显示
UPDATE t_device_field 
SET is_card_visible = false, card_display_order = 0
WHERE device_type_code = 'welding';

-- 设置 weld_voltage 为第1个显示
UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 1
WHERE device_type_code = 'welding' AND field_code = 'weld_voltage';

-- 设置 preset_voltage 为第2个显示
UPDATE t_device_field 
SET is_card_visible = true, card_display_order = 2
WHERE device_type_code = 'welding' AND field_code = 'preset_voltage';

-- 验证更新结果
SELECT 
    field_code,
    field_name,
    is_monitoring_key AS "监测",
    is_card_visible AS "卡片显示",
    card_display_order AS "显示顺序"
FROM t_device_field
WHERE device_type_code = 'welding'
ORDER BY card_display_order, field_code;

