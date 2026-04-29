# -*- coding: utf-8 -*-
"""
迁移: 添加组件市场相关表

创建 t_market_component 和 t_installed_component 表
"""

from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        -- 组件市场 - 组件表
        CREATE TABLE IF NOT EXISTS "t_market_component" (
            "id" SERIAL NOT NULL PRIMARY KEY,
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "name" VARCHAR(100) NOT NULL,
            "code" VARCHAR(50) NOT NULL UNIQUE,
            "category" VARCHAR(50) NOT NULL,
            "description" TEXT,
            "version" VARCHAR(20) NOT NULL,
            "changelog" TEXT,
            "thumbnail" VARCHAR(500),
            "preview_images" JSONB DEFAULT '[]',
            "tags" JSONB DEFAULT '[]',
            "component_config" JSONB DEFAULT '{}',
            "dependencies" JSONB DEFAULT '[]',
            "author" VARCHAR(100),
            "author_url" VARCHAR(255),
            "downloads" INT NOT NULL DEFAULT 0,
            "rating" DECIMAL(2,1) NOT NULL DEFAULT 0,
            "rating_count" INT NOT NULL DEFAULT 0,
            "is_official" BOOL NOT NULL DEFAULT FALSE,
            "status" VARCHAR(20) NOT NULL DEFAULT 'active',
            "created_by" INT,
            "reviewed_by" INT,
            "reviewed_at" TIMESTAMPTZ
        );
        
        -- 创建索引
        CREATE INDEX IF NOT EXISTS "idx_market_component_code" ON "t_market_component" ("code");
        CREATE INDEX IF NOT EXISTS "idx_market_component_category" ON "t_market_component" ("category");
        CREATE INDEX IF NOT EXISTS "idx_market_component_status" ON "t_market_component" ("status");
        CREATE INDEX IF NOT EXISTS "idx_market_component_is_official" ON "t_market_component" ("is_official");
        
        -- 组件市场 - 已安装组件表
        CREATE TABLE IF NOT EXISTS "t_installed_component" (
            "id" SERIAL NOT NULL PRIMARY KEY,
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "component_id" INT NOT NULL REFERENCES "t_market_component" ("id") ON DELETE CASCADE,
            "user_id" INT NOT NULL,
            "installed_version" VARCHAR(20) NOT NULL,
            "is_active" BOOL NOT NULL DEFAULT TRUE,
            UNIQUE ("component_id", "user_id")
        );
        
        -- 创建索引
        CREATE INDEX IF NOT EXISTS "idx_installed_component_user" ON "t_installed_component" ("user_id");
        CREATE INDEX IF NOT EXISTS "idx_installed_component_active" ON "t_installed_component" ("is_active");
        
        -- 添加表注释
        COMMENT ON TABLE "t_market_component" IS '组件市场 - 组件表';
        COMMENT ON TABLE "t_installed_component" IS '组件市场 - 已安装组件表';
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "t_installed_component";
        DROP TABLE IF EXISTS "t_market_component";
    """
