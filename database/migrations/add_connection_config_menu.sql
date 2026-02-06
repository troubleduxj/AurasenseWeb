INSERT INTO t_sys_menu (
    name, path, component, menu_type, icon, order_num, parent_id, 
    perms, visible, status, is_frame, is_cache, created_at, updated_at
) 
SELECT 
    '连接配置', 
    '/advanced-settings/connection-config', 
    'advanced-settings/connection-config/index', 
    'menu', 
    'mdi:connection', 
    400, 
    id, 
    NULL, TRUE, TRUE, FALSE, TRUE, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
FROM t_sys_menu WHERE name = '高级设置' AND NOT EXISTS (SELECT 1 FROM t_sys_menu WHERE name = '连接配置');
