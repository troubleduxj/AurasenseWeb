from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_page_config" ADD "is_published" BOOL NOT NULL DEFAULT False;
        ALTER TABLE "t_page_config" ADD "route_path" VARCHAR(200);
        ALTER TABLE "t_page_config" ADD "menu_id" BIGINT;
        ALTER TABLE "t_page_config" ADD "published_at" TIMESTAMPTZ;
        ALTER TABLE "t_page_config" ADD "published_version" INT NOT NULL DEFAULT 0;
        COMMENT ON COLUMN "t_page_config"."is_published" IS '是否已发布';
        COMMENT ON COLUMN "t_page_config"."route_path" IS '路由路径';
        COMMENT ON COLUMN "t_page_config"."menu_id" IS '所属菜单ID';
        COMMENT ON COLUMN "t_page_config"."published_at" IS '发布时间';
        COMMENT ON COLUMN "t_page_config"."published_version" IS '发布版本';
        CREATE INDEX IF NOT EXISTS "idx_t_page_conf_is_publ_a1b2c3" ON "t_page_config" ("is_published");
        CREATE INDEX IF NOT EXISTS "idx_t_page_conf_route_p_d4e5f6" ON "t_page_config" ("route_path");
        CREATE INDEX IF NOT EXISTS "idx_t_page_conf_menu_id_g7h8i9" ON "t_page_config" ("menu_id");
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP INDEX IF EXISTS "idx_t_page_conf_is_publ_a1b2c3";
        DROP INDEX IF EXISTS "idx_t_page_conf_route_p_d4e5f6";
        DROP INDEX IF EXISTS "idx_t_page_conf_menu_id_g7h8i9";
        ALTER TABLE "t_page_config" DROP COLUMN "is_published";
        ALTER TABLE "t_page_config" DROP COLUMN "route_path";
        ALTER TABLE "t_page_config" DROP COLUMN "menu_id";
        ALTER TABLE "t_page_config" DROP COLUMN "published_at";
        ALTER TABLE "t_page_config" DROP COLUMN "published_version";
    """
