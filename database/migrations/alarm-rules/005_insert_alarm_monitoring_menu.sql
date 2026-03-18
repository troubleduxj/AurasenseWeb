-- ========================================
-- 插入告警监控菜单
-- 父菜单ID: 28 (告警中心)
-- ========================================

-- 检查是否已存在，然后插入
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM t_sys_menu WHERE name = '系统监控' AND parent_id = 28) THEN
        INSERT INTO t_sys_menu (
            menu_type, 
            name, 
            path, 
            order_num, 
            parent_id, 
            icon, 
            visible,
            status,
            component, 
            is_cache, 
            is_frame,
            created_at, 
            updated_at
        ) VALUES (
            'menu', 
            '系统监控', 
            'alarm-monitoring', 
            1, 
            28, 
            'material-symbols:monitor-heart', 
            true,
            true,
            '/alarm/alarm-monitoring', 
            true,
            false,
            NOW(), 
            NOW()
        );
        RAISE NOTICE '✓ 系统监控菜单创建成功';
    ELSE
        RAISE NOTICE '⚠ 系统监控菜单已存在';
    END IF;
END $$;

-- 验证
SELECT id, name, path, menu_type, parent_id, component, order_num
FROM t_sys_menu 
WHERE parent_id = 28
ORDER BY order_num;
