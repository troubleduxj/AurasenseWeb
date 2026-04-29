DO $$
DECLARE
    v_deleted_count integer;
    v_backup_count integer;
    v_mapping_backup_count integer;
BEGIN
    IF to_regclass('public.t_sys_api_endpoints') IS NULL THEN
        RAISE EXCEPTION 't_sys_api_endpoints 不存在';
    END IF;

    EXECUTE 'DROP TABLE IF EXISTS t_sys_api_endpoints_back_20260325';
    EXECUTE '
        CREATE TABLE t_sys_api_endpoints_back_20260325 AS
        SELECT *
        FROM t_sys_api_endpoints
        WHERE lower(api_path) = ''/api/v2/ai''
           OR lower(api_path) LIKE ''/api/v2/ai/%''
    ';

    SELECT COUNT(*)
    INTO v_backup_count
    FROM t_sys_api_endpoints_back_20260325;

    IF to_regclass('public.t_sys_role_api') IS NOT NULL THEN
        EXECUTE 'DROP TABLE IF EXISTS t_sys_role_api_back_20260325';
        EXECUTE '
            CREATE TABLE t_sys_role_api_back_20260325 AS
            SELECT ra.*
            FROM t_sys_role_api ra
            JOIN t_sys_api_endpoints_back_20260325 b ON b.id = ra.api_id
        ';

        SELECT COUNT(*)
        INTO v_mapping_backup_count
        FROM t_sys_role_api_back_20260325;
    ELSE
        v_mapping_backup_count := 0;
    END IF;

    DELETE FROM t_sys_api_endpoints
    WHERE lower(api_path) = '/api/v2/ai'
       OR lower(api_path) LIKE '/api/v2/ai/%';

    GET DIAGNOSTICS v_deleted_count = ROW_COUNT;

    RAISE NOTICE '已备份 API 数量: %', v_backup_count;
    RAISE NOTICE '已备份角色API关联数量: %', v_mapping_backup_count;
    RAISE NOTICE '已删除 API 数量: %', v_deleted_count;
END $$ LANGUAGE plpgsql;
