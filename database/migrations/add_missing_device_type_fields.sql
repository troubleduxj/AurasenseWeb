-- =====================================================
-- 为 t_device_type 表添加缺失字段
-- 创建时间: 2026-02-24
-- 说明: 修复设备类型列表 500 错误
-- =====================================================

-- 1. 添加 device_model 字段（设备型号）
ALTER TABLE t_device_type 
ADD COLUMN IF NOT EXISTS device_model VARCHAR(100);

COMMENT ON COLUMN t_device_type.device_model IS '设备型号';

-- 2. 添加 datasource_code 字段（数据源编码）
ALTER TABLE t_device_type 
ADD COLUMN IF NOT EXISTS datasource_code VARCHAR(64);

COMMENT ON COLUMN t_device_type.datasource_code IS '关联的数据源编码';

-- 3. 添加 default_display_field 字段（默认显示字段）
ALTER TABLE t_device_type 
ADD COLUMN IF NOT EXISTS default_display_field VARCHAR(50);

COMMENT ON COLUMN t_device_type.default_display_field IS '默认显示指标字段编码';

-- 4. 添加 extended_info 字段（扩展信息）
ALTER TABLE t_device_type 
ADD COLUMN IF NOT EXISTS extended_info JSONB;

COMMENT ON COLUMN t_device_type.extended_info IS '扩展信息（JSON）';

-- 5. 创建索引以提升查询性能
CREATE INDEX IF NOT EXISTS idx_device_type_datasource 
ON t_device_type(datasource_code) 
WHERE datasource_code IS NOT NULL;

-- 6. 验证字段是否添加成功
DO $$
DECLARE
    field_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO field_count
    FROM information_schema.columns
    WHERE table_name = 't_device_type'
    AND column_name IN ('device_model', 'datasource_code', 'default_display_field', 'extended_info');
    
    IF field_count = 4 THEN
        RAISE NOTICE '✅ 所有字段添加成功！';
    ELSE
        RAISE WARNING '⚠️ 只添加了 % 个字段，请检查', field_count;
    END IF;
END $$;

-- 7. 显示更新后的表结构
SELECT 
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_name = 't_device_type'
ORDER BY ordinal_position;

