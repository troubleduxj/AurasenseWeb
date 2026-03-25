DO $$
DECLARE
    v_table text;
    v_backup text;
    workflow_tables text[] := ARRAY[
        't_sys_workflow_node_execution',
        't_sys_workflow_execution',
        't_sys_workflow_schedule',
        't_sys_workflow_version',
        't_sys_workflow_template',
        't_sys_workflow'
    ];
BEGIN
    FOREACH v_table IN ARRAY workflow_tables
    LOOP
        BEGIN
            IF to_regclass(format('public.%I', v_table)) IS NOT NULL THEN
                v_backup := v_table || '_back_20260325';

                EXECUTE format('DROP TABLE IF EXISTS %I', v_backup);
                EXECUTE format('CREATE TABLE %I AS TABLE %I WITH DATA', v_backup, v_table);
                EXECUTE format('DROP TABLE %I', v_table);

                RAISE NOTICE '已备份并删除: % -> %', v_table, v_backup;
            ELSE
                RAISE NOTICE '表不存在，跳过: %', v_table;
            END IF;
        EXCEPTION
            WHEN OTHERS THEN
                RAISE NOTICE '处理失败，跳过: %，错误: %', v_table, SQLERRM;
        END;
    END LOOP;
END $$ LANGUAGE plpgsql;
