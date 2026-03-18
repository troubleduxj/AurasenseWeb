"""
创建报警触发历史表的迁移脚本
"""
from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "t_alarm_trigger_history" (
            "id" BIGSERIAL NOT NULL PRIMARY KEY,
            "alarm_record_id" BIGINT NOT NULL REFERENCES "t_alarm_record" ("id") ON DELETE CASCADE,
            "trigger_value" DECIMAL(20,6),
            "trigger_data" JSONB,
            "triggered_at" TIMESTAMP NOT NULL,
            "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS "idx_alarm_trigger_history_record_id" ON "t_alarm_trigger_history" ("alarm_record_id");
        CREATE INDEX IF NOT EXISTS "idx_alarm_trigger_history_triggered_at" ON "t_alarm_trigger_history" ("triggered_at");
        
        COMMENT ON TABLE "t_alarm_trigger_history" IS '报警触发历史记录表';
        COMMENT ON COLUMN "t_alarm_trigger_history"."id" IS '主键ID';
        COMMENT ON COLUMN "t_alarm_trigger_history"."alarm_record_id" IS '关联的报警记录ID';
        COMMENT ON COLUMN "t_alarm_trigger_history"."trigger_value" IS '触发值';
        COMMENT ON COLUMN "t_alarm_trigger_history"."trigger_data" IS '触发时的完整数据';
        COMMENT ON COLUMN "t_alarm_trigger_history"."triggered_at" IS '触发时间';
        COMMENT ON COLUMN "t_alarm_trigger_history"."created_at" IS '创建时间';
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "t_alarm_trigger_history";
    """
