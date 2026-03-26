DO $$
DECLARE
    v_count bigint;
BEGIN
    IF to_regclass('public.t_sys_api_endpoints') IS NULL THEN
        RAISE EXCEPTION 't_sys_api_endpoints 不存在';
    END IF;

    IF to_regclass('public.t_sys_menu') IS NULL THEN
        RAISE EXCEPTION 't_sys_menu 不存在';
    END IF;

    IF to_regclass('public.t_sys_role_api') IS NULL THEN
        RAISE EXCEPTION 't_sys_role_api 不存在';
    END IF;

    IF to_regclass('public.t_sys_role_menu') IS NULL THEN
        RAISE EXCEPTION 't_sys_role_menu 不存在';
    END IF;

    DROP TABLE IF EXISTS t_sys_api_endpoints_back_20260325_v1off1;
    CREATE TABLE t_sys_api_endpoints_back_20260325_v1off1 AS
    SELECT *
    FROM t_sys_api_endpoints
    WHERE lower(coalesce(api_path, '')) LIKE '/api/v1%'
       OR lower(coalesce(version, '')) = 'v1'
       OR lower(coalesce(permission_code, '')) LIKE '%v1%';

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 v1 API 数量: %', v_count;

    DROP TABLE IF EXISTS t_sys_role_api_back_20260325_v1off1;
    CREATE TABLE t_sys_role_api_back_20260325_v1off1 AS
    SELECT ra.*
    FROM t_sys_role_api ra
    JOIN t_sys_api_endpoints_back_20260325_v1off1 b ON b.id = ra.api_id;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 role_api(v1 API关联) 数量: %', v_count;

    DELETE FROM t_sys_role_api
    WHERE api_id IN (SELECT id FROM t_sys_api_endpoints_back_20260325_v1off1);

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 role_api(v1 API关联) 数量: %', v_count;

    DELETE FROM t_sys_api_endpoints
    WHERE id IN (SELECT id FROM t_sys_api_endpoints_back_20260325_v1off1);

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 v1 API 数量: %', v_count;

    DROP TABLE IF EXISTS _tmp_v1_menu_seed;
    CREATE TEMP TABLE _tmp_v1_menu_seed AS
    SELECT id
    FROM t_sys_menu
    WHERE lower(coalesce(perms, '')) LIKE '%/api/v1/%'
       OR lower(coalesce(component, '')) LIKE '%/v1/%'
       OR lower(coalesce(path, '')) LIKE '%/v1/%';

    DROP TABLE IF EXISTS _tmp_v1_menu_target;
    CREATE TEMP TABLE _tmp_v1_menu_target AS
    WITH RECURSIVE menu_tree AS (
        SELECT id
        FROM t_sys_menu
        WHERE id IN (SELECT id FROM _tmp_v1_menu_seed)
        UNION ALL
        SELECT m.id
        FROM t_sys_menu m
        JOIN menu_tree t ON m.parent_id = t.id
    )
    SELECT DISTINCT id FROM menu_tree;

    DROP TABLE IF EXISTS t_sys_menu_back_20260325_v1off1;
    CREATE TABLE t_sys_menu_back_20260325_v1off1 AS
    SELECT m.*
    FROM t_sys_menu m
    JOIN _tmp_v1_menu_target t ON t.id = m.id;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 v1 菜单数量: %', v_count;

    DROP TABLE IF EXISTS t_sys_role_menu_back_20260325_v1off1;
    CREATE TABLE t_sys_role_menu_back_20260325_v1off1 AS
    SELECT rm.*
    FROM t_sys_role_menu rm
    JOIN _tmp_v1_menu_target t ON t.id = rm.menu_id;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 role_menu(v1 菜单关联) 数量: %', v_count;

    DELETE FROM t_sys_role_menu
    WHERE menu_id IN (SELECT id FROM _tmp_v1_menu_target);

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 role_menu(v1 菜单关联) 数量: %', v_count;

    DELETE FROM t_sys_menu
    WHERE id IN (SELECT id FROM _tmp_v1_menu_target);

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 v1 菜单数量: %', v_count;

    INSERT INTO t_sys_role_api_back_20260325_v1off1
    SELECT ra.*
    FROM t_sys_role_api ra
    LEFT JOIN t_sys_role r ON r.id = ra.role_id
    LEFT JOIN t_sys_api_endpoints a ON a.id = ra.api_id
    WHERE r.id IS NULL OR a.id IS NULL;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 role_api 孤儿数量: %', v_count;

    DELETE FROM t_sys_role_api ra
    USING (
        SELECT ra2.role_id, ra2.api_id
        FROM t_sys_role_api ra2
        LEFT JOIN t_sys_role r ON r.id = ra2.role_id
        LEFT JOIN t_sys_api_endpoints a ON a.id = ra2.api_id
        WHERE r.id IS NULL OR a.id IS NULL
    ) d
    WHERE ra.role_id = d.role_id AND ra.api_id = d.api_id;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 role_api 孤儿数量: %', v_count;

    INSERT INTO t_sys_role_menu_back_20260325_v1off1
    SELECT rm.*
    FROM t_sys_role_menu rm
    LEFT JOIN t_sys_role r ON r.id = rm.role_id
    LEFT JOIN t_sys_menu m ON m.id = rm.menu_id
    WHERE r.id IS NULL OR m.id IS NULL;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已备份 role_menu 孤儿数量: %', v_count;

    DELETE FROM t_sys_role_menu rm
    USING (
        SELECT rm2.role_id, rm2.menu_id
        FROM t_sys_role_menu rm2
        LEFT JOIN t_sys_role r ON r.id = rm2.role_id
        LEFT JOIN t_sys_menu m ON m.id = rm2.menu_id
        WHERE r.id IS NULL OR m.id IS NULL
    ) d
    WHERE rm.role_id = d.role_id AND rm.menu_id = d.menu_id;

    GET DIAGNOSTICS v_count = ROW_COUNT;
    RAISE NOTICE '已删除 role_menu 孤儿数量: %', v_count;
END $$ LANGUAGE plpgsql;
