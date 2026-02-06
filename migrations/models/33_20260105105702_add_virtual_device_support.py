from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_device_info" ADD "is_virtual" BOOL NOT NULL  DEFAULT False;
        ALTER TABLE "t_device_info" ADD "parent_id" BIGINT;
        ALTER TABLE "t_device_info" ADD CONSTRAINT "fk_t_device_t_device_24ea98bc" FOREIGN KEY ("parent_id") REFERENCES "t_device_info" ("id") ON DELETE CASCADE;"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "t_device_info" DROP CONSTRAINT IF EXISTS "fk_t_device_t_device_24ea98bc";
        ALTER TABLE "t_device_info" DROP COLUMN "is_virtual";
        ALTER TABLE "t_device_info" DROP COLUMN "parent_id";"""
