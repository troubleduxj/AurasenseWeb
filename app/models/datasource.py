"""
数据源管理模型

用于存储各类数据源的连接配置信息
"""

from tortoise import fields, models


class Datasource(models.Model):
    """数据源模型"""
    
    id = fields.BigIntField(pk=True, index=True)
    
    class Meta:
        table = "t_datasource"
        table_description = "数据源配置表"
    
    # 数据源编码 (UUID，系统自动生成)
    datasource_code = fields.CharField(max_length=64, unique=True, description="数据源编码(UUID)")
    
    # 数据源名称
    name = fields.CharField(max_length=100, description="数据源名称")
    
    # 数据源类型: postgresql, mysql, tdengine, redis, clickhouse, mongodb
    datasource_type = fields.CharField(max_length=32, description="数据源类型")
    
    # 连接配置 (JSON格式存储)
    # 包含: host, port, database, username, password, extra_params 等
    connection_config = fields.JSONField(default=dict, description="连接配置")
    
    # 连接状态: connected, disconnected, error
    status = fields.CharField(max_length=20, default="disconnected", description="连接状态")
    
    # 最后连接时间
    last_connected_at = fields.DatetimeField(null=True, description="最后连接时间")
    
    # 最后错误信息
    last_error = fields.TextField(null=True, description="最后错误信息")
    
    # 描述
    description = fields.TextField(null=True, description="描述")
    
    # 是否激活
    is_active = fields.BooleanField(default=True, description="是否激活")
    
    # 排序
    order_num = fields.IntField(default=0, description="排序号")
    
    # 时间戳字段
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    
    def __str__(self):
        return f"{self.name} ({self.datasource_type})"
