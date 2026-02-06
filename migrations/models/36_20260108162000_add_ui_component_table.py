from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "t_ui_component" (
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "id" BIGSERIAL NOT NULL PRIMARY KEY,
            "component_code" VARCHAR(50) NOT NULL UNIQUE,
            "component_name" VARCHAR(100) NOT NULL,
            "component_type" VARCHAR(50) NOT NULL,
            "description" TEXT,
            "vue_component" VARCHAR(200),
            "bindable_props" JSONB DEFAULT '[]',
            "default_config" JSONB DEFAULT '{}',
            "icon" VARCHAR(100),
            "preview_image" VARCHAR(255),
            "is_active" BOOL NOT NULL DEFAULT True,
            "is_system" BOOL NOT NULL DEFAULT False,
            "usage_count" INT NOT NULL DEFAULT 0,
            "created_by" INT,
            "updated_by" INT
        );
        CREATE INDEX IF NOT EXISTS "idx_t_ui_component_code" ON "t_ui_component" ("component_code");
        CREATE INDEX IF NOT EXISTS "idx_t_ui_component_type" ON "t_ui_component" ("component_type");
        CREATE INDEX IF NOT EXISTS "idx_t_ui_component_active" ON "t_ui_component" ("is_active");
        
        COMMENT ON TABLE "t_ui_component" IS 'UI组件注册表';
        COMMENT ON COLUMN "t_ui_component"."component_code" IS '组件编码（唯一标识）';
        COMMENT ON COLUMN "t_ui_component"."component_name" IS '组件名称';
        COMMENT ON COLUMN "t_ui_component"."component_type" IS '组件类型: card/chart/table/form/custom';
        COMMENT ON COLUMN "t_ui_component"."description" IS '组件描述';
        COMMENT ON COLUMN "t_ui_component"."vue_component" IS 'Vue组件路径';
        COMMENT ON COLUMN "t_ui_component"."bindable_props" IS '可绑定的属性列表';
        COMMENT ON COLUMN "t_ui_component"."default_config" IS '默认配置';
        COMMENT ON COLUMN "t_ui_component"."icon" IS '组件图标';
        COMMENT ON COLUMN "t_ui_component"."is_active" IS '是否激活';
        COMMENT ON COLUMN "t_ui_component"."is_system" IS '是否系统内置';
        COMMENT ON COLUMN "t_ui_component"."usage_count" IS '使用次数';
        
        -- 插入默认的设备信息卡片组件
        INSERT INTO "t_ui_component" (component_code, component_name, component_type, description, vue_component, bindable_props, default_config, icon, is_system) VALUES
        ('device_info_card', '设备信息卡片', 'card', '用于设备管理页面展示设备基础信息的卡片组件，支持数据视图绑定', 
         '@/components/card/DeviceInfoCard.vue',
         '[
           {"name": "device_name", "label": "设备名称", "type": "string", "required": true},
           {"name": "device_code", "label": "设备编码", "type": "string", "required": true},
           {"name": "device_type", "label": "设备类型", "type": "string"},
           {"name": "manufacturer", "label": "厂家", "type": "string"},
           {"name": "device_model", "label": "型号", "type": "string"},
           {"name": "online_address", "label": "在线地址", "type": "string"},
           {"name": "is_locked", "label": "锁定状态", "type": "boolean"},
           {"name": "last_repair_date", "label": "上次维修日期", "type": "datetime"},
           {"name": "alarm_count", "label": "报警次数", "type": "number"}
         ]',
         '{"showActions": true}',
         'material-symbols:credit-card',
         true
        ),
        ('device_card_v2', '设备卡片V2', 'card', '支持数据视图绑定的增强版设备卡片，可展示实时监控数据', 
         '@/components/card/DeviceCardV2.vue',
         '[
           {"name": "device_name", "label": "设备名称", "type": "string", "required": true},
           {"name": "device_code", "label": "设备编码", "type": "string", "required": true},
           {"name": "device_status", "label": "设备状态", "type": "status"},
           {"name": "current", "label": "电流", "type": "number", "unit": "A"},
           {"name": "voltage", "label": "电压", "type": "number", "unit": "V"},
           {"name": "temperature", "label": "温度", "type": "number", "unit": "°C"},
           {"name": "health_score", "label": "健康度", "type": "percentage"},
           {"name": "last_maintenance", "label": "上次维护", "type": "datetime"},
           {"name": "alarm_count", "label": "报警次数", "type": "number"}
         ]',
         '{"refreshInterval": 5, "showActions": true}',
         'material-symbols:dashboard-customize',
         true
        );
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "t_ui_component";
    """
