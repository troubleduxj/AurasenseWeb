from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "t_data_view" (
    "created_at" TIMESTAMPTZ NOT NULL,
    "updated_at" TIMESTAMPTZ NOT NULL,
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    "view_name" VARCHAR(100) NOT NULL,
    "view_code" VARCHAR(50) NOT NULL UNIQUE,
    "description" TEXT,
    "device_type_code" VARCHAR(50),
    "view_type" VARCHAR(20) NOT NULL  DEFAULT 'simple',
    "cache_enabled" BOOL NOT NULL  DEFAULT False,
    "cache_ttl" INT NOT NULL  DEFAULT 60,
    "is_active" BOOL NOT NULL  DEFAULT True,
    "created_by" INT,
    "updated_by" INT
);
CREATE INDEX IF NOT EXISTS "idx_t_data_view_view_co_e7f7cc" ON "t_data_view" ("view_code");
CREATE INDEX IF NOT EXISTS "idx_t_data_view_device__5279f2" ON "t_data_view" ("device_type_code");
CREATE INDEX IF NOT EXISTS "idx_t_data_view_is_acti_265e89" ON "t_data_view" ("is_active");
CREATE INDEX IF NOT EXISTS "idx_t_data_view_view_ty_f1e7f0" ON "t_data_view" ("view_type");
CREATE INDEX IF NOT EXISTS "idx_t_data_view_device__50858e" ON "t_data_view" ("device_type_code", "is_active");
COMMENT ON COLUMN "t_data_view"."created_at" IS '创建时间';
COMMENT ON COLUMN "t_data_view"."updated_at" IS '更新时间';
COMMENT ON COLUMN "t_data_view"."view_name" IS '视图名称';
COMMENT ON COLUMN "t_data_view"."view_code" IS '视图编码（唯一标识）';
COMMENT ON COLUMN "t_data_view"."description" IS '视图描述';
COMMENT ON COLUMN "t_data_view"."device_type_code" IS '关联设备分类编码';
COMMENT ON COLUMN "t_data_view"."view_type" IS '视图类型: simple(单表)/composite(组合)/computed(计算)';
COMMENT ON COLUMN "t_data_view"."cache_enabled" IS '是否启用缓存';
COMMENT ON COLUMN "t_data_view"."cache_ttl" IS '缓存时间(秒)';
COMMENT ON COLUMN "t_data_view"."is_active" IS '是否激活';
COMMENT ON COLUMN "t_data_view"."created_by" IS '创建人ID';
COMMENT ON COLUMN "t_data_view"."updated_by" IS '更新人ID';
COMMENT ON TABLE "t_data_view" IS '数据视图定义表';
        CREATE TABLE IF NOT EXISTS "t_view_field_mapping" (
    "created_at" TIMESTAMPTZ NOT NULL,
    "updated_at" TIMESTAMPTZ NOT NULL,
    "id" BIGSERIAL NOT NULL PRIMARY KEY,
    "field_name" VARCHAR(100) NOT NULL,
    "field_alias" VARCHAR(100),
    "field_type" VARCHAR(50),
    "data_source" VARCHAR(20) NOT NULL,
    "source_table" VARCHAR(100),
    "source_field" VARCHAR(100),
    "join_condition" TEXT,
    "compute_expression" TEXT,
    "compute_dependencies" JSONB,
    "aggregation_type" VARCHAR(20),
    "aggregation_scope" VARCHAR(20),
    "display_config" JSONB,
    "sort_order" INT NOT NULL  DEFAULT 0,
    "is_active" BOOL NOT NULL  DEFAULT True,
    "data_view_id" BIGINT NOT NULL REFERENCES "t_data_view" ("id") ON DELETE CASCADE
);
CREATE INDEX IF NOT EXISTS "idx_t_view_fiel_data_vi_7a4930" ON "t_view_field_mapping" ("data_view_id");
CREATE INDEX IF NOT EXISTS "idx_t_view_fiel_data_so_57b66e" ON "t_view_field_mapping" ("data_source");
CREATE INDEX IF NOT EXISTS "idx_t_view_fiel_field_n_79d7f2" ON "t_view_field_mapping" ("field_name");
CREATE INDEX IF NOT EXISTS "idx_t_view_fiel_data_vi_75c93a" ON "t_view_field_mapping" ("data_view_id", "sort_order");
CREATE INDEX IF NOT EXISTS "idx_t_view_fiel_data_vi_b9d05a" ON "t_view_field_mapping" ("data_view_id", "is_active");
COMMENT ON COLUMN "t_view_field_mapping"."created_at" IS '创建时间';
COMMENT ON COLUMN "t_view_field_mapping"."updated_at" IS '更新时间';
COMMENT ON COLUMN "t_view_field_mapping"."field_name" IS '字段名称（英文标识）';
COMMENT ON COLUMN "t_view_field_mapping"."field_alias" IS '字段别名（中文显示名）';
COMMENT ON COLUMN "t_view_field_mapping"."field_type" IS '字段类型: int/float/string/boolean/timestamp/json';
COMMENT ON COLUMN "t_view_field_mapping"."data_source" IS '数据源类型: tdengine/postgresql/computed';
COMMENT ON COLUMN "t_view_field_mapping"."source_table" IS '源表名/超级表名';
COMMENT ON COLUMN "t_view_field_mapping"."source_field" IS '源字段名';
COMMENT ON COLUMN "t_view_field_mapping"."join_condition" IS '关联条件，如: device_code = :device_code';
COMMENT ON COLUMN "t_view_field_mapping"."compute_expression" IS '计算表达式，如: field_a + field_b';
COMMENT ON COLUMN "t_view_field_mapping"."compute_dependencies" IS '依赖字段列表，如: [''field_a'', ''field_b'']';
COMMENT ON COLUMN "t_view_field_mapping"."aggregation_type" IS '聚合类型: sum/avg/max/min/count/last/first';
COMMENT ON COLUMN "t_view_field_mapping"."aggregation_scope" IS '聚合范围: children(直接子设备)/all(所有后代)';
COMMENT ON COLUMN "t_view_field_mapping"."display_config" IS '显示配置: {icon, color, format, unit}';
COMMENT ON COLUMN "t_view_field_mapping"."sort_order" IS '排序顺序';
COMMENT ON COLUMN "t_view_field_mapping"."is_active" IS '是否激活';
COMMENT ON COLUMN "t_view_field_mapping"."data_view_id" IS '关联的数据视图';
COMMENT ON TABLE "t_view_field_mapping" IS '视图字段映射表';"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "t_view_field_mapping";
        DROP TABLE IF EXISTS "t_data_view";"""
