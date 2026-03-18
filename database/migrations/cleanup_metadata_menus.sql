-- ============================================
-- 清理元数据管理相关菜单
-- ============================================
-- 说明: 
-- 1. 删除"元数据管理"及其所有子菜单
-- 2. 删除"数据模型管理"相关菜单
-- 3. 清理相关的角色菜单权限
-- 创建日期: 2025-02-25
-- ============================================

BEGIN;

DO $$
DECLARE
    v_meta_menu_id INTEGER;
    v_data_model_id INTEGER;
    v_deleted_count INTEGER := 0;
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE '开始清理元数据管理相关菜单...';
    RAISE NOTICE '========================================';

    -- ------------------------------------------------
    -- 1. 删除 "元数据管理" 及其所有子菜单
    -- ------------------------------------------------
    SELECT id INTO v_meta_menu_id FROM t_sys_menu WHERE path = '/metadata' AND parent_id IS NULL;
    
    IF v_meta_menu_id IS NOT NULL THEN
        -- 删除角色菜单关联（孙子菜单）
        DELETE FROM t_sys_role_menu 
        WHERE menu_id IN (
            SELECT id FROM t_sys_menu 
            WHERE parent_id IN (SELECT id FROM t_sys_menu WHERE parent_id = v_meta_menu_id)
        );
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除孙子菜单权限: % 条', v_deleted_count;
        
        -- 删除角色菜单关联（子菜单）
        DELETE FROM t_sys_role_menu 
        WHERE menu_id IN (SELECT id FROM t_sys_menu WHERE parent_id = v_meta_menu_id);
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除子菜单权限: % 条', v_deleted_count;
        
        -- 删除角色菜单关联（父菜单）
        DELETE FROM t_sys_role_menu WHERE menu_id = v_meta_menu_id;
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除父菜单权限: % 条', v_deleted_count;
        
        -- 删除孙子菜单
        DELETE FROM t_sys_menu 
        WHERE parent_id IN (SELECT id FROM t_sys_menu WHERE parent_id = v_meta_menu_id);
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除孙子菜单: % 个', v_deleted_count;
        
        -- 删除子菜单
        DELETE FROM t_sys_menu WHERE parent_id = v_meta_menu_id;
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除子菜单: % 个', v_deleted_count;
        
        -- 删除父菜单
        DELETE FROM t_sys_menu WHERE id = v_meta_menu_id;
        RAISE NOTICE '✓ 删除父菜单: 元数据管理 (ID: %)', v_meta_menu_id;
    ELSE
        RAISE NOTICE '! 未找到"元数据管理"菜单';
    END IF;

    -- ------------------------------------------------
    -- 2. 删除独立的 "数据模型管理" 菜单（如果存在）
    -- ------------------------------------------------
    SELECT id INTO v_data_model_id FROM t_sys_menu WHERE path = '/data-model' AND parent_id IS NULL;
    
    IF v_data_model_id IS NOT NULL THEN
        -- 删除角色菜单关联（子菜单）
        DELETE FROM t_sys_role_menu 
        WHERE menu_id IN (SELECT id FROM t_sys_menu WHERE parent_id = v_data_model_id);
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除数据模型子菜单权限: % 条', v_deleted_count;
        
        -- 删除角色菜单关联（父菜单）
        DELETE FROM t_sys_role_menu WHERE menu_id = v_data_model_id;
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除数据模型父菜单权限: % 条', v_deleted_count;
        
        -- 删除子菜单
        DELETE FROM t_sys_menu WHERE parent_id = v_data_model_id;
        GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
        RAISE NOTICE '✓ 删除数据模型子菜单: % 个', v_deleted_count;
        
        -- 删除父菜单
        DELETE FROM t_sys_menu WHERE id = v_data_model_id;
        RAISE NOTICE '✓ 删除父菜单: 数据模型管理 (ID: %)', v_data_model_id;
    ELSE
        RAISE NOTICE '! 未找到独立的"数据模型管理"菜单';
    END IF;

    -- ------------------------------------------------
    -- 3. 清理其他可能的残留菜单
    -- ------------------------------------------------
    -- 删除所有路径包含 /metadata 的菜单
    DELETE FROM t_sys_role_menu 
    WHERE menu_id IN (SELECT id FROM t_sys_menu WHERE path LIKE '/metadata%');
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    RAISE NOTICE '✓ 清理残留权限: % 条', v_deleted_count;
    
    DELETE FROM t_sys_menu WHERE path LIKE '/metadata%';
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    RAISE NOTICE '✓ 清理残留菜单: % 个', v_deleted_count;
    
    -- 删除所有路径包含 /data-model 的菜单
    DELETE FROM t_sys_role_menu 
    WHERE menu_id IN (SELECT id FROM t_sys_menu WHERE path LIKE '/data-model%');
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    RAISE NOTICE '✓ 清理数据模型残留权限: % 条', v_deleted_count;
    
    DELETE FROM t_sys_menu WHERE path LIKE '/data-model%';
    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;
    RAISE NOTICE '✓ 清理数据模型残留菜单: % 个', v_deleted_count;

    RAISE NOTICE '========================================';
    RAISE NOTICE '✓ 元数据管理菜单清理完成！';
    RAISE NOTICE '========================================';

END $$;

COMMIT;

-- ============================================
-- 验证清理结果
-- ============================================

-- 检查是否还有残留菜单
SELECT 
    id,
    parent_id,
    name,
    path,
    component
FROM t_sys_menu
WHERE path LIKE '/metadata%' OR path LIKE '/data-model%'
ORDER BY path;

-- 如果上面的查询返回空结果，说明清理成功

