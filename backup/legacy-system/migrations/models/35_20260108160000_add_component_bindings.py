from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_data_view" ADD COLUMN IF NOT EXISTS "component_bindings" JSONB DEFAULT '[]';
        COMMENT ON COLUMN "t_data_view"."component_bindings" IS '组件绑定配置: [{component_code, is_default, field_mappings: [{component_prop, view_field}]}]';
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_data_view" DROP COLUMN IF EXISTS "component_bindings";
    """
