-- ============================================
-- 元数据增强 - 图表配置表迁移脚本
-- ============================================
-- 说明: 
-- 1. 创建 t_chart_config 图表配置表
-- 2. 添加必要的索引 (chart_code, data_view_code, chart_type, is_active)
-- 创建日期: 2025-01-01
-- 需求引用: Requirements 3.1
-- ============================================

BEGIN;

-- ============================================
-- 1. 创建 t_chart_config 表
-- ============================================
CREATE TABLE IF NOT EXISTS "t_chart_config" (
    -- 主键
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    
    -- 基础信息
    "chart_code" VARCHAR(50) NOT NULL UNIQUE,
    "chart_name" VARCHAR(100) NOT NULL,
    "description" TEXT,
    
    -- 图表类型: line/bar/pie/gauge/scatter/heatmap
    "chart_type" VARCHAR(20) NOT NULL,
    
    -- 关联数据视图
    "data_view_code" VARCHAR(50) NOT NULL,
    
    -- 轴配置 (JSON)
    "x_axis_config" JSONB,
    "y_axis_config" JSONB,
    
    -- 系列配置 (JSON)
    "series_config" JSONB,
    
    -- 图例和提示框配置 (JSON)
    "legend_config" JSONB,
    "tooltip_config" JSONB,
    
    -- 阈值线配置 (JSON)
    "threshold_lines" JSONB,
    
    -- 数据配置
    "default_time_range" VARCHAR(20),
    "default_interval" VARCHAR(20),
    "refresh_interval" INTEGER DEFAULT 0,
    
    -- 状态
    "is_active" BOOLEAN DEFAULT TRUE,
    
    -- 审计字段
    "created_by" INTEGER,
    "updated_by" INTEGER,
    "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 添加表注释
COMMENT ON TABLE "t_chart_config" IS '图表配置表';
COMMENT ON COLUMN "t_chart_config"."chart_code" IS '图表编码，唯一标识';
COMMENT ON COLUMN "t_chart_config"."chart_name" IS '图表名称';
COMMENT ON COLUMN "t_chart_config"."description" IS '图表描述';
COMMENT ON COLUMN "t_chart_config"."chart_type" IS '图表类型: line/bar/pie/gauge/scatter/heatmap';
COMMENT ON COLUMN "t_chart_config"."data_view_code" IS '关联数据视图编码';
COMMENT ON COLUMN "t_chart_config"."x_axis_config" IS 'X轴配置: {type, field, name, formatter}';
COMMENT ON COLUMN "t_chart_config"."y_axis_config" IS 'Y轴配置: {type, name, min, max, unit}';
COMMENT ON COLUMN "t_chart_config"."series_config" IS '系列配置: [{name, field, type, color, smooth, lineStyle}]';
COMMENT ON COLUMN "t_chart_config"."legend_config" IS '图例配置';
COMMENT ON COLUMN "t_chart_config"."tooltip_config" IS '提示框配置';
COMMENT ON COLUMN "t_chart_config"."threshold_lines" IS '阈值线配置: [{name, value, color, lineStyle}]';
COMMENT ON COLUMN "t_chart_config"."default_time_range" IS '默认时间范围';
COMMENT ON COLUMN "t_chart_config"."default_interval" IS '默认聚合间隔';
COMMENT ON COLUMN "t_chart_config"."refresh_interval" IS '刷新间隔(秒)，0表示不自动刷新';
COMMENT ON COLUMN "t_chart_config"."is_active" IS '是否激活';
COMMENT ON COLUMN "t_chart_config"."created_by" IS '创建人ID';
COMMENT ON COLUMN "t_chart_config"."updated_by" IS '更新人ID';
COMMENT ON COLUMN "t_chart_config"."created_at" IS '创建时间';
COMMENT ON COLUMN "t_chart_config"."updated_at" IS '更新时间';

-- ============================================
-- 2. 创建索引
-- ============================================
-- 图表编码索引 (唯一约束已自动创建索引)
CREATE INDEX IF NOT EXISTS "idx_chart_config_chart_code" ON "t_chart_config" ("chart_code");

-- 数据视图编码索引 (用于按数据视图查询图表)
CREATE INDEX IF NOT EXISTS "idx_chart_config_data_view_code" ON "t_chart_config" ("data_view_code");

-- 图表类型索引 (用于按类型筛选图表)
CREATE INDEX IF NOT EXISTS "idx_chart_config_chart_type" ON "t_chart_config" ("chart_type");

-- 激活状态索引 (用于筛选激活/停用的图表)
CREATE INDEX IF NOT EXISTS "idx_chart_config_is_active" ON "t_chart_config" ("is_active");

-- ============================================
-- 3. 输出创建结果
-- ============================================
DO $$
BEGIN
    RAISE NOTICE '✓ t_chart_config 表创建成功';
    RAISE NOTICE '✓ 索引创建成功: idx_chart_config_chart_code, idx_chart_config_data_view_code, idx_chart_config_chart_type, idx_chart_config_is_active';
END $$;

COMMIT;
