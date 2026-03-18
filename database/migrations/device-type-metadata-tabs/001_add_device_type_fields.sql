-- 为 t_device_type 表新增 device_model、default_display_field、extended_info 字段
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS device_model VARCHAR(100) NULL;
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS default_display_field VARCHAR(50) NULL;
ALTER TABLE t_device_type ADD COLUMN IF NOT EXISTS extended_info JSONB NULL;
