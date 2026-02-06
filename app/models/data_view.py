"""
数据视图模型 - 跨数据源元数据管理

支持跨 TDengine 和 PostgreSQL 的字段组合查询
与现有 DeviceDataModel 并存，用于复杂场景
"""

from tortoise import fields
from .base import BaseModel, TimestampMixin


class DataView(TimestampMixin, BaseModel):
    """
    数据视图定义表
    
    用于定义跨数据源的字段组合视图，支持：
    - 跨多个 TDengine 超级表查询
    - 关联 PostgreSQL 业务数据
    - 计算字段定义
    - 虚拟设备数据聚合
    """
    
    # 基础信息
    view_name = fields.CharField(max_length=100, description="视图名称")
    view_code = fields.CharField(max_length=50, unique=True, index=True, description="视图编码（唯一标识）")
    description = fields.TextField(null=True, description="视图描述")
    
    # 关联设备分类（可选，虚拟设备可能不关联具体分类）
    device_type_code = fields.CharField(max_length=50, null=True, index=True, description="关联设备分类编码")
    
    # 视图类型
    view_type = fields.CharField(
        max_length=20, 
        default="simple",
        description="视图类型: simple(单表)/composite(组合)/computed(计算)"
    )
    
    # 缓存策略
    cache_enabled = fields.BooleanField(default=False, description="是否启用缓存")
    cache_ttl = fields.IntField(default=60, description="缓存时间(秒)")
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    
    # 组件绑定配置
    component_bindings = fields.JSONField(
        null=True, 
        default=list,
        description="组件绑定配置: [{component_code, is_default, field_mappings: [{component_prop, view_field}]}]"
    )
    
    # 审计字段
    created_by = fields.IntField(null=True, description="创建人ID")
    updated_by = fields.IntField(null=True, description="更新人ID")
    
    # 关联字段映射（反向关系）
    field_mappings: fields.ReverseRelation["ViewFieldMapping"]
    
    class Meta:
        table = "t_data_view"
        table_description = "数据视图定义表"
        indexes = [
            ("view_code",),
            ("device_type_code",),
            ("view_type",),
            ("is_active",),
            ("device_type_code", "is_active"),
        ]
        app = "models"
    
    def __str__(self):
        return f"DataView({self.view_code}: {self.view_name})"


class ViewFieldMapping(TimestampMixin, BaseModel):
    """
    视图字段映射表
    
    定义数据视图中每个字段的来源和配置：
    - TDengine 数据源：指定超级表和字段
    - PostgreSQL 数据源：指定表和字段，支持关联条件
    - 计算字段：基于其他字段的表达式计算
    - 聚合字段：用于虚拟设备聚合子设备数据
    """
    
    # 关联视图
    data_view = fields.ForeignKeyField(
        "models.DataView",
        related_name="field_mappings",
        on_delete=fields.CASCADE,
        description="关联的数据视图"
    )
    
    # 目标字段（视图中展示的字段）
    field_name = fields.CharField(max_length=100, description="字段名称（英文标识）")
    field_alias = fields.CharField(max_length=100, null=True, description="字段别名（中文显示名）")
    field_type = fields.CharField(max_length=50, null=True, description="字段类型: int/float/string/boolean/timestamp/json")
    
    # 数据源配置
    data_source = fields.CharField(
        max_length=20,
        description="数据源类型: tdengine/postgresql/computed"
    )
    source_table = fields.CharField(max_length=100, null=True, description="源表名/超级表名")
    source_field = fields.CharField(max_length=100, null=True, description="源字段名")
    
    # 关联条件（用于跨表关联）
    join_condition = fields.TextField(null=True, description="关联条件，如: device_code = :device_code")
    
    # 计算字段配置
    compute_expression = fields.TextField(null=True, description="计算表达式，如: field_a + field_b")
    compute_dependencies = fields.JSONField(null=True, description="依赖字段列表，如: ['field_a', 'field_b']")
    
    # 聚合配置（用于虚拟设备聚合子设备数据）
    aggregation_type = fields.CharField(
        max_length=20, 
        null=True,
        description="聚合类型: sum/avg/max/min/count/last/first"
    )
    aggregation_scope = fields.CharField(
        max_length=20,
        null=True,
        description="聚合范围: children(直接子设备)/all(所有后代)"
    )
    
    # 显示配置
    display_config = fields.JSONField(null=True, description="显示配置: {icon, color, format, unit}")
    
    # 排序
    sort_order = fields.IntField(default=0, description="排序顺序")
    
    # 状态
    is_active = fields.BooleanField(default=True, description="是否激活")
    
    class Meta:
        table = "t_view_field_mapping"
        table_description = "视图字段映射表"
        indexes = [
            ("data_view_id",),
            ("data_source",),
            ("field_name",),
            ("data_view_id", "sort_order"),
            ("data_view_id", "is_active"),
        ]
        app = "models"
    
    def __str__(self):
        return f"ViewFieldMapping({self.field_name} from {self.data_source})"
