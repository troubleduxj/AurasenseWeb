"""
UI组件注册表模型 - 用于管理可用的UI组件及其可绑定属性

支持多种组件类型的注册和配置，包括：
- 数值卡片 (card)
- 图表组件 (chart)
- 数据表格 (table)
- 仪表盘 (gauge)
- 状态指示器 (indicator)

每个组件定义了可绑定的属性列表，用于动态渲染和数据绑定。
"""

from tortoise import fields
from .base import BaseModel, TimestampMixin


class UIComponent(TimestampMixin, BaseModel):
    """
    UI组件注册表
    
    用于管理系统中可用的UI组件，支持：
    - 组件分类：card/chart/table/gauge/indicator
    - 可绑定属性定义：指定组件可以绑定的数据字段
    - 默认配置：组件的默认属性值
    - 内置组件标记：区分系统预置组件和用户自定义组件
    
    Validates: Requirements 5.1, 5.2, 5.3, 5.4
    """
    
    # 基础信息
    component_code = fields.CharField(
        max_length=50, 
        unique=True, 
        index=True, 
        description="组件编码（唯一标识）"
    )
    component_name = fields.CharField(max_length=100, description="组件名称")
    description = fields.TextField(null=True, description="组件描述")
    
    # 组件分类
    component_type = fields.CharField(
        max_length=20,
        description="组件类型: card/chart/table/gauge/indicator"
    )
    
    # 组件配置
    default_config = fields.JSONField(
        null=True,
        description="默认配置"
    )
    bindable_props = fields.JSONField(
        null=True,
        description="可绑定属性: [{prop_name, prop_type, description, required}]"
    )
    
    # 元信息
    preview_image = fields.CharField(
        max_length=255, 
        null=True, 
        description="预览图URL"
    )
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    is_builtin = fields.BooleanField(default=False, description="是否内置组件")
    
    class Meta:
        table = "t_ui_component"
        table_description = "UI组件注册表"
    
    def __str__(self):
        return f"UIComponent({self.component_code}: {self.component_name})"
