"""
添加页面版本管理相关表
"""
from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        -- 页面版本历史表
        CREATE TABLE IF NOT EXISTS "t_page_version" (
            "id" SERIAL NOT NULL PRIMARY KEY,
            "page_id" INT NOT NULL,
            "version" INT NOT NULL,
            "version_tag" VARCHAR(50),
            "version_name" VARCHAR(100),
            "description" VARCHAR(500),
            "page_name" VARCHAR(100) NOT NULL,
            "layout_type" VARCHAR(20) NOT NULL,
            "layout_mode" VARCHAR(20) NOT NULL,
            "layout_config" JSONB NOT NULL DEFAULT '{}',
            "free_layout_config" JSONB NOT NULL DEFAULT '{}',
            "is_published" BOOL NOT NULL DEFAULT FALSE,
            "is_auto_save" BOOL NOT NULL DEFAULT FALSE,
            "change_summary" JSONB NOT NULL DEFAULT '[]',
            "created_by" VARCHAR(50),
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        
        -- 创建索引
        CREATE INDEX IF NOT EXISTS "idx_page_version_page_version" ON "t_page_version" ("page_id", "version");
        CREATE INDEX IF NOT EXISTS "idx_page_version_page_created" ON "t_page_version" ("page_id", "created_at");
        
        -- 页面版本差异表
        CREATE TABLE IF NOT EXISTS "t_page_version_diff" (
            "id" SERIAL NOT NULL PRIMARY KEY,
            "page_id" INT NOT NULL,
            "from_version" INT NOT NULL,
            "to_version" INT NOT NULL,
            "diff_data" JSONB NOT NULL DEFAULT '{}',
            "diff_summary" VARCHAR(500),
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        
        -- 创建索引
        CREATE INDEX IF NOT EXISTS "idx_page_version_diff_versions" ON "t_page_version_diff" ("page_id", "from_version", "to_version");
        
        -- 为 t_page_config 添加版本相关字段
        ALTER TABLE "t_page_config" ADD COLUMN IF NOT EXISTS "current_version" INT DEFAULT 1;
        ALTER TABLE "t_page_config" ADD COLUMN IF NOT EXISTS "draft_config" JSONB DEFAULT NULL;
        ALTER TABLE "t_page_config" ADD COLUMN IF NOT EXISTS "last_auto_save_at" TIMESTAMPTZ DEFAULT NULL;
        
        COMMENT ON TABLE "t_page_version" IS '页面版本历史表';
        COMMENT ON TABLE "t_page_version_diff" IS '页面版本差异表';
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "t_page_version_diff";
        DROP TABLE IF EXISTS "t_page_version";
        ALTER TABLE "t_page_config" DROP COLUMN IF EXISTS "current_version";
        ALTER TABLE "t_page_config" DROP COLUMN IF EXISTS "draft_config";
        ALTER TABLE "t_page_config" DROP COLUMN IF EXISTS "last_auto_save_at";
    """
