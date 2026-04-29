-- ============================================
-- 元数据增强 - UI组件注册表迁移脚本
-- ============================================
-- 说明: 
-- 1. 创建 t_ui_component UI组件注册表
-- 2. 添加必要的索引 (component_code, component_type, is_active)
-- 3. 预置 8 个内置组件
-- 创建日期: 2025-01-01
-- 需求引用: Requirements 5.5
-- ============================================

BEGIN;

-- ============================================
-- 1. 创建 t_ui_component 表
-- ============================================
CREATE TABLE IF NOT EXISTS "t_ui_component" (
    -- 主键
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    
    -- 基础信息
    "component_code" VARCHAR(50) NOT NULL UNIQUE,
    "component_name" VARCHAR(100) NOT NULL,
    "description" TEXT,
    
    -- 组件类型: card/chart/table/gauge/indicator
    "component_type" VARCHAR(20) NOT NULL,
    
    -- 组件配置 (JSON)
    "default_config" JSONB,
    "bindable_props" JSONB,
    
    -- 元信息
    "preview_image" VARCHAR(255),
    
    -- 状态
    "is_active" BOOLEAN DEFAULT TRUE,
    "is_builtin" BOOLEAN DEFAULT FALSE,
    
    -- 时间戳
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 添加表注释
COMMENT ON TABLE "t_ui_component" IS 'UI组件注册表';
COMMENT ON COLUMN "t_ui_component"."component_code" IS '组件编码，唯一标识';
COMMENT ON COLUMN "t_ui_component"."component_name" IS '组件名称';
COMMENT ON COLUMN "t_ui_component"."description" IS '组件描述';
COMMENT ON COLUMN "t_ui_component"."component_type" IS '组件类型: card/chart/table/gauge/indicator';
COMMENT ON COLUMN "t_ui_component"."default_config" IS '默认配置';
COMMENT ON COLUMN "t_ui_component"."bindable_props" IS '可绑定属性: [{prop_name, prop_type, description, required}]';
COMMENT ON COLUMN "t_ui_component"."preview_image" IS '预览图URL';
COMMENT ON COLUMN "t_ui_component"."is_active" IS '是否激活';
COMMENT ON COLUMN "t_ui_component"."is_builtin" IS '是否内置组件';
COMMENT ON COLUMN "t_ui_component"."created_at" IS '创建时间';
COMMENT ON COLUMN "t_ui_component"."updated_at" IS '更新时间';

-- ============================================
-- 2. 创建索引
-- ============================================
-- 组件编码索引 (唯一约束已自动创建索引)
CREATE INDEX IF NOT EXISTS "idx_ui_component_component_code" ON "t_ui_component" ("component_code");

-- 组件类型索引 (用于按类型筛选组件)
CREATE INDEX IF NOT EXISTS "idx_ui_component_component_type" ON "t_ui_component" ("component_type");

-- 激活状态索引 (用于筛选激活/停用的组件)
CREATE INDEX IF NOT EXISTS "idx_ui_component_is_active" ON "t_ui_component" ("is_active");

-- ============================================
-- 3. 预置 8 个内置组件
-- ============================================

-- 3.1 数值卡片 (value_card)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'value_card',
    '数值卡片',
    '用于展示单个数值指标，支持单位、图标、颜色和趋势显示',
    'card',
    '[
        {"prop_name": "value", "prop_type": "number", "description": "显示的数值", "required": true},
        {"prop_name": "unit", "prop_type": "string", "description": "数值单位", "required": false},
        {"prop_name": "icon", "prop_type": "string", "description": "图标名称", "required": false},
        {"prop_name": "color", "prop_type": "string", "description": "主题颜色", "required": false},
        {"prop_name": "trend", "prop_type": "string", "description": "趋势方向(up/down/stable)", "required": false}
    ]'::jsonb,
    '{"color": "#1890ff", "precision": 2}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.2 仪表盘 (gauge)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'gauge',
    '仪表盘',
    '用于展示数值在范围内的位置，支持阈值区间显示',
    'gauge',
    '[
        {"prop_name": "value", "prop_type": "number", "description": "当前数值", "required": true},
        {"prop_name": "min", "prop_type": "number", "description": "最小值", "required": false},
        {"prop_name": "max", "prop_type": "number", "description": "最大值", "required": false},
        {"prop_name": "unit", "prop_type": "string", "description": "数值单位", "required": false},
        {"prop_name": "thresholds", "prop_type": "array", "description": "阈值区间配置", "required": false}
    ]'::jsonb,
    '{"min": 0, "max": 100, "startAngle": 225, "endAngle": -45}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.3 折线图 (line_chart)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'line_chart',
    '折线图',
    '用于展示数据随时间或类别的变化趋势',
    'chart',
    '[
        {"prop_name": "data", "prop_type": "array", "description": "图表数据数组", "required": true},
        {"prop_name": "xField", "prop_type": "string", "description": "X轴字段名", "required": true},
        {"prop_name": "yField", "prop_type": "string", "description": "Y轴字段名", "required": true},
        {"prop_name": "seriesField", "prop_type": "string", "description": "系列分组字段", "required": false}
    ]'::jsonb,
    '{"smooth": true, "showSymbol": true, "areaStyle": null}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.4 柱状图 (bar_chart)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'bar_chart',
    '柱状图',
    '用于展示分类数据的对比，支持分组和堆叠',
    'chart',
    '[
        {"prop_name": "data", "prop_type": "array", "description": "图表数据数组", "required": true},
        {"prop_name": "xField", "prop_type": "string", "description": "X轴字段名", "required": true},
        {"prop_name": "yField", "prop_type": "string", "description": "Y轴字段名", "required": true},
        {"prop_name": "groupField", "prop_type": "string", "description": "分组字段", "required": false}
    ]'::jsonb,
    '{"barWidth": "60%", "showBackground": false}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.5 饼图 (pie_chart)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'pie_chart',
    '饼图',
    '用于展示数据的占比分布',
    'chart',
    '[
        {"prop_name": "data", "prop_type": "array", "description": "图表数据数组", "required": true},
        {"prop_name": "angleField", "prop_type": "string", "description": "角度字段(数值)", "required": true},
        {"prop_name": "colorField", "prop_type": "string", "description": "颜色分类字段", "required": true}
    ]'::jsonb,
    '{"radius": "75%", "innerRadius": 0, "showLabel": true}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.6 状态指示器 (status_indicator)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'status_indicator',
    '状态指示器',
    '用于展示设备或系统的运行状态',
    'indicator',
    '[
        {"prop_name": "status", "prop_type": "string", "description": "状态值(online/offline/warning/error)", "required": true},
        {"prop_name": "label", "prop_type": "string", "description": "状态标签", "required": false},
        {"prop_name": "color", "prop_type": "string", "description": "自定义颜色", "required": false}
    ]'::jsonb,
    '{"statusColors": {"online": "#52c41a", "offline": "#d9d9d9", "warning": "#faad14", "error": "#ff4d4f"}}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.7 数据表格 (data_table)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'data_table',
    '数据表格',
    '用于展示结构化的多行多列数据',
    'table',
    '[
        {"prop_name": "columns", "prop_type": "array", "description": "列配置数组", "required": true},
        {"prop_name": "data", "prop_type": "array", "description": "表格数据数组", "required": true},
        {"prop_name": "pagination", "prop_type": "object", "description": "分页配置", "required": false}
    ]'::jsonb,
    '{"bordered": true, "striped": true, "pageSize": 10}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- 3.8 进度条 (progress_bar)
