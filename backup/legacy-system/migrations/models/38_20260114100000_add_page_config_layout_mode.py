"""
添加页面配置布局模式字段

支持栅格布局(grid)和自由布局(free)两种模式
"""

from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        -- 添加布局模式字段
        ALTER TABLE "t_page_config" ADD COLUMN IF NOT EXISTS "layout_mode" VARCHAR(20) DEFAULT 'grid';
        
        -- 添加自由布局配置字段
        ALTER TABLE "t_page_config" ADD COLUMN IF NOT EXISTS "free_layout_config" JSONB DEFAULT '{}';
        
        -- 添加字段注释
        COMMENT ON COLUMN "t_page_config"."layout_mode" IS '布局模式: grid(栅格布局), free(自由布局)';
        COMMENT ON COLUMN "t_page_config"."free_layout_config" IS '自由布局配置JSON，包含组件位置、尺寸、层级等信息';
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_page_config" DROP COLUMN IF EXISTS "layout_mode";
        ALTER TABLE "t_page_config" DROP COLUMN IF EXISTS "free_layout_config";
    """
