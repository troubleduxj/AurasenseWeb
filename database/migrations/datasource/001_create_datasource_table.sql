-- 数据源管理表
-- 用于存储各类数据源的连接配置信息

CREATE TABLE IF NOT EXISTS t_datasource (
    id BIGSERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    
    -- 数据源编码 (UUID，系统自动生成)
    datasource_code VARCHAR(64) NOT NULL UNIQUE,
    
    -- 数据源名称
    name VARCHAR(100) NOT NULL,
    
    -- 数据源类型: postgresql, mysql, tdengine, redis, clickhouse, mongodb
    datasource_type VARCHAR(32) NOT NULL,
    
    -- 连接配置 (JSON格式)
    connection_config JSONB DEFAULT '{}',
    
    -- 连接状态: connected, disconnected, error
    status VARCHAR(20) DEFAULT 'disconnected',
    
    -- 最后连接时间
    last_connected_at TIMESTAMPTZ,
    
    -- 最后错误信息
    last_error TEXT,
    
    -- 描述
    description TEXT,
    
    -- 是否激活
    is_active BOOLEAN DEFAULT TRUE,
    
    -- 排序号
    order_num INTEGER DEFAULT 0
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_datasource_type ON t_datasource(datasource_type);
CREATE INDEX IF NOT EXISTS idx_datasource_status ON t_datasource(status);
CREATE INDEX IF NOT EXISTS idx_datasource_active ON t_datasource(is_active);

-- 添加注释
COMMENT ON TABLE t_datasource IS '数据源配置表';
COMMENT ON COLUMN t_datasource.datasource_code IS '数据源编码(UUID)';
COMMENT ON COLUMN t_datasource.name IS '数据源名称';
COMMENT ON COLUMN t_datasource.datasource_type IS '数据源类型';
COMMENT ON COLUMN t_datasource.connection_config IS '连接配置(JSON)';
COMMENT ON COLUMN t_datasource.status IS '连接状态';
COMMENT ON COLUMN t_datasource.last_connected_at IS '最后连接时间';
COMMENT ON COLUMN t_datasource.last_error IS '最后错误信息';
COMMENT ON COLUMN t_datasource.description IS '描述';
COMMENT ON COLUMN t_datasource.is_active IS '是否激活';
COMMENT ON COLUMN t_datasource.order_num IS '排序号';

-- 插入默认数据源配置
INSERT INTO t_datasource (datasource_code, name, datasource_type, connection_config, status, description, is_active, order_num)
VALUES 
    (
        'ds_' || replace(gen_random_uuid()::text, '-', ''),
        '主数据库',
        'postgresql',
        '{"host": "127.0.0.1", "port": 5432, "database": "devicemonitorV3", "username": "postgres", "password": ""}',
        'disconnected',
        '系统主数据库，存储业务数据',
        true,
        1
    ),
    (
        'ds_' || replace(gen_random_uuid()::text, '-', ''),
        'TDengine时序库',
        'tdengine',
        '{"host": "192.168.237.177", "port": 6041, "database": "hlzg_db", "username": "root", "password": ""}',
        'disconnected',
        '设备时序数据存储',
        true,
        2
    )
ON CONFLICT DO NOTHING;