INSERT INTO "t_ui_component" (
    "component_code", 
    "component_name", 
    "description",
    "component_type", 
    "bindable_props",
    "default_config",
    "is_active", 
    "is_builtin"
) VALUES (
    'progress_bar',
    '进度条',
    '用于展示任务或数值的完成进度',
    'indicator',
    '[
        {"prop_name": "value", "prop_type": "number", "description": "当前进度值", "required": true},
        {"prop_name": "max", "prop_type": "number", "description": "最大值", "required": false},
        {"prop_name": "color", "prop_type": "string", "description": "进度条颜色", "required": false},
        {"prop_name": "label", "prop_type": "string", "description": "进度标签", "required": false}
    ]'::jsonb,
    '{"max": 100, "showInfo": true, "strokeWidth": 8}'::jsonb,
    TRUE,
    TRUE
) ON CONFLICT ("component_code") DO NOTHING;

-- ============================================
-- 4. 输出创建结果
-- ============================================
DO $
BEGIN
    RAISE NOTICE '✓ t_ui_component 表创建成功';
    RAISE NOTICE '✓ 索引创建成功: idx_ui_component_component_code, idx_ui_component_component_type, idx_ui_component_is_active';
    RAISE NOTICE '✓ 预置组件初始化成功: value_card, gauge, line_chart, bar_chart, pie_chart, status_indicator, data_table, progress_bar';
END $;

COMMIT;
