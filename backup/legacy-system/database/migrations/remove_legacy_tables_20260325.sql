DO $$
DECLARE
    v_table text;
    v_backup text;
    legacy_tables text[] := ARRAY[
        't_ai_health_scores',
        'api',
        't_ai_analysis',
        't_ai_annotation_projects',
        't_ai_predictions',
        't_ai_models'
    ];
BEGIN
    FOREACH v_table IN ARRAY legacy_tables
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
